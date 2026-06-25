"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from backend.app.api.analytics import router as analytics_router
from backend.app.api.foods import router as foods_router
from backend.app.api.meals import router as meals_router
from backend.app.api.uploads import router as uploads_router
from backend.app.database.connection import init_db


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="NutriAgent API",
    description="MVP backend for nutrition tracking and analytics.",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(meals_router)
app.include_router(foods_router)
app.include_router(uploads_router)
app.include_router(analytics_router)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
