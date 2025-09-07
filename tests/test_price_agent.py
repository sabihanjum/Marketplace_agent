from src.agents.price_agent import PriceAgent

def test_price_agent_basic():
    agent = PriceAgent()
    product = {
        "title": "iPhone 12",
        "category": "Mobile",
        "condition": "Good",
        "age_months": 24,
        "asking_price": 35000
    }
    out = agent.suggest(product)
    assert out["suggested_min"] < out["suggested_max"]
    assert out["currency"] == "INR"
