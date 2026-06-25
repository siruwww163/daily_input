"""Deterministic nutrition calculations."""

from backend.app.database.models import Food
from backend.app.schemas.meal import NutritionTotals


NUTRIENT_FIELDS = ("calories", "protein", "fat", "carbs", "sodium", "fiber")


def calculate_food_nutrition(food: Food, grams: float) -> NutritionTotals:
    factor = grams / 100
    return NutritionTotals(
        calories=_round(food.calories_per_100g * factor),
        protein=_round(food.protein_per_100g * factor),
        fat=_round(food.fat_per_100g * factor),
        carbs=_round(food.carbs_per_100g * factor),
        sodium=_round(food.sodium_per_100g * factor),
        fiber=_round(food.fiber_per_100g * factor),
    )


def sum_nutrition(values: list[NutritionTotals]) -> NutritionTotals:
    return NutritionTotals(
        **{
            field: _round(sum(getattr(value, field) for value in values))
            for field in NUTRIENT_FIELDS
        }
    )


def empty_nutrition() -> NutritionTotals:
    return NutritionTotals(
        calories=0,
        protein=0,
        fat=0,
        carbs=0,
        sodium=0,
        fiber=0,
    )


def _round(value: float) -> float:
    return round(value, 2)
