"""Application workflow for logging a parsed text meal."""

from datetime import date, datetime
from typing import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.models import DailySummary, Food, MealLog, Profile
from backend.app.database.repository import get_food_by_name
from backend.app.parsers.text_parser import parse_meal_text
from backend.app.schemas.meal import (
    LoggedMealItem,
    MealLoggedResponse,
    NeedsLookupResponse,
    NutritionTotals,
    ParsedMeal,
    ParsedMealItem,
)
from backend.app.services.nutrition_calculator import (
    calculate_food_nutrition,
    empty_nutrition,
    sum_nutrition,
)


def log_text_meal(
    db: Session,
    text: str,
    *,
    now: datetime | None = None,
    parser: Callable[..., ParsedMeal] | None = None,
) -> MealLoggedResponse | NeedsLookupResponse:
    profile = db.get(Profile, 1)
    timezone = profile.timezone if profile else "America/New_York"
    meal_parser = parser or parse_meal_text
    parsed = meal_parser(text, timezone=timezone, now=now)

    resolved_foods: list[tuple[ParsedMealItem, Food]] = []
    missing_foods: list[str] = []

    for item in parsed.items:
        food = get_food_by_name(db, item.food_name)
        if food is None:
            missing_foods.append(item.food_name)
        else:
            resolved_foods.append((item, food))

    if missing_foods:
        return NeedsLookupResponse(
            parsed=parsed,
            missing_foods=list(dict.fromkeys(missing_foods)),
        )

    logged_items: list[LoggedMealItem] = []
    meal_nutrition_values: list[NutritionTotals] = []

    try:
        for item, food in resolved_foods:
            nutrition = calculate_food_nutrition(food, item.grams)
            meal_nutrition_values.append(nutrition)
            db.add(
                MealLog(
                    date=parsed.date,
                    time=parsed.time,
                    meal_type=parsed.meal_type,
                    food_id=food.food_id,
                    food_name=food.food_name,
                    grams=item.grams,
                    calories=nutrition.calories,
                    protein=nutrition.protein,
                    fat=nutrition.fat,
                    carbs=nutrition.carbs,
                    sodium=nutrition.sodium,
                    fiber=nutrition.fiber,
                    input_method="text",
                )
            )
            logged_items.append(
                LoggedMealItem(
                    food_id=food.food_id,
                    food_name=food.food_name,
                    grams=item.grams,
                    nutrition=nutrition,
                )
            )

        db.flush()
        daily_totals = _calculate_daily_totals(db, parsed.date)
        _upsert_daily_summary(db, parsed.date, daily_totals, profile)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return MealLoggedResponse(
        parsed=parsed,
        items=logged_items,
        meal_totals=sum_nutrition(meal_nutrition_values),
        daily_totals=daily_totals,
    )


def _calculate_daily_totals(db: Session, log_date: date) -> NutritionTotals:
    logs = db.scalars(
        select(MealLog).where(MealLog.date == log_date)
    ).all()
    if not logs:
        return empty_nutrition()

    return sum_nutrition(
        [
            NutritionTotals(
                calories=log.calories,
                protein=log.protein,
                fat=log.fat,
                carbs=log.carbs,
                sodium=log.sodium,
                fiber=log.fiber,
            )
            for log in logs
        ]
    )


def _upsert_daily_summary(
    db: Session,
    summary_date: date,
    totals: NutritionTotals,
    profile: Profile | None,
) -> None:
    summary = db.get(DailySummary, summary_date)
    if summary is None:
        summary = DailySummary(date=summary_date)
        db.add(summary)

    summary.total_calories = totals.calories
    summary.total_protein = totals.protein
    summary.total_fat = totals.fat
    summary.total_carbs = totals.carbs
    summary.total_sodium = totals.sodium
    summary.total_fiber = totals.fiber
    summary.calorie_completion_rate = _completion_rate(
        totals.calories,
        profile.daily_calorie_goal if profile else 0,
    )
    summary.protein_completion_rate = _completion_rate(
        totals.protein,
        profile.daily_protein_goal if profile else 0,
    )


def _completion_rate(consumed: float, goal: float) -> float:
    return round(consumed / goal * 100, 2) if goal > 0 else 0.0
