"""Simple repository functions for the NutriAgent MVP."""

from datetime import date
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database.models import DailySummary, Food, MealLog, Upload


def add_food(db: Session, **food_data: Any) -> Food:
    food = Food(**food_data)
    db.add(food)
    db.commit()
    db.refresh(food)
    return food


def get_food_by_name(db: Session, food_name: str) -> Food | None:
    statement = select(Food).where(
        Food.food_name.collate("NOCASE") == food_name.strip()
    )
    return db.scalar(statement)


def get_food_by_id(db: Session, food_id: int) -> Food | None:
    return db.get(Food, food_id)


def list_foods(
    db: Session,
    *,
    query: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Food]:
    statement = select(Food)
    if query:
        search = f"%{query.strip().lower()}%"
        statement = statement.where(
            func.lower(Food.food_name).like(search)
            | func.lower(func.coalesce(Food.brand_name, "")).like(search)
        )
    statement = statement.order_by(Food.food_name).offset(offset).limit(limit)
    return list(db.scalars(statement).all())


def update_food(db: Session, food: Food, **food_data: Any) -> Food:
    for field, value in food_data.items():
        if not hasattr(food, field):
            raise ValueError(f"Unknown Food field: {field}")
        setattr(food, field, value)
    db.commit()
    db.refresh(food)
    return food


def add_upload(db: Session, **upload_data: Any) -> Upload:
    upload = Upload(**upload_data)
    db.add(upload)
    db.commit()
    db.refresh(upload)
    return upload


def add_meal_log(db: Session, **meal_log_data: Any) -> MealLog:
    meal_log = MealLog(**meal_log_data)
    db.add(meal_log)
    db.commit()
    db.refresh(meal_log)
    return meal_log


def get_meal_logs_by_date(db: Session, log_date: date) -> list[MealLog]:
    statement = (
        select(MealLog)
        .where(MealLog.date == log_date)
        .order_by(MealLog.time, MealLog.log_id)
    )
    return list(db.scalars(statement).all())


def update_daily_summary(
    db: Session,
    summary_date: date,
    **summary_data: Any,
) -> DailySummary:
    summary = db.get(DailySummary, summary_date)

    if summary is None:
        summary = DailySummary(date=summary_date, **summary_data)
        db.add(summary)
    else:
        for field, value in summary_data.items():
            if not hasattr(summary, field):
                raise ValueError(f"Unknown DailySummary field: {field}")
            setattr(summary, field, value)

    db.commit()
    db.refresh(summary)
    return summary


def get_daily_summary(db: Session, summary_date: date) -> DailySummary | None:
    return db.get(DailySummary, summary_date)
