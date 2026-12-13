import os, smtplib
from email.message import EmailMessage
from flask import Flask, request, jsonify

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="ok", service="notification")


@app.post("/notify")
def notify():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    if not email:
        return jsonify(error="email is required"), 400

    lines = "\n".join(f"- {i['name']} x {i['quantity']}" for i in data.get("items", []))
    msg = EmailMessage()
    msg["Subject"] = f"ShopSphere order #{data.get('order_id')} confirmed"
    msg["From"] = "orders@shopsphere.local"
    msg["To"] = email
    msg.set_content(
        f"Thank you for your order!\n\nOrder number: {data.get('order_id')}\n"
        f"{lines}\n\nTotal: {data.get('total'):.2f}\n"
    )
    try:
        with smtplib.SMTP(os.environ.get("MAIL_HOST", "mailhog"), int(os.environ.get("MAIL_PORT", "1025")), timeout=5) as s:
            s.send_message(msg)
    except Exception as e:
        return jsonify(error=f"mail failed: {e}"), 502
    return jsonify(status="sent")
