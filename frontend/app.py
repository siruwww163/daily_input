"""NutriAgent Streamlit application home page."""

import streamlit as st

from frontend.api_client import APIClientError, health_check
from frontend.config import API_BASE_URL


st.set_page_config(page_title="NutriAgent", page_icon="🥗", layout="wide")

st.title("NutriAgent")
st.write(
    "AI-assisted meal logging, local food knowledge, Nutrition Facts OCR, "
    "and objective daily nutrition tracking."
)

st.subheader("Backend")
st.code(API_BASE_URL)

try:
    health_check()
    st.success("FastAPI backend is connected.")
except APIClientError as exc:
    st.error(str(exc))

st.info("Use the pages in the sidebar to log meals, manage foods, upload a label, or view today's status.")
