# Marketplace Agents — AI Intern Project Assessment

This repository contains a scaffolded implementation for the **Marketplace Agents**
assignment (Price Suggestor and Chat Moderation), with a FastAPI interface,
unit tests, Dockerfile, and a sample dataset.

## Quickstart (local)
1. Create and activate a Python 3.9+ virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # on Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Run the API:
   ```bash
   uvicorn src.api.main:app --reload --port 8000
   ```

3. Example requests:
   ```bash
   curl -sX POST "http://localhost:8000/negotiate" -H "Content-Type: application/json" \
     -d '{"title":"iPhone 12","category":"Mobile","condition":"Good","age_months":24,"asking_price":35000,"location":"Mumbai"}'

   curl -sX POST "http://localhost:8000/moderate" -H "Content-Type: application/json" \
     -d '{"message":"Hi, call me at +919876543210 or visit www.example.com to buy now!"}'
   ```

## Tests
```bash
pytest -q
```

## Notes
- The price agent uses a deterministic heuristic (configurable multipliers).
- The moderation agent uses regex + simple heuristics for phone detection, spam, and offensive tokens.
- The scaffold is intentionally simple so you can extend it: add LLM wrappers, market scrapers, ML regressors, or persistence layers.
