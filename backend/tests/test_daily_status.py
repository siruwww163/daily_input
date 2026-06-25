"""Tests for the daily nutrition status endpoint."""

from datetime import date, time

from fastapi.testclient import TestClient

from backend.app.database.connection import get_db
from backend.app.database.models import Food, MealLog
from backend.app.main import app


def test_daily_status_returns_goals_remaining_and_exceeded(db) -> None:
    food = Food(food_name="Test Food")
    db.add(food)
    db.flush()
    db.add(
        MealLog(
            date=date(2026, 6, 25),
            time=time(12, 30),
            meal_type="Lunch",
            food_id=food.food_id,
            food_name=food.food_name,
            grams=100,
            calories=500,
            protein=30,
            fat=70,
            carbs=50,
            sodium=2500,
            fiber=10,
        )
    )
    db.commit()

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            response = client.get(
                "/analytics/daily-status",
                params={"status_date": "2026-06-25"},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    payload = response.json()
    assert payload["calories"]["remaining"] == 1500
    assert payload["protein"]["completion_rate"] == 33.33
    assert payload["fat"]["exceeded"] == 5
    assert payload["sodium"]["exceeded"] == 200
