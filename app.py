"""
AI Phishing Email / URL Detector — Flask web app.
Run with: python3 app.py
Then open http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, jsonify
from src.predict import predict_url, predict_email

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/check-url", methods=["POST"])
def check_url():
    data = request.get_json(force=True)
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify({"error": "Please enter a URL."}), 400
    try:
        result = predict_url(url)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/check-email", methods=["POST"])
def check_email():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Please enter email text."}), 400
    try:
        result = predict_email(text)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
