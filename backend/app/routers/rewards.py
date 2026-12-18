import random
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.database import get_db
from app.models import BitecoinLedger, Reward, User, UserReward
from app.security import get_active_user
from app.serializers import api_success

router = APIRouter()


class RedeemRequest(BaseModel):
    rewardId: str = Field(min_length=1)


@router.get("/rewards")
def list_rewards(current_user: User = Depends(get_active_user), db: Session = Depends(get_db)):
    rewards = db.scalars(select(Reward).where(Reward.is_active.is_(True)).order_by(Reward.bitecoin_cost.asc())).all()
    unlocked_rows = db.scalars(
        select(UserReward)
        .options(selectinload(UserReward.reward))
        .where(UserReward.user_id == current_user.id)
        .order_by(UserReward.redeemed_at.desc())
    ).all()

    return api_success(
        [
            {
                "id": r.id,
                "title": r.title,
                "description": r.description,
                "cost": r.bitecoin_cost,
                "category": r.reward_category,
                "couponPrefix": (r.payload or {}).get("couponPrefix", "BW-REWARD"),
            }
            for r in rewards
        ],
        unlocked=[
            {
                "id": ur.id,
                "rewardId": ur.reward_id,
                "title": ur.reward.title,
                "couponCode": ur.coupon_code or f"BW-{ur.id[:6].upper()}",
                "unlockedAt": ur.redeemed_at.isoformat() + "Z",
            }
            for ur in unlocked_rows
        ],
        balance=current_user.bitecoin_balance,
    )


@router.post("/rewards/redeem")
def redeem_reward(
    payload: RedeemRequest,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db),
):
    reward = db.scalar(select(Reward).where(Reward.id == payload.rewardId))
    if not reward or not reward.is_active:
        raise HTTPException(
            status_code=404,
            detail={"code": "REWARD_NOT_FOUND", "message": "Requested reward was not found."},
        )

    fresh_user = db.scalar(select(User).where(User.id == current_user.id).with_for_update())
    if not fresh_user or fresh_user.bitecoin_balance < reward.bitecoin_cost:
        raise HTTPException(
            status_code=400,
            detail={"code": "INSUFFICIENT_BALANCE", "message": "Insufficient BiteCoins balance for this reward."},
        )

    prefix = (reward.payload or {}).get("couponPrefix", "BW-REWARD")
    coupon_code = f"{prefix}-{random.randint(1000, 9999)}"

    fresh_user.bitecoin_balance -= reward.bitecoin_cost
    user_reward = UserReward(
        id=str(uuid.uuid4()),
        user_id=fresh_user.id,
        reward_id=reward.id,
        coupon_code=coupon_code,
        redeem_status="active",
    )
    db.add(user_reward)
    db.flush()

    db.add(
        BitecoinLedger(
            id=str(uuid.uuid4()),
            user_id=fresh_user.id,
            amount=-reward.bitecoin_cost,
            transaction_type="REDEEM_REWARD",
            status="COMPLETED",
            reference_type="user_reward",
            reference_id=user_reward.id,
            metadata_json={"rewardTitle": reward.title, "couponCode": coupon_code},
        )
    )

    db.commit()
    db.refresh(user_reward)

    return api_success(
        {
            "redemptionId": user_reward.id,
            "rewardId": reward.id,
            "rewardTitle": reward.title,
            "status": "COMPLETED",
            "coinsDeducted": reward.bitecoin_cost,
            "newBalance": fresh_user.bitecoin_balance,
            "unlockedPayload": coupon_code,
            "unlockedAt": user_reward.redeemed_at.isoformat() + "Z",
        }
    )


@router.get("/bitecoins/ledger")
def get_bitecoin_ledger(current_user: User = Depends(get_active_user), db: Session = Depends(get_db)):
    entries = db.scalars(
        select(BitecoinLedger)
        .where(BitecoinLedger.user_id == current_user.id)
        .order_by(BitecoinLedger.created_at.desc())
        .limit(50)
    ).all()

    return api_success(
        [
            {
                "id": e.id,
                "userId": e.user_id,
                "amount": e.amount,
                "transactionType": e.transaction_type,
                "status": e.status,
                "referenceType": e.reference_type,
                "referenceId": e.reference_id,
                "metadata": e.metadata_json,
                "createdAt": e.created_at.isoformat() + "Z",
            }
            for e in entries
        ]
    )
