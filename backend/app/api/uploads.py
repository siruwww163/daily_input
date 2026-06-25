"""Image upload API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.parsers.nutrition_label_parser import (
    NutritionLabelConfigurationError,
    NutritionLabelParserError,
    NutritionLabelServiceError,
)
from backend.app.schemas.upload import NutritionLabelUploadResponse
from backend.app.services.nutrition_label_service import process_nutrition_label


router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post(
    "/nutrition-label",
    response_model=NutritionLabelUploadResponse,
)
async def upload_nutrition_label(
    image: Annotated[UploadFile, File()],
    food_name: Annotated[str, Form(min_length=1)],
    db: Annotated[Session, Depends(get_db)],
    brand_name: Annotated[str | None, Form()] = None,
    serving_size: Annotated[str | None, Form()] = None,
) -> NutritionLabelUploadResponse:
    image_bytes = await image.read()
    try:
        return process_nutrition_label(
            db,
            image_bytes=image_bytes,
            media_type=image.content_type,
            original_filename=image.filename or "nutrition-label",
            food_name=food_name,
            brand_name=brand_name,
            serving_size=serving_size,
        )
    except NutritionLabelConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except NutritionLabelServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except NutritionLabelParserError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
