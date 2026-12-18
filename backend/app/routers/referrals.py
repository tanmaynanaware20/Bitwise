from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Referral, User
from app.security import get_active_user
from app.serializers import api_success

router = APIRouter()


@router.get("/referrals")
def get_referrals(current_user: User = Depends(get_active_user), db: Session = Depends(get_db)):
    referrals = db.scalars(
        select(Referral).where(Referral.referrer_id == current_user.id).order_by(Referral.created_at.desc())
    ).all()
    verified = [r for r in referrals if r.status == "VERIFIED"]
    total_coins = sum(r.reward_coins for r in verified)

    return api_success(
        {
            "referralCode": current_user.referral_code,
            "referralLink": f"http://localhost:5173/signup?ref={current_user.referral_code}",
            "totalReferred": len(referrals),
            "verifiedReferred": len(verified),
            "totalCoinsEarned": total_coins,
            "rewardPerReferral": 50,
            "antiAbuseRules": {
                "maxDailyEarnCap": 100,
                "emailVerificationRequired": True,
                "minMealLogsRequired": 3,
            },
        }
    )
