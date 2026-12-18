import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ENUM, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

theme_preference_enum = ENUM("light", "dark", "system", name="ThemePreference", create_type=False)
meal_type_enum = ENUM("breakfast", "lunch", "dinner", "snack", name="MealType", create_type=False)
logged_via_enum = ENUM("ai_text", "ai_photo", "barcode", "manual", name="LoggedVia", create_type=False)
transaction_type_enum = ENUM(
    "EARN_MEAL_LOG",
    "EARN_STREAK_BONUS",
    "EARN_REFERRAL_BONUS",
    "EARN_CHALLENGE",
    "EARN_MILESTONE",
    "REDEEM_REWARD",
    "ADMIN_ADJUSTMENT",
    name="TransactionType",
    create_type=False,
)
ledger_status_enum = ENUM("PENDING", "COMPLETED", "CANCELLED", name="LedgerStatus", create_type=False)
referral_status_enum = ENUM("PENDING", "VERIFIED", "FLAGGED", "EXPIRED", name="ReferralStatus", create_type=False)


def utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    auth_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    full_name: Mapped[str | None] = mapped_column(String, nullable=True)
    referral_code: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    referred_by_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True
    )
    bitecoin_balance: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    dietary_preferences: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=lambda: {"vegan": False, "keto": False, "allergies": []},
    )
    macro_targets: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=lambda: {"daily_calories": 2000, "protein_g": 150, "carbs_g": 200, "fat_g": 65},
    )
    theme_preference: Mapped[str] = mapped_column(theme_preference_enum, nullable=False, default="system")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now_naive, onupdate=utc_now_naive
    )

    meals: Mapped[list["Meal"]] = relationship("Meal", back_populates="user", cascade="all, delete-orphan")
    ledger_entries: Mapped[list["BitecoinLedger"]] = relationship(
        "BitecoinLedger", back_populates="user", cascade="all, delete-orphan"
    )
    user_rewards: Mapped[list["UserReward"]] = relationship(
        "UserReward", back_populates="user", cascade="all, delete-orphan"
    )


class Meal(Base):
    __tablename__ = "meals"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(
        String, ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    meal_type: Mapped[str] = mapped_column(meal_type_enum, nullable=False)
    logged_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)
    total_calories: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_protein_g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_carbs_g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_fat_g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    logged_via: Mapped[str] = mapped_column(logged_via_enum, nullable=False)
    ai_raw_input: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)

    user: Mapped[User] = relationship("User", back_populates="meals")
    items: Mapped[list["MealItem"]] = relationship(
        "MealItem", back_populates="meal", cascade="all, delete-orphan", order_by="MealItem.created_at"
    )


class MealItem(Base):
    __tablename__ = "meal_items"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    meal_id: Mapped[str] = mapped_column(
        String, ForeignKey("meals.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    food_name: Mapped[str] = mapped_column(String, nullable=False)
    serving_size_g: Mapped[float] = mapped_column(Float, nullable=False, default=100.0)
    calories: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    protein_g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    carbs_g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fat_g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    micronutrients: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    source_provider: Mapped[str] = mapped_column(String, nullable=False, default="internal")
    external_food_id: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)

    meal: Mapped[Meal] = relationship("Meal", back_populates="items")


class FoodCache(Base):
    __tablename__ = "food_cache"

    external_id: Mapped[str] = mapped_column(String, primary_key=True)
    source_provider: Mapped[str] = mapped_column(String, nullable=False)
    barcode: Mapped[str | None] = mapped_column(String, unique=True, nullable=True)
    food_name: Mapped[str] = mapped_column(String, nullable=False)
    standardized_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    cached_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)


class BitecoinLedger(Base):
    __tablename__ = "bitecoin_ledger"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(
        String, ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    transaction_type: Mapped[str] = mapped_column(transaction_type_enum, nullable=False)
    status: Mapped[str] = mapped_column(ledger_status_enum, nullable=False, default="COMPLETED")
    reference_type: Mapped[str | None] = mapped_column(String, nullable=True)
    reference_id: Mapped[str | None] = mapped_column(String, nullable=True)
    metadata_json: Mapped[dict] = mapped_column("metadata", JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)

    user: Mapped[User] = relationship("User", back_populates="ledger_entries")


class Referral(Base):
    __tablename__ = "referrals"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    referrer_id: Mapped[str] = mapped_column(
        String, ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    referee_id: Mapped[str] = mapped_column(
        String, ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), unique=True, nullable=False
    )
    status: Mapped[str] = mapped_column(referral_status_enum, nullable=False, default="PENDING")
    reward_coins: Mapped[int] = mapped_column(Integer, nullable=False, default=50)
    device_fingerprint: Mapped[str | None] = mapped_column(String, nullable=True)
    ip_hash: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Reward(Base):
    __tablename__ = "rewards"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    bitecoin_cost: Mapped[int] = mapped_column(Integer, nullable=False)
    reward_category: Mapped[str] = mapped_column(String, nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    user_rewards: Mapped[list["UserReward"]] = relationship(
        "UserReward", back_populates="reward", cascade="all, delete-orphan"
    )


class UserReward(Base):
    __tablename__ = "user_rewards"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(
        String, ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    reward_id: Mapped[str] = mapped_column(
        String, ForeignKey("rewards.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    coupon_code: Mapped[str | None] = mapped_column(String, nullable=True)
    redeemed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)
    redeem_status: Mapped[str] = mapped_column(String, nullable=False, default="active")

    user: Mapped[User] = relationship("User", back_populates="user_rewards")
    reward: Mapped[Reward] = relationship("Reward", back_populates="user_rewards")
