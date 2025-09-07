# src/api/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, Dict
import os

from src.agents.price_agent import PriceAgentWithModel
from src.agents.moderation_agent import ModerationAgent
from src.api.routes import router as api_router

# 1. Create FastAPI app
app = FastAPI(title="Marketplace Agents API")

# 2. Include your API routes if needed
app.include_router(api_router)

# 3. Serve static files (frontend in demo folder)
app.mount("/demo", StaticFiles(directory="demo", html=True), name="demo")

# 4. Initialize agents
price_agent = PriceAgentWithModel()

# load offensive words if file present
words = []
if os.path.exists("data/offensive_words.txt"):
    with open("data/offensive_words.txt") as f:
        words = [l.strip() for l in f if l.strip()]
moderator = ModerationAgent(offensive_words=words or ["spamword"])  # fallback list

# --- Models ---
class PriceRequest(BaseModel):
    title: str
    category: str
    condition: str
    age_months: int
    asking_price: int

class ModerationRequest(BaseModel):
    text: str

class ProductIn(BaseModel):
    id: Optional[int] = None
    title: str
    category: str
    brand: Optional[str] = None
    condition: str
    age_months: int
    asking_price: Optional[float] = None
    location: Optional[str] = None

class MessageIn(BaseModel):
    message: str

# --- Routes ---

@app.post("/negotiate")
async def negotiate(data: PriceRequest):
    depreciation = data.age_months * 500  # ₹500 per month
    suggested_price = max(data.asking_price - depreciation, 1000)

    if data.condition.lower() == "excellent":
        reason = "Minimal depreciation applied due to excellent condition."
    elif data.condition.lower() == "good":
        reason = "Moderate depreciation applied due to good condition."
    else:
        reason = "Higher depreciation applied due to fair condition."

    return {
        "title": data.title,
        "category": data.category,
        "condition": data.condition,
        "asking_price": data.asking_price,
        "suggested_price": suggested_price,
        "reason": reason
    }

@app.post("/moderate")
async def moderate(data: ModerationRequest):
    issues = []
    text_lower = data.text.lower()

    # Detect phone numbers
    if "+" in data.text and any(c.isdigit() for c in data.text):
        issues.append("❌ Contains phone number")

    # Detect links
    if "http" in text_lower or "www" in text_lower:
        issues.append("❌ Contains link")

    # Detect scam/offensive keywords
    scam_keywords = ["scam", "fake", "fraud", "deal", "spam"]
    found_keywords = [w for w in scam_keywords if w in text_lower]
    if found_keywords:
        issues.append(f"❌ Contains suspicious words: {', '.join(found_keywords)}")

    return {
        "input": data.text,
        "issues": issues or ["✅ No issues found"]
    }

