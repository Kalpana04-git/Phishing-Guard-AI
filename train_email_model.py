"""
Trains a Logistic Regression classifier combining TF-IDF text features
with rule-based urgency/social-engineering features to detect phishing emails.
Saves the trained pipeline to models/email_model.joblib
"""

import sys
import os
import pandas as pd
import numpy as np
import joblib
from scipy.sparse import hstack, csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.email_features import extract_email_features, FEATURE_NAMES  # noqa: E402

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "email_dataset.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "email_model.joblib")


def build_aux_features(texts):
    rows = [extract_email_features(t) for t in texts]
    return pd.DataFrame(rows, columns=FEATURE_NAMES).values


def main():
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df)} rows from {DATA_PATH}")

    X_text = df["text"].astype(str)
    y = df["label"]

    X_train_text, X_test_text, y_train, y_test = train_test_split(
        X_text, y, test_size=0.2, random_state=42, stratify=y
    )

    vectorizer = TfidfVectorizer(
        max_features=1500, ngram_range=(1, 2), stop_words="english", min_df=1
    )
    X_train_tfidf = vectorizer.fit_transform(X_train_text)
    X_test_tfidf = vectorizer.transform(X_test_text)

    X_train_aux_raw = build_aux_features(X_train_text)
    X_test_aux_raw = build_aux_features(X_test_text)

    # Scale aux features — otherwise raw counts (e.g. text_length ~ 100s)
    # get drowned out by TF-IDF values which are all in [0, 1].
    scaler = StandardScaler()
    X_train_aux = scaler.fit_transform(X_train_aux_raw)
    X_test_aux = scaler.transform(X_test_aux_raw)

    # Weight the aux block up — these hand-crafted signals (urgency words,
    # link counts) are exactly what phishing emails are defined by, and are
    # more robust than TF-IDF to unseen phrasing.
    aux_weight = 2.0
    X_train = hstack([X_train_tfidf, csr_matrix(X_train_aux * aux_weight)])
    X_test = hstack([X_test_tfidf, csr_matrix(X_test_aux * aux_weight)])

    clf = LogisticRegression(max_iter=1000, class_weight="balanced")
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    print("\n=== Email Model Evaluation ===")
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["Legit", "Phishing"]))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(
        {
            "model": clf,
            "vectorizer": vectorizer,
            "scaler": scaler,
            "aux_feature_names": FEATURE_NAMES,
            "aux_weight": aux_weight,
        },
        MODEL_PATH,
    )
    print(f"\nSaved model to {MODEL_PATH}")


if __name__ == "__main__":
    main()
