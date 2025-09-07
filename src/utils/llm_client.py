# src/utils/llm_client.py
import os
import json

def openai_refine_price(prompt: str):
    try:
        import openai
    except Exception:
        return None
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return None
    openai.api_key = key
    resp = openai.ChatCompletion.create(
        model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
        messages=[{"role":"user","content":prompt}],
        temperature=0.0,
        max_tokens=300
    )
    return resp["choices"][0]["message"]["content"]

def hf_refine_price(prompt: str):
    import os, requests
    key = os.getenv("HF_API_KEY")
    if not key:
        return None
    model = os.getenv("HF_MODEL", "tiiuae/falcon-7b-instruct")
    url = f"https://api-inference.huggingface.co/models/{model}"
    headers = {"Authorization": f"Bearer {key}"}
    payload = {"inputs": prompt, "options": {"use_cache": False}}
    r = requests.post(url, headers=headers, json=payload, timeout=30)
    if r.status_code != 200:
        return None
    try:
        data = r.json()
        if isinstance(data, dict) and "error" in data:
            return None
        if isinstance(data, list) and data and isinstance(data[0], dict):
            return data[0].get("generated_text") or json.dumps(data)
        if isinstance(data, dict) and "generated_text" in data:
            return data["generated_text"]
        return json.dumps(data)
    except Exception:
        return r.text

def parse_json_safe(text: str):
    if not text:
        return None
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    start = text.find('{')
    end = text.rfind('}')
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start:end+1])
        except Exception:
            pass
    return None
