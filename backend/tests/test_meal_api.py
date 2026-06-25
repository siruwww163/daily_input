"""End-to-end API test for Claude parsing through local nutrition logging."""

from fastapi.testclient import TestClient

from backend.app.database.connection import get_db
from backend.app.database.models import Food
from backend.app.main import app
from backend.app.schemas.meal import ParsedMeal


def test_text_meal_endpoint_logs_known_foods(db, monkeypatch) -> None:
    db.add(
        Food(
            food_name="米饭",
            calories_per_100g=116,
            protein_per_100g=2.6,
            fat_per_100g=0.3,
            carbs_per_100g=25.9,
            sodium_per_100g=2,
            fiber_per_100g=0.3,
        )
    )
    db.commit()

    def fake_claude_parser(_: str, **__: object) -> ParsedMeal:
        return ParsedMeal(
            date="2026-06-25",
            time="12:30",
            meal_type="Lunch",
            items=[{"food_name": "米饭", "grams": 150}],
        )

    monkeypatch.setattr(
        "backend.app.services.meal_service.parse_meal_text",
        fake_claude_parser,
    )

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            response = client.post(
                "/meals/text",
                json={"text": "今天午饭吃了一碗米饭"},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "logged"
    assert payload["parsed"]["time"] == "12:30"
    assert payload["meal_totals"]["calories"] == 174.0
    assert payload["daily_totals"]["calories"] == 174.0
