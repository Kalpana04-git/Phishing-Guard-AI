"""
URL Feature Extraction for Phishing Detection
Extracts lexical / structural features from a raw URL string.
No network calls required — works fully offline.
"""

import re
import math
from urllib.parse import urlparse
import tldextract

# Use only the bundled offline snapshot of the public suffix list —
# avoids network calls so this works on air-gapped / offline machines.
_TLD_EXTRACTOR = tldextract.TLDExtract(suffix_list_urls=())

SUSPICIOUS_WORDS = [
    "login", "verify", "secure", "account", "update", "bank", "confirm",
    "signin", "sign-in", "webscr", "password", "suspend", "unusual",
    "click", "urgent", "invoice", "billing", "reset", "limited", "alert",
    "security", "authenticate", "wallet", "gift", "bonus", "free", "prize",
]

SHORTENING_SERVICES = [
    "bit.ly", "goo.gl", "tinyurl.com", "t.co", "ow.ly", "is.gd",
    "buff.ly", "adf.ly", "shorte.st", "cutt.ly", "rebrand.ly",
]

IP_PATTERN = re.compile(
    r"^(?:http[s]?://)?"
    r"(?:\d{1,3}\.){3}\d{1,3}"
)


def _shannon_entropy(s: str) -> float:
    """Measures randomness of a string. Phishing domains often look
    machine-generated (high entropy) e.g. xk29-secure-login.com"""
    if not s:
        return 0.0
    prob = [s.count(c) / len(s) for c in set(s)]
    return -sum(p * math.log2(p) for p in prob)


def extract_url_features(url: str) -> dict:
    url = url.strip()
    if not re.match(r"^https?://", url, re.IGNORECASE):
        url_for_parse = "http://" + url
    else:
        url_for_parse = url

    parsed = urlparse(url_for_parse)
    ext = _TLD_EXTRACTOR(url_for_parse)
    domain = ext.domain or ""
    subdomain = ext.subdomain or ""
    suffix = ext.suffix or ""
    full_domain = ".".join(part for part in [subdomain, domain, suffix] if part)
    path = parsed.path or ""
    query = parsed.query or ""

    features = {
        "url_length": len(url),
        "domain_length": len(full_domain),
        "path_length": len(path),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_underscores": url.count("_"),
        "num_digits": sum(c.isdigit() for c in url),
        "num_subdomains": len([s for s in subdomain.split(".") if s]),
        "num_at_symbols": url.count("@"),
        "num_query_params": len(query.split("&")) if query else 0,
        "num_special_chars": len(re.findall(r"[!$%^&*()+=\[\]{};:\"|,<>/?]", url)),
        "has_ip_address": 1 if IP_PATTERN.match(url) else 0,
        "has_https": 1 if parsed.scheme == "https" else 0,
        "has_port": 1 if parsed.port else 0,
        "is_shortened": 1 if any(s in url.lower() for s in SHORTENING_SERVICES) else 0,
        "suspicious_word_count": sum(1 for w in SUSPICIOUS_WORDS if w in url.lower()),
        "domain_entropy": round(_shannon_entropy(domain), 3),
        "digit_ratio": round(sum(c.isdigit() for c in url) / max(len(url), 1), 3),
        "double_slash_in_path": 1 if "//" in path else 0,
        "suffix_is_common": 1 if suffix in {"com", "org", "net", "edu", "gov", "in", "co"} else 0,
    }
    return features


FEATURE_NAMES = list(extract_url_features("http://example.com").keys())


if __name__ == "__main__":
    samples = [
        "https://www.google.com",
        "http://192.168.1.1/secure-login/verify-account.php",
        "http://paypal-secure-update.info/signin?user=confirm",
        "https://bit.ly/3xJd9Kp",
    ]
    for s in samples:
        print(s, "->", extract_url_features(s))
