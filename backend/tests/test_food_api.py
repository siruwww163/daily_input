"""Tests for local food management endpoints."""

from fastapi.testclient import TestClient

from backend.app.database.connection import get_db
from backend.app.main import app


def test_create_list_and_update_food(db) -> None:
    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            created = client.post(
                "/foods",
                json={
                    "food_name": "米饭",
                    "calories_per_100g": 116,
                    "protein_per_100g": 2.6,
                    "fat_per_100g": 0.3,
                    "carbs_per_100g": 25.9,
                    "sodium_per_100g": 2,
                    "fiber_per_100g": 0.3,
                    "source": "manual",
                },
            )
            assert created.status_code == 201
            food_id = created.json()["food_id"]

            listed = client.get("/foods", params={"query": "米"})
            assert listed.status_code == 200
            assert len(listed.json()) == 1

            updated = client.patch(
                f"/foods/{food_id}",
                json={"calories_per_100g": 118},
            )
            assert updated.status_code == 200
            assert updated.json()["calories_per_100g"] == 118
    finally:
        app.dependency_overrides.clear()
