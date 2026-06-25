"""Schemas for managing the local food knowledge base."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FoodBase(BaseModel):
    food_name: str = Field(min_length=1, max_length=255)
    brand_name: str | None = Field(default=None, max_length=255)
    barcode: str | None = Field(default=None, max_length=64)
    calories_per_100g: float = Field(default=0, ge=0)
    protein_per_100g: float = Field(default=0, ge=0)
    fat_per_100g: float = Field(default=0, ge=0)
    carbs_per_100g: float = Field(default=0, ge=0)
    sodium_per_100g: float = Field(default=0, ge=0)
    fiber_per_100g: float = Field(default=0, ge=0)
    ingredients: str | None = None
    additives: str | None = None
    source: str = Field(default="manual", max_length=64)
    source_reference: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)


class FoodCreate(FoodBase):
    pass


class FoodUpdate(BaseModel):
    food_name: str | None = Field(default=None, min_length=1, max_length=255)
    brand_name: str | None = Field(default=None, max_length=255)
    barcode: str | None = Field(default=None, max_length=64)
    calories_per_100g: float | None = Field(default=None, ge=0)
    protein_per_100g: float | None = Field(default=None, ge=0)
    fat_per_100g: float | None = Field(default=None, ge=0)
    carbs_per_100g: float | None = Field(default=None, ge=0)
    sodium_per_100g: float | None = Field(default=None, ge=0)
    fiber_per_100g: float | None = Field(default=None, ge=0)
    ingredients: str | None = None
    additives: str | None = None
    source: str | None = Field(default=None, max_length=64)
    source_reference: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)


class FoodResponse(FoodBase):
    model_config = ConfigDict(from_attributes=True)

    food_id: int
    last_updated: datetime
