import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.database import get_db
from app.models import BitecoinLedger, Meal, MealItem, User
from app.security import get_active_user
from app.serializers import api_success, format_meal_item

router = APIRouter()


class BasePer100Schema(BaseModel):
    calories: float = Field(ge=0)
    proteinG: float = Field(ge=0)
    carbsG: float = Field(ge=0)
    fatG: float = Field(ge=0)


class MealItemInput(BaseModel):
    name: str = Field(min_length=1)
    unit: Literal["g", "ml"] = "g"
    portionQuantity: float = Field(gt=0, default=100)
    basePer100: BasePer100Schema | None = None
    calories: float = Field(ge=0)
    proteinG: float = Field(ge=0)
    carbsG: float = Field(ge=0)
    fatG: float = Field(ge=0)
    source: str = "Manual"


class CreateMealRequest(BaseModel):
    mealType: Literal["breakfast", "lunch", "dinner", "snack"]
    loggedVia: Literal["ai_text", "ai_photo", "barcode", "manual"] = "manual"
    date: str | None = None
    aiRawInput: str | None = None
    items: list[MealItemInput] | None = None
    name: str | None = Field(default=None, min_length=1)
    unit: Literal["g", "ml"] | None = None
    portionQuantity: float | None = Field(default=None, gt=0)
    basePer100: BasePer100Schema | None = None
    calories: float | None = Field(default=None, ge=0)
    proteinG: float | None = Field(default=None, ge=0)
    carbsG: float | None = Field(default=None, ge=0)
    fatG: float | None = Field(default=None, ge=0)
    source: str | None = None


class UpdateMealItemRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    unit: Literal["g", "ml"] | None = None
    portionQuantity: float | None = Field(default=None, gt=0)
    basePer100: BasePer100Schema | None = None
    calories: float | None = Field(default=None, ge=0)
    proteinG: float | None = Field(default=None, ge=0)
    carbsG: float | None = Field(default=None, ge=0)
    fatG: float | None = Field(default=None, ge=0)
    source: str | None = None


def _get_day_bounds(date_param: str | None) -> tuple[str, datetime, datetime]:
    if date_param and re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_param):
        target = date_param
    else:
        target = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    start = datetime.strptime(target, "%Y-%m-%d")
    end = start + timedelta(days=1)
    return target, start, end


def _recalculate_meal_totals(db: Session, meal_id: str) -> None:
    items = db.scalars(select(MealItem).where(MealItem.meal_id == meal_id)).all()
    if not items:
        meal = db.scalar(select(Meal).where(Meal.id == meal_id))
        if meal:
            db.delete(meal)
        return

    meal = db.scalar(select(Meal).where(Meal.id == meal_id))
    if meal:
        meal.total_calories = round(sum(i.calories for i in items), 1)
        meal.total_protein_g = round(sum(i.protein_g for i in items), 1)
        meal.total_carbs_g = round(sum(i.carbs_g for i in items), 1)
        meal.total_fat_g = round(sum(i.fat_g for i in items), 1)


@router.get("/meals")
def list_meals(
    date: str | None = Query(default=None),
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db),
):
    date_str, start, end = _get_day_bounds(date)
    meals = db.scalars(
        select(Meal)
        .options(selectinload(Meal.items))
        .where(Meal.user_id == current_user.id, Meal.logged_at >= start, Meal.logged_at < end)
        .order_by(Meal.created_at.asc())
    ).all()

    grouped: dict[str, list[dict]] = {"breakfast": [], "lunch": [], "dinner": [], "snack": []}
    total_cal = 0.0
    total_p = 0.0
    total_c = 0.0
    total_f = 0.0

    for meal in meals:
        for item in meal.items:
            grouped[meal.meal_type].append(format_meal_item(item))
            total_cal += item.calories
            total_p += item.protein_g
            total_c += item.carbs_g
            total_f += item.fat_g

    return api_success(
        {
            "loggedAt": date_str,
            "summary": {
                "totalCalories": round(total_cal, 1),
                "totalProteinG": round(total_p, 1),
                "totalCarbsG": round(total_c, 1),
                "totalFatG": round(total_f, 1),
            },
            "meals": grouped,
        }
    )


@router.post("/meals", status_code=201)
def create_meal(
    payload: CreateMealRequest,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db),
):
    _, start, end = _get_day_bounds(payload.date)

    if payload.items and len(payload.items) > 0:
        items_to_insert = payload.items
    elif payload.name:
        items_to_insert = [
            MealItemInput(
                name=payload.name,
                unit=payload.unit or "g",
                portionQuantity=payload.portionQuantity or 100.0,
                basePer100=payload.basePer100,
                calories=payload.calories or 0.0,
                proteinG=payload.proteinG or 0.0,
                carbsG=payload.carbsG or 0.0,
                fatG=payload.fatG or 0.0,
                source=payload.source or "Manual",
            )
        ]
    else:
        raise HTTPException(
            status_code=400,
            detail={"code": "VALIDATION_ERROR", "message": "At least one meal item is required."},
        )

    meal = db.scalar(
        select(Meal).where(
            Meal.user_id == current_user.id,
            Meal.meal_type == payload.mealType,
            Meal.logged_at >= start,
            Meal.logged_at < end,
        )
    )
    is_first_entry = meal is None
    if meal is None:
        meal = Meal(
            id=str(uuid.uuid4()),
            user_id=current_user.id,
            meal_type=payload.mealType,
            logged_at=start + timedelta(hours=12),
            logged_via=payload.loggedVia,
            ai_raw_input=payload.aiRawInput,
        )
        db.add(meal)
        db.flush()

    created_items: list[MealItem] = []
    for it in items_to_insert:
        qty = it.portionQuantity or 100.0
        factor = qty / 100.0 if qty else 1.0
        base_per_100 = (
            it.basePer100.model_dump()
            if it.basePer100
            else {
                "calories": round(it.calories / factor, 1),
                "proteinG": round(it.proteinG / factor, 1),
                "carbsG": round(it.carbsG / factor, 1),
                "fatG": round(it.fatG / factor, 1),
            }
        )
        item = MealItem(
            id=str(uuid.uuid4()),
            meal_id=meal.id,
            food_name=it.name,
            serving_size_g=qty,
            calories=it.calories,
            protein_g=it.proteinG,
            carbs_g=it.carbsG,
            fat_g=it.fatG,
            source_provider=it.source or "Manual",
            micronutrients={"unit": it.unit, "basePer100": base_per_100},
        )
        db.add(item)
        created_items.append(item)

    db.flush()
    _recalculate_meal_totals(db, meal.id)

    earned_coins = 0
    if is_first_entry:
        earned_coins = 5
        current_user.bitecoin_balance += earned_coins
        db.add(
            BitecoinLedger(
                id=str(uuid.uuid4()),
                user_id=current_user.id,
                amount=earned_coins,
                transaction_type="EARN_MEAL_LOG",
                status="COMPLETED",
                reference_type="meal",
                reference_id=meal.id,
                metadata_json={"mealType": payload.mealType},
            )
        )

    db.commit()
    for item in created_items:
        db.refresh(item)

    return api_success(
        {
            "mealId": meal.id,
            "mealType": meal.meal_type,
            "items": [format_meal_item(item) for item in created_items],
            "earnedCoins": earned_coins,
        }
    )


@router.put("/meals/items/{item_id}")
def update_meal_item(
    item_id: str,
    payload: UpdateMealItemRequest,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db),
):
    existing = db.scalar(
        select(MealItem).join(Meal, MealItem.meal_id == Meal.id).where(MealItem.id == item_id, Meal.user_id == current_user.id)
    )
    if not existing:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Meal item not found."})

    prev_meta = dict(existing.micronutrients) if isinstance(existing.micronutrients, dict) else {}
    if payload.unit is not None:
        prev_meta["unit"] = payload.unit
    if payload.basePer100 is not None:
        prev_meta["basePer100"] = payload.basePer100.model_dump()

    if payload.name is not None:
        existing.food_name = payload.name
    if payload.portionQuantity is not None:
        existing.serving_size_g = payload.portionQuantity
    if payload.calories is not None:
        existing.calories = payload.calories
    if payload.proteinG is not None:
        existing.protein_g = payload.proteinG
    if payload.carbsG is not None:
        existing.carbs_g = payload.carbsG
    if payload.fatG is not None:
        existing.fat_g = payload.fatG
    if payload.source is not None:
        existing.source_provider = payload.source
    existing.micronutrients = prev_meta

    db.flush()
    _recalculate_meal_totals(db, existing.meal_id)
    db.commit()
    db.refresh(existing)

    return api_success(format_meal_item(existing))


@router.delete("/meals/{item_or_meal_id}")
def delete_meal_or_item(
    item_or_meal_id: str,
    current_user: User = Depends(get_active_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(MealItem)
        .join(Meal, MealItem.meal_id == Meal.id)
        .where(MealItem.id == item_or_meal_id, Meal.user_id == current_user.id)
    )
    if item:
        meal_id = item.meal_id
        db.delete(item)
        db.flush()
        _recalculate_meal_totals(db, meal_id)
        db.commit()
        return api_success({"deletedId": item_or_meal_id, "type": "item"})

    meal = db.scalar(select(Meal).where(Meal.id == item_or_meal_id, Meal.user_id == current_user.id))
    if not meal:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Meal or meal item not found."})

    db.delete(meal)
    db.commit()
    return api_success({"deletedId": item_or_meal_id, "type": "meal"})
