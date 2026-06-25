"""Nutrition analytics API routes."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.schemas.analytics import DailyStatusResponse
from backend.app.services.nutrition_status_service import get_daily_status


router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/daily-status", response_model=DailyStatusResponse)
def read_daily_status(
    db: Annotated[Session, Depends(get_db)],
    status_date: date | None = None,
) -> DailyStatusResponse:
    return get_daily_status(db, status_date=status_date)
