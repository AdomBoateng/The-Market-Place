"""
OTP Service Module

Handles OTP generation, storage, and delivery via email (SMTP) and phone (Hubtel).
"""

import secrets
import smtplib
import logging
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict, Any
from fastapi import HTTPException, status
import requests

logger = logging.getLogger(__name__)

# OTP configuration
OTP_LENGTH = 6
OTP_EXPIRY_MINUTES = 10

# In-memory store for OTPs (in production, use Redis)
_otp_store: Dict[str, Dict[str, Any]] = {}


def generate_otp(phone_number: str) -> str:
    """Generate a random OTP code."""
    otp = str(secrets.randbelow(10**OTP_LENGTH)).zfill(OTP_LENGTH)
    expiry = datetime.now() + timedelta(minutes=OTP_EXPIRY_MINUTES)

    _otp_store[phone_number] = {
        "otp": otp,
        "expiry": expiry,
        "attempts": 0,
        "max_attempts": 3,
    }

    logger.info(f"Generated OTP for {phone_number}: {otp}")
    return otp


def generate_email_otp(email: str) -> str:
    """Generate a random OTP code for email."""
    otp = str(secrets.randbelow(10**OTP_LENGTH)).zfill(OTP_LENGTH)
    expiry = datetime.now() + timedelta(minutes=OTP_EXPIRY_MINUTES)

    _otp_store[email] = {
        "otp": otp,
        "expiry": expiry,
        "attempts": 0,
        "max_attempts": 3,
    }

    logger.info(f"Generated OTP for {email}: {otp}")
    return otp


def verify_otp(phone_number: str, otp: str) -> bool:
    """Verify an OTP code."""
    if phone_number not in _otp_store:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP expired or invalid",
        )

    otp_data = _otp_store[phone_number]

    if datetime.now() > otp_data["expiry"]:
        del _otp_store[phone_number]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP has expired",
        )

    if otp_data["attempts"] >= otp_data["max_attempts"]:
        del _otp_store[phone_number]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Too many failed attempts",
        )

    if otp != otp_data["otp"]:
        otp_data["attempts"] += 1
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid OTP ({otp_data['max_attempts'] - otp_data['attempts']} attempts remaining)",
        )

    del _otp_store[phone_number]
    return True


def verify_email_otp(email: str, otp: str) -> bool:
    """Verify an email OTP code."""
    if email not in _otp_store:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP expired or invalid",
        )

    otp_data = _otp_store[email]

    if datetime.now() > otp_data["expiry"]:
        del _otp_store[email]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP has expired",
        )

    if otp_data["attempts"] >= otp_data["max_attempts"]:
        del _otp_store[email]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Too many failed attempts",
        )

    if otp != otp_data["otp"]:
        otp_data["attempts"] += 1
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid OTP ({otp_data['max_attempts'] - otp_data['attempts']} attempts remaining)",
        )

    del _otp_store[email]
    return True


def send_otp_via_sms(phone_number: str) -> bool:
    """Send OTP via Hubtel SMS."""
    if phone_number not in _otp_store:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No OTP found for this number",
        )

    otp = _otp_store[phone_number]["otp"]
    message = f"Your Quantum Marketplace verification code is: {otp}. Valid for {OTP_EXPIRY_MINUTES} minutes."

    hubtel_config = {
        "api_url": "https://api.hubtel.com/v1/messages/send",
        "client_id": "YOUR_HUBTEL_CLIENT_ID",
        "client_secret": "YOUR_HUBTEL_CLIENT_SECRET",
        "sender_id": "QUANTUMMP",
    }

    try:
        import os

        client_id = os.getenv("HUBTEL_CLIENT_ID", hubtel_config["client_id"])
        client_secret = os.getenv(
            "HUBTEL_CLIENT_SECRET", hubtel_config["client_secret"]
        )

        if client_id == "YOUR_HUBTEL_CLIENT_ID":
            logger.warning("HUBTEL_CLIENT_ID not configured. Using dummy mode.")
            return True

        payload = {
            "Destination": phone_number,
            "Origin": hubtel_config["sender_id"],
            "Message": message,
        }

        response = requests.post(
            hubtel_config["api_url"],
            auth=(client_id, client_secret),
            json=payload,
            timeout=10,
        )

        if response.status_code == 200:
            logger.info(f"OTP sent to {phone_number} via Hubtel")
            return True
        else:
            logger.error(f"Hubtel API error: {response.status_code} - {response.text}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send OTP via SMS",
            )

    except requests.exceptions.RequestException as e:
        logger.error(f"Hubtel API request failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="SMS service unavailable",
        )


def send_otp_via_email(email: str) -> bool:
    """Send OTP via SMTP email."""
    if email not in _otp_store:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No OTP found for this email",
        )

    otp = _otp_store[email]["otp"]

    email_config = {
        "host": "smtp.gmail.com",
        "port": 587,
        "use_tls": True,
        "from_email": "YOUR_EMAIL@example.com",
    }

    try:
        import os

        smtp_host = os.getenv("SMTP_HOST", email_config["host"])
        smtp_port = int(os.getenv("SMTP_PORT", email_config["port"]))
        smtp_user = os.getenv("SMTP_USER", email_config["from_email"])
        smtp_password = os.getenv("SMTP_PASSWORD", "")
        from_email = os.getenv("SMTP_FROM_EMAIL", email_config["from_email"])

        if smtp_password == "" or smtp_user == email_config["from_email"]:
            logger.warning("SMTP not configured. Using dummy mode.")
            return True

        subject = "Quantum Marketplace - Your Verification Code"
        body = f"""
Hello,

Your verification code is: {otp}

This code will expire in {OTP_EXPIRY_MINUTES} minutes.

If you didn't request this code, please ignore this email.

Best regards,
Quantum Marketplace Team
"""

        msg = MIMEMultipart()
        msg["From"] = from_email
        msg["To"] = email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(smtp_host, smtp_port) as server:
            if email_config["use_tls"]:
                server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)

        logger.info(f"OTP email sent to {email}")
        return True

    except smtplib.SMTPException as e:
        logger.error(f"SMTP error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Email service unavailable",
        )


def send_otp(phone_number: str, email: Optional[str] = None) -> Dict[str, bool]:
    """Send OTP via SMS and/or email."""
    sms_sent = send_otp_via_sms(phone_number)
    email_sent = False

    if email:
        email_sent = send_otp_via_email(email)

    return {"sms": sms_sent, "email": email_sent}


def cleanup_expired_otps() -> int:
    """Remove expired OTPs from storage."""
    now = datetime.now()
    expired = [k for k, v in _otp_store.items() if now > v["expiry"]]
    for key in expired:
        del _otp_store[key]
    logger.info(f"Cleaned up {len(expired)} expired OTPs")
    return len(expired)
