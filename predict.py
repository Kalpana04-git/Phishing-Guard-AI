"""
Loads trained models and exposes simple predict functions
used by both the CLI and the Flask web app.
"""

import os
import sys
import joblib
import pandas as pd
from scipy.sparse import hstack, csr_matrix

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.url_features import extract_url_features  # noqa: E402
from src.email_features import extract_email_features  # noqa: E402

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")

_url_bundle = None
_email_bundle = None


def _load_url_model():
    global _url_bundle
    if _url_bundle is None:
        path = os.path.join(MODELS_DIR, "url_model.joblib")
        _url_bundle = joblib.load(path)
    return _url_bundle


def _load_email_model():
    global _email_bundle
    if _email_bundle is None:
        path = os.path.join(MODELS_DIR, "email_model.joblib")
        _email_bundle = joblib.load(path)
    return _email_bundle


def predict_url(url: str) -> dict:
    bundle = _load_url_model()
    model = bundle["model"]
    feature_names = bundle["feature_names"]

    feats = extract_url_features(url)
    X = pd.DataFrame([feats], columns=feature_names)

    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    phishing_confidence = float(proba[1])

    return {
        "input": url,
        "prediction": "Phishing" if pred == 1 else "Legitimate",
        "phishing_confidence": round(phishing_confidence * 100, 2),
        "features": feats,
    }


def predict_email(text: str) -> dict:
    bundle = _load_email_model()
    model = bundle["model"]
    vectorizer = bundle["vectorizer"]
    aux_feature_names = bundle["aux_feature_names"]

    scaler = bundle["scaler"]
    aux_weight = bundle["aux_weight"]

    X_tfidf = vectorizer.transform([text])
    aux_feats = extract_email_features(text)
    X_aux_raw = pd.DataFrame([aux_feats], columns=aux_feature_names).values
    X_aux = scaler.transform(X_aux_raw) * aux_weight
    X = hstack([X_tfidf, csr_matrix(X_aux)])

    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    phishing_confidence = float(proba[1])

    return {
        "input": text,
        "prediction": "Phishing" if pred == 1 else "Legitimate",
        "phishing_confidence": round(phishing_confidence * 100, 2),
        "features": aux_feats,
    }


if __name__ == "__main__":
    print(predict_url("http://paypal-secure-update.info/signin?user=confirm"))
    print(predict_email(
        "URGENT: Your account has been suspended. Verify now: http://bit.ly/xyz"
    ))
