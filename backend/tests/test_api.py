import time
from fastapi.testclient import TestClient
from sqlalchemy import select
from app.database import SessionLocal
from app.main import app
from app.models import User

client = TestClient(app)


def test_health_endpoint():
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["data"]["database"] == "connected"
    assert body["data"]["service"] == "BiteWise FastAPI"


def test_full_postgresql_crud_flow():
    test_email = f"pytest_{int(time.time() * 1000)}@bitewise.app"
    try:
        # 1. Signup
        signup_res = client.post(
            "/api/v1/auth/signup",
            json={"email": test_email, "password": "password123", "fullName": "Pytest User"},
        )
        assert signup_res.status_code == 201
        token = signup_res.json()["data"]["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Login + Me
        login_res = client.post(
            "/api/v1/auth/login",
            json={"email": test_email, "password": "password123"},
        )
        assert login_res.status_code == 200
        me_res = client.get("/api/v1/auth/me", headers=headers)
        assert me_res.status_code == 200
        assert me_res.json()["data"]["email"] == test_email

        # 3. Profile update
        prof_res = client.put(
            "/api/v1/user/profile",
            headers=headers,
            json={
                "fullName": "Updated Pytest User",
                "macroTargets": {"daily_calories": 2300, "protein_g": 180, "carbs_g": 240, "fat_g": 75},
            },
        )
        assert prof_res.status_code == 200
        assert prof_res.json()["data"]["fullName"] == "Updated Pytest User"

        # 4. Meals CRUD
        create_meal_res = client.post(
            "/api/v1/meals",
            headers=headers,
            json={
                "mealType": "lunch",
                "loggedVia": "manual",
                "name": "Quinoa Bowl",
                "unit": "g",
                "portionQuantity": 200,
                "calories": 240,
                "proteinG": 8.8,
                "carbsG": 42.6,
                "fatG": 3.8,
            },
        )
        assert create_meal_res.status_code == 201
        item_id = create_meal_res.json()["data"]["items"][0]["id"]

        list_meals_res = client.get("/api/v1/meals", headers=headers)
        assert list_meals_res.status_code == 200
        assert list_meals_res.json()["data"]["summary"]["totalCalories"] == 240

        upd_meal_res = client.put(
            f"/api/v1/meals/items/{item_id}",
            headers=headers,
            json={"portionQuantity": 250, "calories": 300},
        )
        assert upd_meal_res.status_code == 200
        assert upd_meal_res.json()["data"]["calories"] == 300

        # 5. Rewards & Ledger
        rewards_res = client.get("/api/v1/rewards", headers=headers)
        assert rewards_res.status_code == 200
        affordable = next(r for r in rewards_res.json()["data"] if r["cost"] <= 55)
        redeem_res = client.post("/api/v1/rewards/redeem", headers=headers, json={"rewardId": affordable["id"]})
        assert redeem_res.status_code == 200
        assert redeem_res.json()["data"]["newBalance"] == 55 - affordable["cost"]

        ledger_res = client.get("/api/v1/bitecoins/ledger", headers=headers)
        assert ledger_res.status_code == 200
        assert len(ledger_res.json()["data"]) == 3

        # 6. Referrals
        ref_res = client.get("/api/v1/referrals", headers=headers)
        assert ref_res.status_code == 200
        assert "referralLink" in ref_res.json()["data"]

        # 7. Delete meal item
        del_res = client.delete(f"/api/v1/meals/{item_id}", headers=headers)
        assert del_res.status_code == 200
    finally:
        db = SessionLocal()
        try:
            user = db.scalar(select(User).where(User.email == test_email))
            if user:
                db.delete(user)
                db.commit()
        finally:
            db.close()
