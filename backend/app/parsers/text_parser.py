"""Claude-powered parser for natural-language meal records."""

from datetime import datetime
import json
from typing import Any
from zoneinfo import ZoneInfo

from anthropic import Anthropic, APIError
from pydantic import ValidationError

from backend.app.config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from backend.app.schemas.meal import ParsedMeal


SYSTEM_PROMPT = """You extract meal logs into JSON.

Return only one valid JSON object with this exact shape:
{
  "date": "YYYY-MM-DD",
  "time": "HH:MM",
  "meal_type": "Breakfast|Lunch|Dinner|Snack|Unknown",
  "items": [
    {"food_name": "string", "grams": number}
  ]
}

Rules:
- Preserve food names in the user's language.
- Split every distinct food into its own item.
- Convert kg to grams.
- Use explicit weights when supplied.
- Convert explicit household quantities to a reasonable gram estimate only when
  the quantity is clear, such as "2 eggs" or "1 cup of milk".
- Do not invent foods.
- Every item must have a positive grams value.
- Resolve relative dates and omitted meal times using the supplied local
  datetime and these defaults: Breakfast 08:00, Lunch 12:30, Dinner 18:30,
  Snack 15:30, Unknown 12:00.
- Do not include markdown or explanatory text.
"""


class MealParserError(RuntimeError):
    """Raised when a meal cannot be parsed into the required structure."""


class MealParserConfigurationError(MealParserError):
    """Raised when Claude is not configured."""


class MealParserServiceError(MealParserError):
    """Raised when the Claude API cannot complete the parse."""


def parse_meal_text(
    text: str,
    *,
    timezone: str = "America/New_York",
    now: datetime | None = None,
    client: Anthropic | None = None,
) -> ParsedMeal:
    normalized = text.strip()
    if not normalized:
        raise ValueError("Meal text cannot be empty.")

    current = now or datetime.now(ZoneInfo(timezone))
    anthropic_client = client or _create_client()
    prompt = (
        f"Local timezone: {timezone}\n"
        f"Current local datetime: {current.isoformat()}\n"
        f"Meal record:\n{normalized}"
    )

    try:
        message = anthropic_client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=800,
            temperature=0,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
    except APIError as exc:
        raise MealParserServiceError("Claude could not parse the meal input.") from exc

    raw_text = _response_text(message)
    try:
        payload = json.loads(_extract_json_object(raw_text))
        parsed = _validate_parsed_meal(payload)
    except (json.JSONDecodeError, ValidationError, ValueError, TypeError) as exc:
        raise MealParserError(
            "Claude returned an invalid meal structure. Please make the meal "
            "description more explicit."
        ) from exc

    if not parsed.items:
        raise MealParserError("Claude did not find any food items.")
    return parsed


def _create_client() -> Anthropic:
    if not ANTHROPIC_API_KEY:
        raise MealParserConfigurationError(
            "ANTHROPIC_API_KEY is not configured."
        )
    return Anthropic(
        api_key=ANTHROPIC_API_KEY,
        timeout=30.0,
        max_retries=1,
    )


def _response_text(message: Any) -> str:
    text_parts = [
        block.text
        for block in message.content
        if getattr(block, "type", None) == "text"
    ]
    if not text_parts:
        raise MealParserError("Claude returned no text content.")
    return "\n".join(text_parts).strip()


def _extract_json_object(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found.")
    return stripped[start : end + 1]


def _validate_parsed_meal(payload: dict[str, Any]) -> ParsedMeal:
    if hasattr(ParsedMeal, "model_validate"):
        return ParsedMeal.model_validate(payload)
    return ParsedMeal.parse_obj(payload)
