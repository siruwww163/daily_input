"""Upload and review a Nutrition Facts label."""

import streamlit as st

from frontend.api_client import (
    APIClientError,
    create_food,
    upload_nutrition_label,
)
from frontend.components import show_label_values


st.set_page_config(page_title="Nutrition Label | NutriAgent", page_icon="🏷️", layout="wide")
st.title("Nutrition Facts Label")
st.caption("Claude Vision performs OCR only. Review the values before saving.")

with st.form("nutrition_label_form"):
    image = st.file_uploader(
        "Nutrition Facts image",
        type=["jpg", "jpeg", "png", "gif", "webp"],
    )
    food_name = st.text_input("Food name")
    brand_name = st.text_input("Brand name (optional)")
    serving_size = st.text_input(
        "Serving size override (optional)",
        placeholder="40g",
    )
    submitted = st.form_submit_button("Read label", type="primary")

if submitted:
    if image is None or not food_name.strip():
        st.error("An image and food name are required.")
    else:
        try:
            with st.spinner("Reading Nutrition Facts label..."):
                result = upload_nutrition_label(
                    filename=image.name,
                    content=image.getvalue(),
                    media_type=image.type,
                    food_name=food_name.strip(),
                    brand_name=brand_name.strip() or None,
                    serving_size=serving_size.strip() or None,
                )
            st.session_state["nutrition_label_result"] = result
        except APIClientError as exc:
            st.error(str(exc))

result = st.session_state.get("nutrition_label_result")
if result:
    show_label_values(result.get("label", {}))

    if result.get("status") == "needs_serving_grams":
        st.warning(
            "Serving grams could not be determined. Enter a gram-based serving "
            "size above, such as 40g, and process the image again."
        )
    else:
        candidate = result.get("food_candidate")
        if candidate:
            st.subheader("Per 100g Conversion")
            st.dataframe(
                [
                    {"Nutrient": "Calories", "Per 100g": candidate.get("calories_per_100g"), "Unit": "kcal"},
                    {"Nutrient": "Protein", "Per 100g": candidate.get("protein_per_100g"), "Unit": "g"},
                    {"Nutrient": "Fat", "Per 100g": candidate.get("fat_per_100g"), "Unit": "g"},
                    {"Nutrient": "Carbs", "Per 100g": candidate.get("carbs_per_100g"), "Unit": "g"},
                    {"Nutrient": "Sodium", "Per 100g": candidate.get("sodium_per_100g"), "Unit": "mg"},
                    {"Nutrient": "Fiber", "Per 100g": candidate.get("fiber_per_100g"), "Unit": "g"},
                ],
                use_container_width=True,
                hide_index=True,
            )
            if st.button("Save confirmed food", type="primary"):
                try:
                    saved = create_food(candidate)
                    st.success(f"Saved {saved['food_name']} to the food database.")
                    st.session_state.pop("nutrition_label_result", None)
                except APIClientError as exc:
                    st.error(str(exc))
