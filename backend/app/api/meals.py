"""Meal logging API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.parsers.text_parser import (
    MealParserConfigurationError,
    MealParserError,
    MealParserServiceError,
)
from backend.app.schemas.meal import (
    MealLoggedResponse,
    NeedsLookupResponse,
    TextMealRequest,
)
from backend.app.services.meal_service import log_text_meal


router = APIRouter(prefix="/meals", tags=["meals"])


@router.post(
    "/text",
    response_model=MealLoggedResponse | NeedsLookupResponse,
)
def create_text_meal(
    request: TextMealRequest,
    db: Annotated[Session, Depends(get_db)],
) -> MealLoggedResponse | NeedsLookupResponse:
    try:
        return log_text_meal(db, request.text)
    except MealParserConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except MealParserServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except MealParserError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
