"""Schemas for daily nutrition status."""

from datetime import date

from pydantic import BaseModel


class NutritionMetricStatus(BaseModel):
    consumed: float
    goal: float
    remaining: float
    exceeded: float
    completion_rate: float


class DailyStatusResponse(BaseModel):
    date: date
    calories: NutritionMetricStatus
    protein: NutritionMetricStatus
    fat: NutritionMetricStatus
    carbs: NutritionMetricStatus
    sodium: NutritionMetricStatus
    fiber: NutritionMetricStatus
