"""Schemas for Nutrition Facts label uploads."""

from typing import Literal

from pydantic import BaseModel, Field

from backend.app.schemas.food import FoodCreate


class NutritionLabelExtraction(BaseModel):
    food_name: str
    brand_name: str | None = None
    serving_size: str | None = None
    servings_per_container: str | None = None
    calories: float = Field(ge=0)
    protein_g: float = Field(ge=0)
    fat_g: float = Field(ge=0)
    carbs_g: float = Field(ge=0)
    sodium_mg: float = Field(ge=0)
    fiber_g: float = Field(ge=0)
    basis: Literal["per_serving"]
    confidence: float = Field(ge=0, le=1)


class NutritionLabelUploadResponse(BaseModel):
    status: Literal["ready_for_confirmation", "needs_serving_grams"]
    upload_id: int
    label: NutritionLabelExtraction
    serving_grams: float | None = None
    food_candidate: FoodCreate | None = None
