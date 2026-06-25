"""SQLAlchemy models for the NutriAgent MVP."""

from datetime import date as date_type
from datetime import datetime, timezone
from datetime import time as time_type

from sqlalchemy import Date, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Profile(Base):
    __tablename__ = "profile"

    profile_id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    timezone: Mapped[str] = mapped_column(String(64), default="America/New_York")
    daily_calorie_goal: Mapped[float] = mapped_column(Float, default=2000.0)
    daily_protein_goal: Mapped[float] = mapped_column(Float, default=90.0)
    daily_fat_goal: Mapped[float] = mapped_column(Float, default=65.0)
    daily_carbs_goal: Mapped[float] = mapped_column(Float, default=250.0)
    daily_sodium_goal: Mapped[float] = mapped_column(Float, default=2300.0)
    daily_fiber_goal: Mapped[float] = mapped_column(Float, default=30.0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utc_now, onupdate=utc_now
    )


class Food(Base):
    __tablename__ = "foods"
    __table_args__ = (
        Index("ix_foods_food_name", "food_name"),
        Index("ix_foods_brand_name", "brand_name"),
        Index("ix_foods_barcode", "barcode"),
    )

    food_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    food_name: Mapped[str] = mapped_column(String(255), nullable=False)
    brand_name: Mapped[str | None] = mapped_column(String(255))
    barcode: Mapped[str | None] = mapped_column(String(64))
    calories_per_100g: Mapped[float] = mapped_column(Float, default=0.0)
    protein_per_100g: Mapped[float] = mapped_column(Float, default=0.0)
    fat_per_100g: Mapped[float] = mapped_column(Float, default=0.0)
    carbs_per_100g: Mapped[float] = mapped_column(Float, default=0.0)
    sodium_per_100g: Mapped[float] = mapped_column(Float, default=0.0)
    fiber_per_100g: Mapped[float] = mapped_column(Float, default=0.0)
    ingredients: Mapped[str | None] = mapped_column(Text)
    additives: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(64), default="local")
    source_reference: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float | None] = mapped_column(Float)
    last_updated: Mapped[datetime] = mapped_column(
        DateTime, default=utc_now, onupdate=utc_now
    )

    meal_logs: Mapped[list["MealLog"]] = relationship(back_populates="food")


class Upload(Base):
    __tablename__ = "uploads"

    upload_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    upload_type: Mapped[str] = mapped_column(String(32), nullable=False)
    extracted_text: Mapped[str | None] = mapped_column(Text)
    parser_result: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    meal_logs: Mapped[list["MealLog"]] = relationship(back_populates="upload")


class MealLog(Base):
    __tablename__ = "meal_logs"
    __table_args__ = (Index("ix_meal_logs_date", "date"),)

    log_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[date_type] = mapped_column(Date, nullable=False)
    time: Mapped[time_type] = mapped_column(nullable=False)
    meal_type: Mapped[str] = mapped_column(String(32), nullable=False)
    food_id: Mapped[int] = mapped_column(ForeignKey("foods.food_id"), nullable=False)
    food_name: Mapped[str] = mapped_column(String(255), nullable=False)
    grams: Mapped[float] = mapped_column(Float, nullable=False)
    calories: Mapped[float] = mapped_column(Float, default=0.0)
    protein: Mapped[float] = mapped_column(Float, default=0.0)
    fat: Mapped[float] = mapped_column(Float, default=0.0)
    carbs: Mapped[float] = mapped_column(Float, default=0.0)
    sodium: Mapped[float] = mapped_column(Float, default=0.0)
    fiber: Mapped[float] = mapped_column(Float, default=0.0)
    input_method: Mapped[str] = mapped_column(String(32), default="manual")
    upload_id: Mapped[int | None] = mapped_column(ForeignKey("uploads.upload_id"))
    confidence: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    food: Mapped[Food] = relationship(back_populates="meal_logs")
    upload: Mapped[Upload | None] = relationship(back_populates="meal_logs")


class DailySummary(Base):
    __tablename__ = "daily_summary"

    date: Mapped[date_type] = mapped_column(Date, primary_key=True)
    total_calories: Mapped[float] = mapped_column(Float, default=0.0)
    total_protein: Mapped[float] = mapped_column(Float, default=0.0)
    total_fat: Mapped[float] = mapped_column(Float, default=0.0)
    total_carbs: Mapped[float] = mapped_column(Float, default=0.0)
    total_sodium: Mapped[float] = mapped_column(Float, default=0.0)
    total_fiber: Mapped[float] = mapped_column(Float, default=0.0)
    calorie_completion_rate: Mapped[float] = mapped_column(Float, default=0.0)
    protein_completion_rate: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utc_now, onupdate=utc_now
    )


class WeeklySummary(Base):
    __tablename__ = "weekly_summary"

    week_start: Mapped[date_type] = mapped_column(Date, primary_key=True)
    week_end: Mapped[date_type] = mapped_column(Date, nullable=False)
    avg_calories: Mapped[float] = mapped_column(Float, default=0.0)
    avg_protein: Mapped[float] = mapped_column(Float, default=0.0)
    avg_fat: Mapped[float] = mapped_column(Float, default=0.0)
    avg_carbs: Mapped[float] = mapped_column(Float, default=0.0)
    avg_sodium: Mapped[float] = mapped_column(Float, default=0.0)
    avg_fiber: Mapped[float] = mapped_column(Float, default=0.0)
    goal_completion_rate: Mapped[float] = mapped_column(Float, default=0.0)
    most_frequent_foods: Mapped[str | None] = mapped_column(Text)
    trend_summary: Mapped[str | None] = mapped_column(Text)
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
