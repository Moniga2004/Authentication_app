from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.database import SessionLocal
from app.schemas.auth import UserCreate, UserLogin, UserResponse, Token, OTPVerify
from app.models.auth import User, OTP
from app.core.security import get_password_hash, verify_password, create_access_token
from app.services.auth_service import create_otp, send_otp_email
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register", response_model=UserResponse)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create user
    hashed_password = get_password_hash(user_in.password)
    new_user = User(
        email=user_in.email,
        username=user_in.username,
        hashed_password=hashed_password,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Create and send OTP — wrapped so a mail/DB failure never causes a 500
    try:
        otp_record = create_otp(db, new_user.id)
        email_sent = send_otp_email(new_user.email, otp_record.code)
        if not email_sent:
            print(f"[DEV] OTP for {new_user.email}: {otp_record.code}")
    except Exception as exc:
        print(f"[ERROR] OTP step failed for user {new_user.id}: {exc}")

    return new_user


@router.post("/verify-otp")
def verify_otp(data: OTPVerify, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    otp_record = db.query(OTP).filter(
        OTP.user_id == user.id,
        OTP.code == data.code,
        OTP.is_used.is_(False),                          # avoids SyntaxWarning
        OTP.expires_at > datetime.now(timezone.utc),     # timezone-aware comparison
    ).first()

    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    # Mark OTP as used and verify user
    otp_record.is_used = True
    user.is_verified = True
    db.commit()

    return {"message": "Account verified successfully"}


@router.post("/login", response_model=Token)
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_in.email).first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    if not user.is_verified:
        # Resend OTP — errors here must not replace the 403 with a 500
        try:
            otp_record = create_otp(db, user.id)
            send_otp_email(user.email, otp_record.code)
        except Exception as exc:
            print(f"[ERROR] OTP resend failed for {user.email}: {exc}")
        raise HTTPException(
            status_code=403,
            detail="Account not verified. OTP sent to your email.",
        )

    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}