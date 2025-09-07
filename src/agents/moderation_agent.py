# src/agents/moderation_agent.py
import re
from typing import List, Dict


class ModerationAgent:
    def __init__(self, offensive_words: List[str] = None):
        # small curated set can be expanded via file/config
        default_words = ["scam", "fraud", "fake", "spam", "cheat", "abuse", "hate", "stupid", "idiot", "kill"]
        self.offensive_words = set([w.lower() for w in (offensive_words or default_words)])

        # Regex for phones
        self.phone_patterns = [
            re.compile(r'(?:(?:\+?91[\-\s]?)?[6-9]\d{9})'),       # India
            re.compile(r'(\+?\d{1,3}[\s\-]?\d{6,12})')            # International-ish
        ]
        self.url_re = re.compile(r'https?://|www\.')

    def detect_phones(self, text: str) -> List[str]:
        phones = []
        for pat in self.phone_patterns:
            for m in pat.finditer(text):
                phones.append(m.group(0))
        # unique, preserve order
        return list(dict.fromkeys(phones))

    def check_offensive(self, text: str):
        tl = text.lower()
        for w in self.offensive_words:
            if w in tl:
                return True, w
        return False, None

    def check_spam(self, text: str):
        reasons = []
        if self.url_re.search(text):
            reasons.append("contains_url")
        digits = sum(ch.isdigit() for ch in text)
        if digits > 12:
            reasons.append("many_digits")
        if "buy now" in text.lower() or "click here" in text.lower():
            reasons.append("marketing_phrase")
        upper_count = sum(1 for ch in text if ch.isupper())
        if len(text) > 0 and (upper_count / len(text) > 0.6):
            reasons.append("excessive_caps")
        return (len(reasons) > 0, reasons)

    def moderate(self, text: str) -> Dict:
        phones = self.detect_phones(text)
        offensive, token = self.check_offensive(text)
        spam_flag, spam_reasons = self.check_spam(text)

        labels = []
        if phones:
            labels.append("contains_phone")
        if offensive:
            labels.append("abusive")
        if spam_flag:
            labels.append("spam")

        if "abusive" in labels:
            status = "abusive"
        elif "spam" in labels:
            status = "spam"
        elif "contains_phone" in labels:
            status = "contains_phone"
        else:
            status = "safe"

        reasons = []
        if phones:
            reasons.append("Detected phone(s): " + ", ".join(phones))
        if offensive:
            reasons.append(f"Contains offensive token: '{token}'")
        if spam_flag:
            reasons.append("Spam heuristics matched: " + ", ".join(spam_reasons))
        if not reasons:
            reasons.append("No issues detected.")

        return {
            "status": status,
            "labels": labels,
            "reason": " | ".join(reasons),
            "phone_numbers": phones
        }
