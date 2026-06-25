"""Tests for Nutrition Facts label parsing and upload processing."""

import json
from types import SimpleNamespace

from sqlalchemy import func, select

from backend.app.database.models import Food, Upload
from backend.app.parsers.nutrition_label_parser import parse_nutrition_label
from backend.app.schemas.upload import NutritionLabelExtraction
from backend.app.services.nutrition_label_service import process_nutrition_label


LABEL_WITH_GRAMS = NutritionLabelExtraction(
    food_name="Protein Bar",
    brand_name="Example",
    serving_size="1 bar (40g)",
    servings_per_container="5",
    calories=160,
    protein_g=10,
    fat_g=6,
    carbs_g=20,
    sodium_mg=180,
    fiber_g=4,
    basis="per_serving",
    confidence=0.96,
)


class FakeMessages:
    def __init__(self, response_text: str) -> None:
        self.response_text = response_text
        self.last_request = None

    def create(self, **kwargs):
        self.last_request = kwargs
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text=self.response_text)]
        )


class FakeAnthropic:
    def __init__(self, response_text: str) -> None:
        self.messages = FakeMessages(response_text)


def test_mock_claude_vision_response_is_validated() -> None:
    client = FakeAnthropic(json.dumps(LABEL_WITH_GRAMS.model_dump()))

    label, raw_text = parse_nutrition_label(
        b"fake-png",
        "image/png",
        food_name="Protein Bar",
        brand_name="Example",
        client=client,
    )

    assert label.serving_size == "1 bar (40g)"
    assert label.protein_g == 10
    assert raw_text
    content = client.messages.last_request["messages"][0]["content"]
    assert content[0]["type"] == "image"
    assert content[0]["source"]["media_type"] == "image/png"


def test_40g_serving_converts_to_per_100g_and_writes_upload(db, tmp_path) -> None:
    def fake_parser(*args, **kwargs):
        return LABEL_WITH_GRAMS, json.dumps(LABEL_WITH_GRAMS.model_dump())

    result = process_nutrition_label(
        db,
        image_bytes=b"image-content",
        media_type="image/png",
        original_filename="label.png",
        food_name="Protein Bar",
        parser=fake_parser,
        upload_dir=tmp_path,
    )

    assert result.status == "ready_for_confirmation"
    assert result.serving_grams == 40
    assert result.food_candidate is not None
    assert result.food_candidate.calories_per_100g == 400
    assert result.food_candidate.protein_per_100g == 25
    assert result.food_candidate.sodium_per_100g == 450
    assert result.food_candidate.source_reference == f"upload:{result.upload_id}"

    upload = db.get(Upload, result.upload_id)
    assert upload is not None
    assert upload.upload_type == "nutrition_label"
    assert upload.status == "ready_for_confirmation"
    assert upload.original_filename == "label.png"
    assert db.scalar(select(func.count()).select_from(Upload)) == 1
    assert db.scalar(select(func.count()).select_from(Food)) == 0
    assert len(list(tmp_path.iterdir())) == 1


def test_missing_serving_grams_returns_needs_serving_grams(db, tmp_path) -> None:
    label = LABEL_WITH_GRAMS.model_copy(
        update={"serving_size": "1 bar"}
    )

    def fake_parser(*args, **kwargs):
        return label, json.dumps(label.model_dump())

    result = process_nutrition_label(
        db,
        image_bytes=b"image-content",
        media_type="image/jpeg",
        original_filename="label.jpg",
        food_name="Protein Bar",
        parser=fake_parser,
        upload_dir=tmp_path,
    )

    assert result.status == "needs_serving_grams"
    assert result.serving_grams is None
    assert result.food_candidate is None

    upload = db.get(Upload, result.upload_id)
    assert upload is not None
    assert upload.status == "needs_serving_grams"
