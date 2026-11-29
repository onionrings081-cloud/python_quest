import hmac
import hashlib
import secrets
import smtplib
from email.message import EmailMessage

from flask import current_app


class EmailNotConfigured(Exception):
    pass


def generate_code():
    """Random 6-digit code (uses `secrets`, not `random`, so it's unpredictable)."""
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_code(email, code):
    """Hash the code with the app's SECRET_KEY so we never store it in plain text."""
    key = current_app.config["SECRET_KEY"].encode()
    return hmac.new(key, f"{email}:{code}".encode(), hashlib.sha256).hexdigest()


def code_matches(email, code, stored_hash):
    # compare_digest = constant-time comparison (avoids timing attacks)
    return hmac.compare_digest(hash_code(email, code), stored_hash)


def send_verification_email(to_email, full_name, code):
    """Send the 6-digit code through Gmail's SMTP server.

    Raises EmailNotConfigured if MAIL_USERNAME / MAIL_APP_PASSWORD are missing,
    or smtplib errors if Gmail rejects the login / can't be reached.
    """
    cfg = current_app.config
    if not cfg["MAIL_USERNAME"] or not cfg["MAIL_APP_PASSWORD"]:
        raise EmailNotConfigured("MAIL_USERNAME / MAIL_APP_PASSWORD are not set in .env")

    minutes = cfg["VERIFICATION_CODE_EXPIRY_MINUTES"]

    msg = EmailMessage()
    msg["Subject"] = f"Your Python Quest OTP code: {code}"
    msg["From"] = f"{cfg['MAIL_SENDER_NAME']} <{cfg['MAIL_USERNAME']}>"
    msg["To"] = to_email
    msg.set_content(
        f"Hi {full_name},\n\n"
        f"Your Python Quest OTP (one-time password) is: {code}\n\n"
        f"It expires in {minutes} minutes. If you didn't try to sign up, ignore this email.\n"
    )
    msg.add_alternative(
        f"""\
<div style="font-family:Arial,sans-serif;max-width:420px;margin:auto;padding:24px;">
  <h2 style="margin:0 0 8px;">Python Quest</h2>
  <p>Hi {full_name}, use this OTP to finish creating your account:</p>
  <p style="font-size:34px;letter-spacing:8px;font-weight:bold;margin:18px 0;">{code}</p>
  <p style="color:#666;">It expires in {minutes} minutes. If you didn't try to sign up, ignore this email.</p>
</div>""",
        subtype="html",
    )

    with smtplib.SMTP(cfg["MAIL_SERVER"], cfg["MAIL_PORT"], timeout=15) as smtp:
        smtp.starttls()
        smtp.login(cfg["MAIL_USERNAME"], cfg["MAIL_APP_PASSWORD"])
        smtp.send_message(msg)
