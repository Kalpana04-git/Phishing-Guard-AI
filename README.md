# PhishGuard AI — AI-Powered Phishing URL & Email Detector

An NLP + Machine Learning based system that detects phishing **URLs** and
**emails**, with a terminal-styled web dashboard for live testing. Built as
an internship project bridging cybersecurity and applied AI.

---

## 1. Problem Statement

Phishing remains one of the most common initial attack vectors in
cybersecurity incidents — attackers use deceptive URLs and socially
engineered emails to steal credentials, install malware, or commit fraud.
This project builds a lightweight, explainable ML system that flags
phishing attempts using two independent detectors:

1. **URL Detector** — analyzes the lexical/structural properties of a URL
   (no need to visit the link or query external threat-intel APIs).
2. **Email Detector** — analyzes email body text using NLP (TF-IDF) plus
   rule-based social-engineering signals (urgency language, generic
   greetings, embedded links).

---

## 2. Project Architecture

```
phishing-detector/
├── app.py                     # Flask web server + REST API
├── requirements.txt
├── data/
│   ├── generate_url_dataset.py    # Synthetic URL dataset generator
│   ├── generate_email_dataset.py  # Synthetic email dataset generator
│   ├── url_dataset.csv            # Generated training data
│   └── email_dataset.csv          # Generated training data
├── src/
│   ├── url_features.py        # URL feature engineering (19 features)
│   ├── email_features.py      # Email rule-based feature engineering
│   ├── train_url_model.py     # Trains Random Forest classifier
│   ├── train_email_model.py   # Trains TF-IDF + Logistic Regression
│   └── predict.py             # Unified inference module
├── templates/
│   └── index.html             # Terminal-themed frontend
└── models/
    ├── url_model.joblib       # Trained URL model (generated)
    └── email_model.joblib     # Trained email model (generated)
```

---

## 3. Methodology

### 3.1 URL Detection Pipeline
Extracts 19 lexical/structural features per URL — no live network calls,
no WHOIS/blocklist lookups, works fully offline:

| Category | Example Features |
|---|---|
| Length-based | `url_length`, `domain_length`, `path_length` |
| Character-based | `num_dots`, `num_hyphens`, `num_digits`, `digit_ratio` |
| Structural | `num_subdomains`, `has_ip_address`, `has_https`, `is_shortened` |
| Semantic | `suspicious_word_count` (login, verify, secure, bank...) |
| Statistical | `domain_entropy` (Shannon entropy — flags machine-generated domains) |

**Model:** Random Forest Classifier (300 trees, `class_weight="balanced"`)

### 3.2 Email Detection Pipeline
Combines two feature sources, concatenated into a single feature vector:

1. **TF-IDF** (1–2 grams, top 1500 terms) — captures word/phrase patterns.
2. **Rule-based features** — urgency word count, embedded link count,
   generic greeting detection (`Dear Customer`), exclamation count,
   money/reward keyword count.

The rule-based features are **standardized (z-score)** and up-weighted
before concatenation — without this, raw TF-IDF's [0,1] range drowns out
the hand-crafted signals, which was caught and fixed during testing (see
Section 5).

**Model:** Logistic Regression (`class_weight="balanced"`, `max_iter=1000`)

### 3.3 Why this hybrid approach (vs. pure deep learning)
- Fully explainable — every feature that drove a prediction can be shown
  to a user or auditor (important for a security tool).
- Trains in seconds on a laptop, no GPU needed — practical for an
  internship timeline.
- Rule-based features encode known social-engineering literature
  (urgency, authority, scarcity cues) directly, rather than hoping a
  black-box model discovers them from limited data.

---

## 4. Dataset Notes (Important — read before submitting)

The included datasets (`url_dataset.csv`, `email_dataset.csv`) are
**synthetically generated** via templated rules (see `data/generate_*.py`)
so the whole project runs end-to-end offline, with no external downloads.
This is why training accuracy shows as ~100% — the synthetic classes are
cleanly separable by design.

**For your actual internship submission, replace these with real data:**

| Task | Recommended dataset | Link |
|---|---|---|
| URL detection | UCI Phishing Websites Dataset | https://archive.ics.uci.edu/dataset/327/phishing+websites |
| URL detection | PhishTank verified feed | https://phishtank.org/ |
| Email detection | Nazario Phishing Corpus | https://monkey.org/~jose/phishing/ |
| Email detection | Kaggle Phishing Email Dataset | search "phishing email dataset" on kaggle.com |

To swap in a real dataset: just replace the CSV with one that has the
same column names (`url,label` or `text,label`, where `label` is 0=legit,
1=phishing), then re-run `train_url_model.py` / `train_email_model.py`.
No other code changes needed. Expect real-world accuracy in the
90–97% range rather than 100% — report that honestly, it's more
credible in a viva than a suspiciously perfect number.

---

## 5. A Bug We Caught (worth mentioning in your report/viva)

During testing, the first version of the email model classified an
obvious phishing email ("URGENT: your account has been suspended...")
as **legitimate** with high confidence — despite the rule-based features
correctly flagging 4 urgency words and 1 link. Root cause: TF-IDF values
are bounded in [0,1], but raw rule-based counts (e.g. `text_length ≈ 70`)
were on a much larger scale, so the model implicitly learned to ignore
them. Fix: standardize the rule-based features (`StandardScaler`) and
apply a weight factor before concatenation. This is a good example of
a feature-scaling pitfall to mention if asked about testing/debugging
during your internship review.

---

## 6. How to Run

```bash
cd phishing-detector
pip install -r requirements.txt --break-system-packages   # or use a venv

# Step 1: Generate training data (already included, but regenerate anytime)
python3 data/generate_url_dataset.py
python3 data/generate_email_dataset.py

# Step 2: Train both models
python3 src/train_url_model.py
python3 src/train_email_model.py

# Step 3: Launch the web dashboard
python3 app.py
# Open http://127.0.0.1:5000
```

### Quick CLI test (no web server needed)
```bash
python3 src/predict.py
```

---

## 7. Results (on synthetic dataset — replace with real numbers after Section 4)

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| URL (Random Forest) | 100% | 1.00 | 1.00 | 1.00 |
| Email (TF-IDF + LogReg) | 100% | 1.00 | 1.00 | 1.00 |

Top predictive URL features (by importance): `has_https`, `digit_ratio`,
`num_digits`, `suspicious_word_count`, `url_length`.

---

## 8. Possible Extensions (for a stronger final submission)
- Add a browser extension front-end that calls the `/api/check-url` endpoint
  on every page load (ties into your interest in network security tooling).
- Add domain-age / WHOIS lookup as an extra feature (requires internet + API key).
- Swap Logistic Regression for a small DistilBERT fine-tune for the email
  model if you want a deep-learning component for the report.
- Add a forensic-style logging layer (timestamp, input hash, verdict) writing
  to SQLite — ties directly into your NFSU/digital forensics background and
  would make this stand out from a typical ML-only submission.
- Add explainability output (e.g. SHAP values) so the dashboard shows
  *why* a URL/email was flagged, not just the verdict.

---

## 9. Tech Stack
Python 3, scikit-learn, pandas, Flask, TF-IDF (scikit-learn), Random Forest,
Logistic Regression, tldextract, HTML/CSS/JS (terminal-themed dashboard).
