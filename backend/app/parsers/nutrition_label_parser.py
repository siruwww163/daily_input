"""Claude Vision parser for Nutrition Facts labels."""

import base64
import json
from typing import Any

from anthropic import Anthropic, APIError
from pydantic import ValidationError

from backend.app.config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from backend.app.schemas.upload import NutritionLabelExtraction


SYSTEM_PROMPT = """You perform OCR and structured extraction from Nutrition
Facts label images. Do not provide health advice.

Return only one valid JSON object with exactly these keys:
{
  "food_name": "string",
  "brand_name": "string or null",
  "serving_size": "string or null",
  "servings_per_container": "string or null",
  "calories": 0,
  "protein_g": 0,
  "fat_g": 0,
  "carbs_g": 0,
  "sodium_mg": 0,
  "fiber_g": 0,
  "basis": "per_serving",
  "confidence": 0.0
}

Rules:
- Extract nutrient values for one serving, not the whole container.
- Keep serving_size exactly as printed when possible, including grams.
- Use 0 only when a nutrient is explicitly zero or absent from the label.
- confidence must be between 0 and 1.
- Do not calculate per-100g values.
- Do not include markdown or explanatory text.
"""


class NutritionLabelParserError(RuntimeError):
    """Raised when a label cannot be parsed."""


class NutritionLabelConfigurationError(NutritionLabelParserError):
    """Raised when Claude is not configured."""


class NutritionLabelServiceError(NutritionLabelParserError):
    """Raised when the Claude API request fails."""


def parse_nutrition_label(
    image_bytes: bytes,
    media_type: str,
    *,
    food_name: str,
    brand_name: str | None = None,
    serving_size: str | None = None,
    client: Anthropic | None = None,
) -> tuple[NutritionLabelExtraction, str]:
    anthropic_client = client or _create_client()
    image_data = base64.standard_b64encode(image_bytes).decode("utf-8")
    context = (
        f"User-provided food name: {food_name}\n"
        f"User-provided brand name: {brand_name or 'not provided'}\n"
        f"User-provided serving size: {serving_size or 'not provided'}\n"
        "Read the Nutrition Facts label and return the required JSON."
    )

    try:
        message = anthropic_client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=1000,
            temperature=0,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {"type": "text", "text": context},
                    ],
                }
            ],
        )
    except APIError as exc:
        raise NutritionLabelServiceError(
            "Claude could not read the Nutrition Facts label."
        ) from exc

    raw_text = _response_text(message)
    try:
        payload = json.loads(_extract_json_object(raw_text))
        payload["food_name"] = food_name.strip()
        if brand_name is not None:
            payload["brand_name"] = brand_name.strip() or None
        if serving_size is not None:
            payload["serving_size"] = serving_size.strip() or None
        extraction = NutritionLabelExtraction.model_validate(payload)
    except (json.JSONDecodeError, ValidationError, ValueError, TypeError) as exc:
        raise NutritionLabelParserError(
            "Claude returned an invalid Nutrition Facts structure."
        ) from exc

    return extraction, raw_text


def _create_client() -> Anthropic:
    if not ANTHROPIC_API_KEY:
        raise NutritionLabelConfigurationError(
            "ANTHROPIC_API_KEY is not configured."
        )
    return Anthropic(
        api_key=ANTHROPIC_API_KEY,
        timeout=45.0,
        max_retries=1,
    )


def _response_text(message: Any) -> str:
    parts = [
        block.text
        for block in message.content
        if getattr(block, "type", None) == "text"
    ]
    if not parts:
        raise NutritionLabelParserError("Claude returned no text content.")
    return "\n".join(parts).strip()


def _extract_json_object(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found.")
    return text[start : end + 1]
