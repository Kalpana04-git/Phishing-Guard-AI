"""
Generates a labeled dataset of email texts (legitimate vs phishing) via
templated synthetic generation, for offline end-to-end testing.

For your actual internship submission, swap in a real dataset:
  - Kaggle "Phishing Email Detection" / "Fraud Email Dataset"
  - Nazario Phishing Corpus
Just make sure the CSV has 'text' and 'label' columns (0=legit, 1=phishing).
"""

import random
import csv

random.seed(7)

SENDER_NAMES = ["Alex", "Priya", "Rahul", "Sarah", "the IT Team", "HR Department",
                "your manager", "Prof. Sharma", "the Registrar's Office"]

LEGIT_TEMPLATES = [
    "Hi {name}, just following up on our meeting yesterday. Let me know if the "
    "attached notes look correct and we can finalize the plan by Friday.",

    "Reminder: the team stand-up has been moved to 10:30 AM tomorrow. Please "
    "update your calendar accordingly.",

    "Thanks for submitting your assignment. Your grade has been posted on the "
    "portal, feel free to reach out if you have questions about the feedback.",

    "The quarterly report is attached for your review. Let me know if you'd "
    "like to discuss any of the figures before the board meeting.",

    "Your order has been shipped and is expected to arrive in 3-5 business days. "
    "You can track it anytime from your account order history.",

    "Here are the slides from today's workshop as promised. Great turnout, "
    "thanks everyone for the questions at the end.",

    "This is a reminder that your library books are due next week. You can "
    "renew them online through the student portal if needed.",

    "Following up on the internship application - we'd like to schedule an "
    "interview. Could you share a few time slots that work for you this week?",

    "The Wi-Fi in the east wing will be down for maintenance this Saturday "
    "from 9 AM to 1 PM. Please plan accordingly.",

    "Great presenting with you today. I've attached my portion of the slides, "
    "let me know if anything needs tweaking before we send the final version.",
]

PHISHING_TEMPLATES = [
    "Dear Customer, we detected unusual activity on your account. Your access "
    "will be suspended within 24 hours unless you verify your identity now: {link}",

    "URGENT: Your payment could not be processed. Click here immediately to "
    "update your billing information and avoid service interruption: {link}",

    "Congratulations! You have been selected to receive a $500 gift card. "
    "Claim your reward now before this offer expires: {link}",

    "Security Alert: Someone tried to log into your account from an unrecognized "
    "device. If this wasn't you, confirm your password here immediately: {link}",

    "Your mailbox has exceeded its storage limit and will be deactivated today. "
    "Verify your email now to keep your account active: {link}",

    "We were unable to deliver your package. Please confirm your address and "
    "pay a small redelivery fee here within 12 hours: {link}",

    "Action Required: Your account has been temporarily limited due to suspicious "
    "login attempts. Restore full access by verifying here: {link}",

    "Final Notice: Your subscription payment failed. Update your card details "
    "within 24 hours to avoid permanent account closure: {link}",

    "You have 1 unread secure message regarding your tax refund. Login here to "
    "claim your refund before the deadline: {link}",

    "IT Support: Your password expires today. Click the link below to reset it "
    "immediately and avoid being locked out of the network: {link}",
]

FAKE_LINKS = [
    "http://secure-verify-account.info/login",
    "http://update-billing-now.xyz/confirm",
    "http://bit.ly/3xJd9Kp",
    "http://account-alert-support.top/reset",
    "http://192.168.44.12/secure/login.php",
]


def make_legit_email():
    template = random.choice(LEGIT_TEMPLATES)
    return template.format(name=random.choice(SENDER_NAMES))


def make_phishing_email():
    template = random.choice(PHISHING_TEMPLATES)
    return template.format(link=random.choice(FAKE_LINKS))


def generate_dataset(n_per_class=300, out_path="data/email_dataset.csv"):
    rows = []
    for _ in range(n_per_class):
        rows.append((make_legit_email(), 0))
    for _ in range(n_per_class):
        rows.append((make_phishing_email(), 1))
    random.shuffle(rows)

    with open(out_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label"])
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    generate_dataset()
