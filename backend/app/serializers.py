from datetime import datetime, timezone
from app.models import MealItem, User


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def api_success(data: object = None, **extra: object) -> dict:
    payload: dict = {"success": True, "data": data, "meta": {"timestamp": iso_now()}}
    payload.update(extra)
    return payload


def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "fullName": user.full_name or "",
        "referralCode": user.referral_code,
        "bitecoinBalance": user.bitecoin_balance,
        "themePreference": user.theme_preference,
        "dietaryPreferences": user.dietary_preferences,
        "macroTargets": user.macro_targets,
    }


def format_meal_item(item: MealItem) -> dict:
    meta = item.micronutrients if isinstance(item.micronutrients, dict) else {}
    qty = item.serving_size_g or 100.0
    factor = qty / 100.0 if qty else 1.0
    unit = "ml" if meta.get("unit") == "ml" else "g"

    base_per_100 = meta.get("basePer100") or {
        "calories": round(item.calories / factor, 1),
        "proteinG": round(item.protein_g / factor, 1),
        "carbsG": round(item.carbs_g / factor, 1),
        "fatG": round(item.fat_g / factor, 1),
    }

    return {
        "id": item.id,
        "mealId": item.meal_id,
        "name": item.food_name,
        "unit": unit,
        "portionQuantity": qty,
        "basePer100": base_per_100,
        "calories": item.calories,
        "proteinG": item.protein_g,
        "carbsG": item.carbs_g,
        "fatG": item.fat_g,
        "source": item.source_provider,
    }
