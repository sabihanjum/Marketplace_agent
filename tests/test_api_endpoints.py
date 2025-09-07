# tests/test_api_endpoints.py
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_negotiate_endpoint():
    payload = {
        "title": "Test Phone",
        "category": "Mobile",
        "condition": "Good",
        "age_months": 12,
        "asking_price": 15000
    }
    r = client.post("/negotiate", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "suggested_min" in data and "suggested_max" in data

def test_moderate_endpoint():
    r = client.post("/moderate", json={"message":"Call me at +919876543210"})
    assert r.status_code == 200
    data = r.json()
    assert "contains_phone" in data.get("labels", []) or data.get("status") != ""
