"""HTTP client for the NutriAgent FastAPI backend."""

from typing import Any

import requests

from frontend.config import API_BASE_URL


DEFAULT_TIMEOUT = 30
VISION_TIMEOUT = 90


class APIClientError(RuntimeError):
    """A backend request failed."""


def log_text_meal(text: str) -> dict[str, Any]:
    return _request("POST", "/meals/text", json={"text": text})


def list_foods(query: str | None = None) -> list[dict[str, Any]]:
    params = {"query": query} if query else None
    return _request("GET", "/foods", params=params)


def create_food(food: dict[str, Any]) -> dict[str, Any]:
    return _request("POST", "/foods", json=food)


def upload_nutrition_label(
    *,
    filename: str,
    content: bytes,
    media_type: str,
    food_name: str,
    brand_name: str | None = None,
    serving_size: str | None = None,
) -> dict[str, Any]:
    data = {"food_name": food_name}
    if brand_name:
        data["brand_name"] = brand_name
    if serving_size:
        data["serving_size"] = serving_size
    return _request(
        "POST",
        "/uploads/nutrition-label",
        data=data,
        files={"image": (filename, content, media_type)},
        timeout=VISION_TIMEOUT,
    )


def get_daily_status(status_date: str | None = None) -> dict[str, Any]:
    params = {"status_date": status_date} if status_date else None
    return _request("GET", "/analytics/daily-status", params=params)


def health_check() -> dict[str, Any]:
    return _request("GET", "/health")


def _request(
    method: str,
    path: str,
    *,
    timeout: int = DEFAULT_TIMEOUT,
    **kwargs: Any,
) -> Any:
    try:
        response = requests.request(
            method,
            f"{API_BASE_URL}{path}",
            timeout=timeout,
            **kwargs,
        )
    except requests.RequestException as exc:
        raise APIClientError(
            f"Cannot reach the backend at {API_BASE_URL}. "
            "Make sure FastAPI is running."
        ) from exc

    if response.ok:
        return response.json()

    try:
        payload = response.json()
        detail = payload.get("detail", payload)
    except ValueError:
        detail = response.text or response.reason
    raise APIClientError(f"Backend error {response.status_code}: {detail}")
