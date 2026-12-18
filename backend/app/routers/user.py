from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.security import get_active_user
from app.serializers import api_success, serialize_user

router = APIRouter()


class MacroTargetsInput(BaseModel):
    daily_calories: float = Field(gt=0)
    protein_g: float = Field(ge=0)
    carbs_g: float = Field(ge=0)
    fat_g: float = Field(ge=0)


class UpdateProfileRequest(BaseModel):
    fullName: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    themePreference: Literal["light", "dark", "system"] | None = None
    dietaryPreferences: dict | None = None
    macroTargets: MacroTargetsInput | None = None


class UpdateTargetsRequest(BaseModel):
    dailyCalories: float = Field(gt=0)
    proteinG: float = Field(ge=0)
    carbsG: float = Field(ge=0)
    fatG: float = Field(ge=0)


@router.get("/user/profile")
def get_profile(current_user: User = Depends(get_active_user)):
    return api_success(serialize_user(current_user))


@router.put("/user/profile")
def update_profile(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db),
):
    if payload.email is not None:
        normalized_email = payload.email.lower().strip()
        if normalized_email != current_user.email:
            conflict = db.scalar(select(User).where(User.email == normalized_email))
            if conflict:
                raise HTTPException(
                    status_code=400,
                    detail={"code": "EMAIL_EXISTS", "message": "Email is already in use by another account."},
                )
            current_user.email = normalized_email

    if payload.fullName is not None:
        current_user.full_name = payload.fullName.strip()
    if payload.themePreference is not None:
        current_user.theme_preference = payload.themePreference
    if payload.dietaryPreferences is not None:
        current_user.dietary_preferences = payload.dietaryPreferences
    if payload.macroTargets is not None:
        current_user.macro_targets = payload.macroTargets.model_dump()

    db.commit()
    db.refresh(current_user)
    return api_success(serialize_user(current_user))


@router.put("/user/targets")
def update_targets(
    payload: UpdateTargetsRequest,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db),
):
    targets = {
        "daily_calories": payload.dailyCalories,
        "protein_g": payload.proteinG,
        "carbs_g": payload.carbsG,
        "fat_g": payload.fatG,
    }
    current_user.macro_targets = targets
    db.commit()
    return api_success(targets)
