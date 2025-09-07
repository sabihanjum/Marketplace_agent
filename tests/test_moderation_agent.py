from src.agents.moderation_agent import ModerationAgent

def test_moderation_phone_and_spam():
    mod = ModerationAgent(offensive_words=["badword"])
    msg = "Contact me at +919876543210. Buy now at www.example.com"
    out = mod.moderate(msg)
    assert "contains_phone" in out["labels"]
    assert "spam" in out["labels"]
    assert out["status"] in ["spam", "contains_phone", "abusive"]
