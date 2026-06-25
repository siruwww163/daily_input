"""Read-only daily nutrition status calculations."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database.models import MealLog, Profile
from backend.app.schemas.analytics import DailyStatusResponse, NutritionMetricStatus


def get_daily_status(
    db: Session,
    *,
    status_date: date | None = None,
) -> DailyStatusResponse:
    profile = db.get(Profile, 1) or Profile(profile_id=1)
    selected_date = status_date or datetime.now(
        ZoneInfo(profile.timezone)
    ).date()
    totals = db.execute(
        select(
            func.coalesce(func.sum(MealLog.calories), 0),
            func.coalesce(func.sum(MealLog.protein), 0),
            func.coalesce(func.sum(MealLog.fat), 0),
            func.coalesce(func.sum(MealLog.carbs), 0),
            func.coalesce(func.sum(MealLog.sodium), 0),
            func.coalesce(func.sum(MealLog.fiber), 0),
        ).where(MealLog.date == selected_date)
    ).one()

    return DailyStatusResponse(
        date=selected_date,
        calories=_metric(totals[0], profile.daily_calorie_goal),
        protein=_metric(totals[1], profile.daily_protein_goal),
        fat=_metric(totals[2], profile.daily_fat_goal),
        carbs=_metric(totals[3], profile.daily_carbs_goal),
        sodium=_metric(totals[4], profile.daily_sodium_goal),
        fiber=_metric(totals[5], profile.daily_fiber_goal),
    )


def _metric(consumed: float, goal: float) -> NutritionMetricStatus:
    consumed = round(float(consumed), 2)
    goal = round(float(goal), 2)
    difference = round(goal - consumed, 2)
    return NutritionMetricStatus(
        consumed=consumed,
        goal=goal,
        remaining=max(difference, 0),
        exceeded=max(-difference, 0),
        completion_rate=round(consumed / goal * 100, 2) if goal > 0 else 0,
    )
