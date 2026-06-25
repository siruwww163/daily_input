"""Workflow for Nutrition Facts label uploads."""

from collections.abc import Callable
import json
from pathlib import Path
import re

from sqlalchemy.orm import Session

from backend.app.config import PROJECT_ROOT, UPLOAD_DIR
from backend.app.database.repository import add_upload
from backend.app.parsers.nutrition_label_parser import parse_nutrition_label
from backend.app.schemas.food import FoodCreate
from backend.app.schemas.upload import (
    NutritionLabelExtraction,
    NutritionLabelUploadResponse,
)
from backend.app.utils.files import save_upload, validate_image


SERVING_GRAMS_PATTERN = re.compile(
    r"(?<!\d)(\d+(?:\.\d+)?)\s*(?:g|grams?|克)(?![a-z])",
    re.IGNORECASE,
)


def process_nutrition_label(
    db: Session,
    *,
    image_bytes: bytes,
    media_type: str | None,
    original_filename: str,
    food_name: str,
    brand_name: str | None = None,
    serving_size: str | None = None,
    parser: Callable[..., tuple[NutritionLabelExtraction, str]] | None = None,
    upload_dir: Path = UPLOAD_DIR,
) -> NutritionLabelUploadResponse:
    validated_media_type = validate_image(image_bytes, media_type)
    file_path = save_upload(
        image_bytes,
        media_type=validated_media_type,
        upload_dir=upload_dir,
    )
    stored_path = _stored_file_path(file_path)
    label_parser = parser or parse_nutrition_label

    try:
        label, raw_text = label_parser(
            image_bytes,
            validated_media_type,
            food_name=food_name,
            brand_name=brand_name,
            serving_size=serving_size,
        )
    except Exception as exc:
        add_upload(
            db,
            file_path=stored_path,
            original_filename=original_filename,
            upload_type="nutrition_label",
            extracted_text=None,
            parser_result=json.dumps(
                {"error": str(exc)},
                ensure_ascii=False,
            ),
            status="failed",
        )
        raise

    serving_grams = extract_serving_grams(label.serving_size)
    candidate = (
        _to_food_candidate(label, serving_grams)
        if serving_grams is not None
        else None
    )
    status = (
        "ready_for_confirmation"
        if candidate is not None
        else "needs_serving_grams"
    )
    parser_result = {
        "label": label.model_dump(mode="json"),
        "serving_grams": serving_grams,
        "food_candidate": (
            candidate.model_dump(mode="json") if candidate is not None else None
        ),
    }
    upload = add_upload(
        db,
        file_path=stored_path,
        original_filename=original_filename,
        upload_type="nutrition_label",
        extracted_text=raw_text,
        parser_result=json.dumps(parser_result, ensure_ascii=False),
        status=status,
    )

    if candidate is not None:
        candidate.source_reference = f"upload:{upload.upload_id}"

    return NutritionLabelUploadResponse(
        status=status,
        upload_id=upload.upload_id,
        label=label,
        serving_grams=serving_grams,
        food_candidate=candidate,
    )


def extract_serving_grams(serving_size: str | None) -> float | None:
    if not serving_size:
        return None
    match = SERVING_GRAMS_PATTERN.search(serving_size)
    if not match:
        return None
    grams = float(match.group(1))
    return grams if grams > 0 else None


def _to_food_candidate(
    label: NutritionLabelExtraction,
    serving_grams: float,
) -> FoodCreate:
    factor = 100 / serving_grams
    return FoodCreate(
        food_name=label.food_name,
        brand_name=label.brand_name,
        calories_per_100g=_round(label.calories * factor),
        protein_per_100g=_round(label.protein_g * factor),
        fat_per_100g=_round(label.fat_g * factor),
        carbs_per_100g=_round(label.carbs_g * factor),
        sodium_per_100g=_round(label.sodium_mg * factor),
        fiber_per_100g=_round(label.fiber_g * factor),
        source="nutrition_label",
        confidence=label.confidence,
    )


def _stored_file_path(file_path: Path) -> str:
    try:
        return file_path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        return str(file_path.resolve())


def _round(value: float) -> float:
    return round(value, 2)
