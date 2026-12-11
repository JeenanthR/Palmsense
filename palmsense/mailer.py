"""
mailer.py - Send PalmSense reading reports via SMTP (e.g., Gmail App Password).
"""
from __future__ import annotations

import smtplib
from email.message import EmailMessage

from . import config


def is_configured() -> bool:
    return bool(config.SMTP_HOST and config.SMTP_USER and config.SMTP_PASSWORD)


def send_report_email(to_email: str, user_id: str, language_label: str, markdown_body: str) -> tuple[bool, str]:
    """Send a palm reading report to the user's email address."""
    to_email = (to_email or "").strip()
    if not to_email or "@" not in to_email:
        return False, "No valid email address on file for this account."
    if not is_configured():
        return False, (
            "Email delivery is not configured yet. Add SMTP_HOST, SMTP_PORT, SMTP_USER, "
            "and SMTP_PASSWORD to your .env file."
        )

    msg = EmailMessage()
    msg["Subject"] = f"Your PalmSense AI Reading Report ({language_label})"
    msg["From"] = config.SMTP_FROM or config.SMTP_USER
    msg["To"] = to_email
    msg.set_content(
        f"Hello {user_id},\n\n"
        f"Attached/below is your requested PalmSense AI Palm Reading Report ({language_label}).\n\n"
        f"{'-' * 60}\n\n"
        f"{markdown_body}\n\n"
        f"{'-' * 60}\n"
        f"Disclaimer: Palmistry readings are for entertainment and reflection only.\n"
    )
    msg.add_attachment(
        markdown_body.encode("utf-8"),
        maintype="text",
        subtype="markdown",
        filename="palm_reading_report.md",
    )

    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.send_message(msg)
        return True, f"Report sent to {to_email}."
    except Exception as exc:
        return False, f"Failed to send email: {exc}"

