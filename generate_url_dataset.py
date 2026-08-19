"""
Generates a labeled dataset of URLs (legitimate vs phishing) using
rule-based synthetic generation. This is meant as a STARTER dataset so
the project runs end-to-end offline.

For your actual internship submission, swap this out for a real dataset:
  - UCI "Phishing Websites" dataset
  - PhishTank verified phishing URL feed (https://phishtank.org/)
  - Kaggle "Phishing Site URLs" dataset
Just make sure the final CSV has a 'url' and 'label' column (0=legit, 1=phishing)
and re-run train_url_model.py — nothing else needs to change.
"""

import random
import csv
import string

random.seed(42)

LEGIT_DOMAINS = [
    "google.com", "youtube.com", "amazon.com", "wikipedia.org", "github.com",
    "microsoft.com", "apple.com", "linkedin.com", "netflix.com", "reddit.com",
    "nytimes.com", "bbc.com", "stackoverflow.com", "python.org", "presidencyuniversity.in",
    "isro.gov.in", "nic.in", "icann.org", "mozilla.org", "cloudflare.com",
    "spotify.com", "adobe.com", "dropbox.com", "salesforce.com", "zoom.us",
]

LEGIT_PATHS = [
    "", "/", "/about", "/products", "/docs/index.html", "/en/help",
    "/search?q=news", "/user/settings", "/blog/2025/07/update", "/contact-us",
    "/careers", "/api/v2/status", "/watch?v=abc123", "/pricing",
]

BRAND_NAMES = ["paypal", "amazon", "google", "microsoft", "apple", "netflix",
               "bankofamerica", "chase", "hdfcbank", "icicibank", "sbi", "instagram",
               "facebook", "whatsapp", "outlook", "linkedin", "dhl", "fedex"]

PHISHING_KEYWORDS = ["login", "verify", "secure", "update", "confirm", "account",
                     "signin", "password", "suspended", "unlock", "alert", "billing",
                     "reset", "authenticate", "reward", "gift"]

SUSPICIOUS_TLDS = ["info", "xyz", "top", "click", "gq", "tk", "ml", "buzz", "loan", "work"]

SHORTENERS = ["bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly"]


def random_string(n):
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=n))


def make_legit_url():
    domain = random.choice(LEGIT_DOMAINS)
    path = random.choice(LEGIT_PATHS)
    scheme = "https"
    sub = random.choice(["", "www.", "www.", "docs.", "mail."])
    return f"{scheme}://{sub}{domain}{path}"


def make_phishing_url():
    style = random.choice(["brand_hyphen", "ip_based", "shortened", "suspicious_tld", "long_subdomain"])
    brand = random.choice(BRAND_NAMES)
    kw = random.choice(PHISHING_KEYWORDS)

    if style == "brand_hyphen":
        domain = f"{brand}-{kw}-{random_string(4)}.{random.choice(SUSPICIOUS_TLDS)}"
        return f"http://{domain}/{kw}.php?user=verify"

    if style == "ip_based":
        ip = ".".join(str(random.randint(1, 254)) for _ in range(4))
        return f"http://{ip}/{brand}/{kw}-account/index.html"

    if style == "shortened":
        shortener = random.choice(SHORTENERS)
        return f"https://{shortener}/{random_string(7)}"

    if style == "suspicious_tld":
        domain = f"{brand}{kw}.{random.choice(SUSPICIOUS_TLDS)}"
        return f"http://{domain}/{random_string(5)}"

    if style == "long_subdomain":
        fake_sub = f"{brand}.{kw}.{random_string(6)}"
        return f"http://{fake_sub}.{random_string(8)}.com/{kw}"


def generate_dataset(n_per_class=400, out_path="data/url_dataset.csv"):
    rows = []
    for _ in range(n_per_class):
        rows.append((make_legit_url(), 0))
    for _ in range(n_per_class):
        rows.append((make_phishing_url(), 1))
    random.shuffle(rows)

    with open(out_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["url", "label"])
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    generate_dataset()
