import smtplib
import random
import string
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta, timezone
from app.core.config import settings
from app.models.auth import OTP
from sqlalchemy.orm import Session


def generate_otp_code(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


def send_otp_email(email: str, otp_code: str) -> bool:
    """Send OTP using SMTP or Console based on settings."""
    
    # 1. Console Strategy (No server needed, good for dev)
    if settings.EMAIL_STRATEGY == "console":
        print("\n" + "="*50)
        print(f"DEBUG EMAIL SENT TO: {email}")
        print(f"OTP CODE: {otp_code}")
        print("="*50 + "\n")
        return True

    # 2. SMTP Strategy (Uses standard Python libraries)
    try:
        # Create the email message
        message = MIMEMultipart("alternative")
        message["Subject"] = "Your Verification Code"
        message["From"] = settings.MAIL_FROM
        message["To"] = email

        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Verify Your Account</h2>
                <p>Your verification code is: <b>{otp_code}</b></p>
                <p>This code will expire in {settings.OTP_EXPIRE_MINUTES} minutes.</p>
            </body>
        </html>
        """
        message.attach(MIMEText(html, "html"))

        # Connect to the server and send
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls() # Secure the connection
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.MAIL_FROM, email, message.as_string())
        
        return True
    except Exception as e:
        print(f"[ERROR] SMTP Failed: {e}")
        return False


def create_otp(db: Session, user_id: int) -> OTP:
    code = generate_otp_code()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)

    # Invalidate all old OTPs for this user
    db.query(OTP).filter(OTP.user_id == user_id).update({"is_used": True})

    db_otp = OTP(user_id=user_id, code=code, expires_at=expires_at)
    db.add(db_otp)
    db.commit()
    db.refresh(db_otp)
    return db_otp
