# src/agents/price_agent.py
from typing import Dict

class PriceAgent:
    def __init__(self):
        # configurable defaults (tune these)
        self.category_depr = {
            "Mobile": 0.01,
            "Laptop": 0.008,
            "Furniture": 0.005,
            "Fashion": 0.02,
            "Electronics": 0.01,
            "Camera": 0.01,
            "Other": 0.01,
        }
        # condition multipliers (lower, upper)
        self.condition_ranges = {
            "Like New": (0.95, 1.05),
            "Good": (0.8, 0.95),
            "Fair": (0.6, 0.8),
        }
        # fallback base prices (if asking_price missing)
        self.base_price_by_category = {
            "Mobile": 15000,
            "Laptop": 30000,
            "Furniture": 12000,
            "Fashion": 3000,
            "Electronics": 15000,
            "Camera": 25000
        }

    def suggest(self, product: Dict) -> Dict:
        category = (product.get("category") or "Other").title()
        condition = (product.get("condition") or "Good").title()
        try:
            age = int(product.get("age_months") or 0)
        except:
            age = 0
        asking = product.get("asking_price")

        monthly_depr = self.category_depr.get(category, self.category_depr["Other"])
        cond_lower, cond_upper = self.condition_ranges.get(condition, (0.75, 0.9))
        # age decay (floor 0.2 to avoid zero)
        age_decay = max(0.2, 1 - monthly_depr * age)

        if asking and isinstance(asking, (int, float)) and asking > 0:
            min_p = asking * cond_lower * age_decay
            max_p = asking * cond_upper * age_decay
            min_p = max(50, round(min_p, 2))
            max_p = max(round(max_p, 2), min_p + 1)
            reasoning = (f"Anchored to asking_price={asking}. category='{category}', condition='{condition}', "
                        f"age={age} months, monthly_depr={monthly_depr}. Applied condition multipliers "
                        f"({cond_lower}-{cond_upper}) and age_decay={age_decay:.3f}.")
        else:
            base = self.base_price_by_category.get(category, 1000)
            min_p = round(base * cond_lower * age_decay, 2)
            max_p = round(base * cond_upper * age_decay, 2)
            reasoning = (f"No asking_price. Used base={base} for category='{category}', "
                        f"condition_range=({cond_lower}-{cond_upper}), age_decay={age_decay:.3f}.")

        return {
            "suggested_min": min_p,
            "suggested_max": max_p,
            "currency": "INR",
            "reasoning": reasoning
        }


# --- regressor + LLM integration helpers added below ---
import os
try:
    import joblib
except Exception:
    joblib = None

from src.utils.llm_client import openai_refine_price, hf_refine_price, parse_json_safe

class PriceAgentWithModel(PriceAgent):
    def __init__(self):
        super().__init__()
        self.regressor = None
        self.model_features = []
        model_path = os.path.join(os.getcwd(), "models", "price_rf.joblib")
        if joblib and os.path.exists(model_path):
            try:
                self.regressor = joblib.load(model_path)
                self.model_features = ["category", "condition", "age_months"]
            except Exception:
                self.regressor = None

    def _regressor_predict(self, product: dict):
        if not self.regressor:
            return None
        try:
            import pandas as pd
            df = pd.DataFrame([{
                "category": product.get("category",""),
                "condition": product.get("condition",""),
                "age_months": int(product.get("age_months") or 0)
            }])
            X = pd.get_dummies(df[["category","condition"]].astype(str))
            X["age_months"] = df["age_months"].astype(int)
            pred = self.regressor.predict(X)
            return float(pred[0])
        except Exception:
            return None

    def suggest(self, product: dict, use_model: bool = True, use_llm: bool = False) -> dict:
        base = super().suggest(product)
        model_pred = None
        if use_model and self.regressor:
            model_pred = self._regressor_predict(product)
        try:
            center = (base["suggested_min"] + base["suggested_max"]) / 2
        except Exception:
            center = None
        if model_pred and center:
            blended = (model_pred + center) / 2
            min_p = round(max(50, blended * 0.9), 2)
            max_p = round(blended * 1.1, 2)
            base.update({
                "suggested_min": min_p,
                "suggested_max": max_p,
                "reasoning": base.get("reasoning","") + f" Blended with regressor_pred={model_pred:.2f}." 
            })
        if use_llm:
            prompt = f"You are an assistant. Provide price suggestion JSON for: {json.dumps(product)}\nRespond ONLY with JSON like {{'suggested_min':0,'suggested_max':0,'currency':'INR','reasoning':'...'}}."
            text_resp = openai_refine_price(prompt) or hf_refine_price(prompt)
            parsed = parse_json_safe(text_resp) if text_resp else None
            if parsed and isinstance(parsed, dict) and "suggested_min" in parsed and "suggested_max" in parsed:
                parsed.setdefault("currency","INR")
                parsed["reasoning"] = parsed.get("reasoning","") + " (LLM refinement)"
                return parsed
        return base
