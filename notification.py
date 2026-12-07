import os
import smtplib
from email.message import EmailMessage

def notify_official(recipient, report_id, category, details, severity, latitude, longitude):
    """Optional SMTP email. Returns True only if the email was successfully sent."""
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    username = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM", username or "")
    if not all([recipient, host, username, password, sender]):
        return False

    message = EmailMessage()
    message["Subject"] = f"Smart City AI report SC-{report_id:05d}: {category}"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"Reference: SC-{report_id:05d}\nCategory: {category}\nSeverity: {severity}\n"
        f"Details: {details}\nCoordinates: {latitude}, {longitude}\n"
        f"Map: https://www.openstreetmap.org/?mlat={latitude}&mlon={longitude}"
    )
    try:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls()
            server.login(username, password)
            server.send_message(message)
        return True
    except (OSError, smtplib.SMTPException):
        return False
