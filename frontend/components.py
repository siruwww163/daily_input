"""Reusable Streamlit display helpers."""

from typing import Any

import streamlit as st


NUTRIENTS = (
    ("calories", "Calories", "kcal"),
    ("protein", "Protein", "g"),
    ("fat", "Fat", "g"),
    ("carbs", "Carbs", "g"),
    ("sodium", "Sodium", "mg"),
    ("fiber", "Fiber", "g"),
)


def show_nutrition_totals(title: str, totals: dict[str, Any]) -> None:
    st.subheader(title)
    columns = st.columns(3)
    for index, (key, label, unit) in enumerate(NUTRIENTS):
        value = float(totals.get(key, 0))
        columns[index % 3].metric(label, f"{value:.2f} {unit}")


def show_label_values(label: dict[str, Any]) -> None:
    st.subheader("Claude OCR Result")
    st.write(
        {
            "food_name": label.get("food_name"),
            "brand_name": label.get("brand_name"),
            "serving_size": label.get("serving_size"),
            "servings_per_container": label.get("servings_per_container"),
            "basis": label.get("basis"),
            "confidence": label.get("confidence"),
        }
    )
    rows = [
        {"Nutrient": "Calories", "Per serving": label.get("calories", 0), "Unit": "kcal"},
        {"Nutrient": "Protein", "Per serving": label.get("protein_g", 0), "Unit": "g"},
        {"Nutrient": "Fat", "Per serving": label.get("fat_g", 0), "Unit": "g"},
        {"Nutrient": "Carbs", "Per serving": label.get("carbs_g", 0), "Unit": "g"},
        {"Nutrient": "Sodium", "Per serving": label.get("sodium_mg", 0), "Unit": "mg"},
        {"Nutrient": "Fiber", "Per serving": label.get("fiber_g", 0), "Unit": "g"},
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)
