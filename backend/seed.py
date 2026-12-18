import uuid
from datetime import datetime, timezone
from sqlalchemy import func, select
from app.database import SessionLocal
from app.models import BitecoinLedger, Meal, MealItem, Reward, User
from app.security import hash_password


def seed_database() -> None:
    db = SessionLocal()
    try:
        demo_email = "demo@bitewise.app"
        demo_user = db.scalar(select(User).where(User.email == demo_email))

        if not demo_user:
            demo_user = User(
                id=str(uuid.uuid4()),
                auth_id="local-demo-001",
                email=demo_email,
                password_hash=hash_password("password123"),
                full_name="Alex Morgan",
                referral_code="BW-ALEX88",
                bitecoin_balance=240,
                dietary_preferences={"vegan": False, "keto": False, "allergies": ["peanuts"]},
                macro_targets={"daily_calories": 2100, "protein_g": 160, "carbs_g": 210, "fat_g": 65},
                theme_preference="light",
            )
            db.add(demo_user)
            db.flush()

            db.add(
                BitecoinLedger(
                    id=str(uuid.uuid4()),
                    user_id=demo_user.id,
                    amount=240,
                    transaction_type="ADMIN_ADJUSTMENT",
                    status="COMPLETED",
                    reference_type="seed",
                    reference_id=demo_user.id,
                    metadata_json={"reason": "Initial seeded BiteCoins balance"},
                )
            )

        reward_count = db.scalar(select(func.count()).select_from(Reward)) or 0
        if reward_count == 0:
            db.add_all(
                [
                    Reward(
                        id=str(uuid.uuid4()),
                        title="7-Day High-Protein Smart AI Meal Plan",
                        description="Structured 7-day high protein meal plan customized to your macro targets.",
                        bitecoin_cost=100,
                        reward_category="AI Plans",
                        payload={"couponPrefix": "BW-PLAN7"},
                        is_active=True,
                    ),
                    Reward(
                        id=str(uuid.uuid4()),
                        title="Custom Obsidian OLED Dark Theme Pack",
                        description="Unlock exclusive pitch-black OLED dark mode theme for zero eye strain.",
                        bitecoin_cost=50,
                        reward_category="Themes",
                        payload={"couponPrefix": "BW-OLED"},
                        is_active=True,
                    ),
                    Reward(
                        id=str(uuid.uuid4()),
                        title="15% Off NutriPure Organic Protein Coupon",
                        description="Exclusive partner discount coupon code for clean plant-based protein powders.",
                        bitecoin_cost=150,
                        reward_category="Discounts",
                        payload={"couponPrefix": "BW-NUTRI15"},
                        is_active=True,
                    ),
                    Reward(
                        id=str(uuid.uuid4()),
                        title="Healthy Recipe PDF Card Bundle",
                        description="20+ printable gourmet macro-friendly recipe cards for fast meal prep.",
                        bitecoin_cost=75,
                        reward_category="Downloads",
                        payload={"couponPrefix": "BW-RECIPE20"},
                        is_active=True,
                    ),
                ]
            )

        meal_count = db.scalar(select(func.count()).select_from(Meal).where(Meal.user_id == demo_user.id)) or 0
        if meal_count == 0:
            today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            today_noon = datetime.strptime(f"{today_str} 12:00:00", "%Y-%m-%d %H:%M:%S")
            seed_meals = [
                (
                    "breakfast",
                    "manual",
                    [
                        ("Scrambled Eggs", 100.0, "g", 140.0, 12.0, 1.0, 10.0, {"calories": 140, "proteinG": 12, "carbsG": 1, "fatG": 10}, "Smart AI DB"),
                        ("Whole Milk", 200.0, "ml", 120.0, 6.4, 9.6, 6.4, {"calories": 60, "proteinG": 3.2, "carbsG": 4.8, "fatG": 3.2}, "USDA Liquid"),
                    ],
                ),
                (
                    "lunch",
                    "manual",
                    [
                        ("Grilled Chicken Breast", 150.0, "g", 248.0, 46.5, 0.0, 5.4, {"calories": 165, "proteinG": 31, "carbsG": 0, "fatG": 3.6}, "Smart AI DB"),
                    ],
                ),
                (
                    "dinner",
                    "manual",
                    [
                        ("Baked Salmon Fillet", 180.0, "g", 360.0, 39.6, 0.0, 21.6, {"calories": 200, "proteinG": 22, "carbsG": 0, "fatG": 12}, "Smart AI DB"),
                    ],
                ),
                (
                    "snack",
                    "barcode",
                    [
                        ("Greek Yogurt (Plain)", 150.0, "g", 130.0, 15.0, 6.0, 4.0, {"calories": 87, "proteinG": 10, "carbsG": 4, "fatG": 2.7}, "Open Food Facts"),
                    ],
                ),
            ]
            for meal_type, logged_via, items in seed_meals:
                meal = Meal(
                    id=str(uuid.uuid4()),
                    user_id=demo_user.id,
                    meal_type=meal_type,
                    logged_at=today_noon,
                    logged_via=logged_via,
                    total_calories=sum(i[3] for i in items),
                    total_protein_g=sum(i[4] for i in items),
                    total_carbs_g=sum(i[5] for i in items),
                    total_fat_g=sum(i[6] for i in items),
                )
                db.add(meal)
                db.flush()
                for name, qty, unit, cal, p, c, f, base, src in items:
                    db.add(
                        MealItem(
                            id=str(uuid.uuid4()),
                            meal_id=meal.id,
                            food_name=name,
                            serving_size_g=qty,
                            calories=cal,
                            protein_g=p,
                            carbs_g=c,
                            fat_g=f,
                            source_provider=src,
                            micronutrients={"unit": unit, "basePer100": base},
                        )
                    )

        db.commit()
        print("Seeded BiteWise PostgreSQL database successfully via Python.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
