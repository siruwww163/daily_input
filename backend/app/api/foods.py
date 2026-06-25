"""Food knowledge-base management routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.database.repository import (
    add_food,
    get_food_by_id,
    get_food_by_name,
    list_foods,
    update_food,
)
from backend.app.schemas.food import FoodCreate, FoodResponse, FoodUpdate


router = APIRouter(prefix="/foods", tags=["foods"])


@router.post("", response_model=FoodResponse, status_code=status.HTTP_201_CREATED)
def create_food(
    request: FoodCreate,
    db: Annotated[Session, Depends(get_db)],
) -> FoodResponse:
    existing = get_food_by_name(db, request.food_name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Food already exists: {request.food_name}",
        )
    return add_food(db, **_model_dump(request))


@router.get("", response_model=list[FoodResponse])
def read_foods(
    db: Annotated[Session, Depends(get_db)],
    query: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[FoodResponse]:
    return list_foods(db, query=query, limit=limit, offset=offset)


@router.get("/{food_id}", response_model=FoodResponse)
def read_food(
    food_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> FoodResponse:
    food = get_food_by_id(db, food_id)
    if food is None:
        raise HTTPException(status_code=404, detail="Food not found.")
    return food


@router.patch("/{food_id}", response_model=FoodResponse)
def patch_food(
    food_id: int,
    request: FoodUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> FoodResponse:
    food = get_food_by_id(db, food_id)
    if food is None:
        raise HTTPException(status_code=404, detail="Food not found.")

    updates = _model_dump(request, exclude_unset=True)
    new_name = updates.get("food_name")
    if new_name:
        existing = get_food_by_name(db, new_name)
        if existing and existing.food_id != food_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Food already exists: {new_name}",
            )
    return update_food(db, food, **updates)


def _model_dump(model: object, **kwargs: object) -> dict[str, object]:
    if hasattr(model, "model_dump"):
        return model.model_dump(**kwargs)
    return model.dict(**kwargs)
