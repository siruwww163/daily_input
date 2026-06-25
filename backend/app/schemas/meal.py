"""Schemas for text meal parsing and nutrition results."""

from datetime import date, time
from typing import Literal

from pydantic import BaseModel, Field, field_serializer


class TextMealRequest(BaseModel):
    text: str = Field(min_length=1, examples=["今天午饭吃了番茄炒蛋250g，米饭150g"])


class ParsedMealItem(BaseModel):
    food_name: str
    grams: float = Field(gt=0)


class ParsedMeal(BaseModel):
    date: date
    time: time
    meal_type: str
    items: list[ParsedMealItem]

    @field_serializer("time")
    def serialize_time(self, value: time) -> str:
        return value.strftime("%H:%M")


class NutritionTotals(BaseModel):
    calories: float
    protein: float
    fat: float
    carbs: float
    sodium: float
    fiber: float


class LoggedMealItem(ParsedMealItem):
    food_id: int
    nutrition: NutritionTotals


class MealLoggedResponse(BaseModel):
    status: Literal["logged"] = "logged"
    parsed: ParsedMeal
    items: list[LoggedMealItem]
    meal_totals: NutritionTotals
    daily_totals: NutritionTotals


class NeedsLookupResponse(BaseModel):
    status: Literal["needs_lookup"] = "needs_lookup"
    parsed: ParsedMeal
    missing_foods: list[str]
