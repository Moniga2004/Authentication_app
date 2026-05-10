import resend
import random
import string
from datetime import datetime, timedelta
from app.core.config import settings
from app.models.auth import OTP
from sqlalchemy.orm import Session

resend.api_key = settings.RESEND_API_KEY

def generate_otp_code(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))

def send_otp_email(email: str, otp_code: str):
    try:
        params = {
            "from": settings.MAIL_FROM,
            "to": [email],
            "subject": "Your Verification Code",
            "html": f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #e0e0e0; border-radius: 10px;">
                    <h2 style="color: #333; text-align: center;">Verify Your Account</h2>
                    <p style="font-size: 16px; color: #555;">Hello,</p>
                    <p style="font-size: 16px; color: #555;">Your verification code is:</p>
                    <div style="background-color: #f4f4f4; padding: 15px; text-align: center; font-size: 32px; font-weight: bold; letter-spacing: 5px; color: #000; border-radius: 5px; margin: 20px 0;">
                        {otp_code}
                    </div>
                    <p style="font-size: 14px; color: #888;">This code will expire in {settings.OTP_EXPIRE_MINUTES} minutes.</p>
                    <p style="font-size: 14px; color: #888;">If you didn't request this, please ignore this email.</p>
                </div>
            """
        }
        r = resend.Emails.send(params)
        return r
    except Exception as e:
        print(f"Error sending email: {e}")
        return None

def create_otp(db: Session, user_id: int):
    code = generate_otp_code()
    expires_at = datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)
    
    # Invalidate old OTPs
    db.query(OTP).filter(OTP.user_id == user_id).update({"is_used": True})
    
    db_otp = OTP(user_id=user_id, code=code, expires_at=expires_at)
    db.add(db_otp)
    db.commit()
    db.refresh(db_otp)
    return db_otp
