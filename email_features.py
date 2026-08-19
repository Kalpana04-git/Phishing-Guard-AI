"""
Rule-based auxiliary features for phishing email text.
These are combined with TF-IDF text vectors in the model pipeline
(see train_email_model.py) to boost precision on urgency/social-engineering cues
that pure word-frequency features can under-weight.
"""

import re

URGENCY_WORDS = [
    "urgent", "immediately", "action required", "verify", "suspend", "suspended",
    "expire", "expires", "expired", "limited time", "final notice", "act now",
    "click here", "confirm", "restricted", "unauthorized", "unusual activity",
    "24 hours", "within 24", "locked", "deactivate",
]

MONEY_WORDS = ["refund", "gift card", "reward", "prize", "bonus", "free", "won", "claim"]

URL_PATTERN = re.compile(r"https?://\S+|www\.\S+")


def extract_email_features(text: str) -> dict:
    text_lower = text.lower()
    urls = URL_PATTERN.findall(text)

    return {
        "text_length": len(text),
        "word_count": len(text.split()),
        "num_links": len(urls),
        "num_exclaim": text.count("!"),
        "urgency_word_count": sum(1 for w in URGENCY_WORDS if w in text_lower),
        "money_word_count": sum(1 for w in MONEY_WORDS if w in text_lower),
        "num_capital_words": sum(1 for w in text.split() if w.isupper() and len(w) > 2),
        "has_generic_greeting": 1 if any(
            g in text_lower for g in ["dear customer", "dear user", "dear member"]
        ) else 0,
    }


FEATURE_NAMES = list(extract_email_features("test").keys())
