"""Display today's nutrition status."""

from datetime import date

import streamlit as st

from frontend.api_client import APIClientError, get_daily_status
from frontend.components import NUTRIENTS


st.set_page_config(page_title="Daily Status | NutriAgent", page_icon="📊", layout="wide")
st.title("Daily Status")

selected_date = st.date_input("Date", value=date.today())

try:
    status = get_daily_status(selected_date.isoformat())
    st.caption(f"Nutrition status for {status['date']}")

    for key, label, unit in NUTRIENTS:
        metric = status[key]
        consumed = float(metric["consumed"])
        goal = float(metric["goal"])
        completion = float(metric["completion_rate"])
        remaining = float(metric["remaining"])
        exceeded = float(metric["exceeded"])

        left, right = st.columns([2, 1])
        left.write(f"**{label}: {consumed:.2f} / {goal:.2f} {unit}**")
        left.progress(min(max(completion / 100, 0), 1))
        if exceeded > 0:
            right.metric("Exceeded", f"{exceeded:.2f} {unit}")
        else:
            right.metric("Remaining", f"{remaining:.2f} {unit}")
except APIClientError as exc:
    st.error(str(exc))
