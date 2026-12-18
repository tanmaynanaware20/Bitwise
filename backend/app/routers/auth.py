import os
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import BitecoinLedger, Referral, User, utc_now_naive
from app.security import get_current_user, hash_password, sign_auth_token, verify_password
from app.serializers import api_success, serialize_user

router = APIRouter()


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, description="Password must be at least 6 characters")
    fullName: str = Field(min_length=2, description="Name must be at least 2 characters")
    referralCode: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, description="Password is required")


def _generate_referral_code() -> str:
    return f"BW-{os.urandom(3).hex().upper()}"


@router.post("/auth/signup", status_code=201)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    normalized_email = payload.email.lower().strip()
    existing = db.scalar(select(User).where(User.email == normalized_email))
    if existing:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "EMAIL_EXISTS",
                "message": "An account with this email address already exists. Please log in instead.",
            },
        )

    trimmed_ref = payload.referralCode.strip().upper() if payload.referralCode else ""
    referrer = db.scalar(select(User).where(User.referral_code == trimmed_ref)) if trimmed_ref else None
    starting_coins = 100 if referrer else 50

    new_user = User(
        id=str(uuid.uuid4()),
        auth_id=f"local-{uuid.uuid4()}",
        email=normalized_email,
        password_hash=hash_password(payload.password),
        full_name=payload.fullName.strip(),
        referral_code=_generate_referral_code(),
        referred_by_id=referrer.id if referrer else None,
        bitecoin_balance=starting_coins,
    )
    db.add(new_user)
    db.flush()

    db.add(
        BitecoinLedger(
            id=str(uuid.uuid4()),
            user_id=new_user.id,
            amount=starting_coins,
            transaction_type="EARN_REFERRAL_BONUS" if referrer else "ADMIN_ADJUSTMENT",
            status="COMPLETED",
            reference_type="signup",
            reference_id=new_user.id,
            metadata_json={"reason": "Welcome + referral signup bonus" if referrer else "Welcome signup bonus"},
        )
    )

    if referrer:
        db.add(
            Referral(
                id=str(uuid.uuid4()),
                referrer_id=referrer.id,
                referee_id=new_user.id,
                status="VERIFIED",
                reward_coins=50,
                verified_at=utc_now_naive(),
            )
        )
        referrer.bitecoin_balance += 50
        db.add(
            BitecoinLedger(
                id=str(uuid.uuid4()),
                user_id=referrer.id,
                amount=50,
                transaction_type="EARN_REFERRAL_BONUS",
                status="COMPLETED",
                reference_type="referral",
                reference_id=new_user.id,
                metadata_json={"refereeEmail": new_user.email},
            )
        )

    db.commit()
    db.refresh(new_user)

    token = sign_auth_token(new_user.id, new_user.email)
    return api_success({"user": serialize_user(new_user), "token": token})


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    normalized_email = payload.email.lower().strip()
    existing_user = db.scalar(select(User).where(User.email == normalized_email))
    if not existing_user or not verify_password(payload.password, existing_user.password_hash):
        raise HTTPException(
            status_code=401,
            detail={
                "code": "INVALID_CREDENTIALS",
                "message": "Invalid email or password. Please check your credentials and try again.",
            },
        )

    token = sign_auth_token(existing_user.id, existing_user.email)
    return api_success({"user": serialize_user(existing_user), "token": token})


@router.get("/auth/me")
def get_me(current_user: User = Depends(get_current_user)):
    return api_success(serialize_user(current_user))
