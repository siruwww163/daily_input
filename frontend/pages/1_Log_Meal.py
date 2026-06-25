"""Log a natural-language meal."""

import streamlit as st

from frontend.api_client import APIClientError, log_text_meal
from frontend.components import show_nutrition_totals


st.set_page_config(page_title="Log Meal | NutriAgent", page_icon="🍽️")
st.title("Log Meal")
st.caption("Claude extracts the meal structure. Nutrition comes from the local food database.")

meal_text = st.text_area(
    "Meal description",
    placeholder="今天午饭吃了番茄炒蛋250g，米饭150g，炒青菜200g",
    height=140,
)

if st.button("Parse and log meal", type="primary", disabled=not meal_text.strip()):
    try:
        with st.spinner("Parsing and calculating nutrition..."):
            result = log_text_meal(meal_text)
        st.session_state["last_meal_result"] = result
    except APIClientError as exc:
        st.error(str(exc))

result = st.session_state.get("last_meal_result")
if result:
    if result.get("status") == "logged":
        st.success("Meal logged successfully.")
        parsed = result.get("parsed", {})
        st.write(
            f"{parsed.get('date')} · {parsed.get('time')} · "
            f"{parsed.get('meal_type')}"
        )
        show_nutrition_totals("This Meal", result.get("meal_totals", {}))
        show_nutrition_totals("Today's Total", result.get("daily_totals", {}))
    elif result.get("status") == "needs_lookup":
        st.warning("Some foods are missing from the local database.")
        for food_name in result.get("missing_foods", []):
            st.write(f"- {food_name}")
        st.caption("Add these foods on the Food Database page, then submit the meal again.")
