"""Tests for the text meal logging workflow."""

from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import func, select

from backend.app.database.models import DailySummary, Food, MealLog
from backend.app.schemas.meal import (
    MealLoggedResponse,
    NeedsLookupResponse,
    ParsedMeal,
)
from backend.app.services.meal_service import log_text_meal


NOW = datetime(2026, 6, 25, 10, 0, tzinfo=ZoneInfo("America/New_York"))


def parsed_lunch(_: str, **__: object) -> ParsedMeal:
    return ParsedMeal(
        date="2026-06-25",
        time="12:30",
        meal_type="Lunch",
        items=[
            {"food_name": "番茄炒蛋", "grams": 250},
            {"food_name": "米饭", "grams": 150},
        ],
    )


def parsed_lunch_with_missing_food(_: str, **__: object) -> ParsedMeal:
    return ParsedMeal(
        date="2026-06-25",
        time="12:30",
        meal_type="Lunch",
        items=[
            {"food_name": "米饭", "grams": 150},
            {"food_name": "炒青菜", "grams": 200},
        ],
    )


def test_log_text_meal_updates_logs_and_daily_summary(db) -> None:
    db.add_all(
        [
            Food(
                food_name="番茄炒蛋",
                calories_per_100g=100,
                protein_per_100g=5,
                fat_per_100g=6,
                carbs_per_100g=4,
                sodium_per_100g=200,
                fiber_per_100g=1,
            ),
            Food(
                food_name="米饭",
                calories_per_100g=116,
                protein_per_100g=2.6,
                fat_per_100g=0.3,
                carbs_per_100g=25.9,
                sodium_per_100g=2,
                fiber_per_100g=0.3,
            ),
        ]
    )
    db.commit()

    result = log_text_meal(
        db,
        "今天午饭吃了番茄炒蛋250g，米饭150g",
        now=NOW,
        parser=parsed_lunch,
    )

    assert isinstance(result, MealLoggedResponse)
    assert result.meal_totals.calories == 424.0
    assert result.daily_totals.calories == 424.0
    assert db.scalar(select(func.count()).select_from(MealLog)) == 2

    summary = db.get(DailySummary, result.parsed.date)
    assert summary is not None
    assert summary.total_protein == 16.4
    assert summary.calorie_completion_rate == 21.2


def test_unknown_food_returns_needs_lookup_without_writes(db) -> None:
    db.add(Food(food_name="米饭", calories_per_100g=116))
    db.commit()

    result = log_text_meal(
        db,
        "今天午饭吃了米饭150g，炒青菜200g",
        now=NOW,
        parser=parsed_lunch_with_missing_food,
    )

    assert isinstance(result, NeedsLookupResponse)
    assert result.missing_foods == ["炒青菜"]
    assert db.scalar(select(func.count()).select_from(MealLog)) == 0
    assert db.scalar(select(func.count()).select_from(DailySummary)) == 0
