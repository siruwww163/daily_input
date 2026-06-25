"""Browse and add foods."""

import streamlit as st

from frontend.api_client import APIClientError, create_food, list_foods


st.set_page_config(page_title="Food Database | NutriAgent", page_icon="🗃️", layout="wide")
st.title("Food Database")

with st.form("add_food_form", clear_on_submit=True):
    st.subheader("Add Food")
    food_name = st.text_input("Food name")
    brand_name = st.text_input("Brand name (optional)")
    columns = st.columns(3)
    calories = columns[0].number_input("Calories / 100g", min_value=0.0)
    protein = columns[1].number_input("Protein / 100g", min_value=0.0)
    fat = columns[2].number_input("Fat / 100g", min_value=0.0)
    carbs = columns[0].number_input("Carbs / 100g", min_value=0.0)
    sodium = columns[1].number_input("Sodium / 100g (mg)", min_value=0.0)
    fiber = columns[2].number_input("Fiber / 100g", min_value=0.0)
    submitted = st.form_submit_button("Save food", type="primary")

if submitted:
    if not food_name.strip():
        st.error("Food name is required.")
    else:
        payload = {
            "food_name": food_name.strip(),
            "brand_name": brand_name.strip() or None,
            "calories_per_100g": calories,
            "protein_per_100g": protein,
            "fat_per_100g": fat,
            "carbs_per_100g": carbs,
            "sodium_per_100g": sodium,
            "fiber_per_100g": fiber,
            "source": "manual",
        }
        try:
            saved = create_food(payload)
            st.success(f"Saved {saved['food_name']}.")
        except APIClientError as exc:
            st.error(str(exc))

st.divider()
search = st.text_input("Search foods")

try:
    foods = list_foods(search.strip() or None)
    if foods:
        display_fields = [
            "food_id",
            "food_name",
            "brand_name",
            "calories_per_100g",
            "protein_per_100g",
            "fat_per_100g",
            "carbs_per_100g",
            "sodium_per_100g",
            "fiber_per_100g",
            "source",
        ]
        st.dataframe(
            [{field: food.get(field) for field in display_fields} for food in foods],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No foods found.")
except APIClientError as exc:
    st.error(str(exc))
