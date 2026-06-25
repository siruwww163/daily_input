"""API test for Nutrition Facts label uploads."""

from fastapi.testclient import TestClient

from backend.app.database.connection import get_db
from backend.app.main import app
from backend.app.schemas.food import FoodCreate
from backend.app.schemas.upload import (
    NutritionLabelExtraction,
    NutritionLabelUploadResponse,
)


def test_nutrition_label_upload_endpoint_accepts_multipart(db, monkeypatch) -> None:
    def fake_process(*args, **kwargs):
        return NutritionLabelUploadResponse(
            status="ready_for_confirmation",
            upload_id=1,
            label=NutritionLabelExtraction(
                food_name="Protein Bar",
                brand_name=None,
                serving_size="40g",
                servings_per_container="5",
                calories=160,
                protein_g=10,
                fat_g=6,
                carbs_g=20,
                sodium_mg=180,
                fiber_g=4,
                basis="per_serving",
                confidence=0.95,
            ),
            serving_grams=40,
            food_candidate=FoodCreate(
                food_name="Protein Bar",
                calories_per_100g=400,
                protein_per_100g=25,
                fat_per_100g=15,
                carbs_per_100g=50,
                sodium_per_100g=450,
                fiber_per_100g=10,
                source="nutrition_label",
                confidence=0.95,
            ),
        )

    monkeypatch.setattr(
        "backend.app.api.uploads.process_nutrition_label",
        fake_process,
    )

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            response = client.post(
                "/uploads/nutrition-label",
                data={"food_name": "Protein Bar"},
                files={"image": ("label.png", b"fake-image", "image/png")},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["status"] == "ready_for_confirmation"
