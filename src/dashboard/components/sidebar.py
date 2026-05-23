"""Shared sidebar filters for Streamlit dashboard."""

import streamlit as st
from datetime import date, timedelta


DISTRICTS = ["All", "Lahore", "Faisalabad", "Multan", "Rawalpindi", "Gujranwala"]

STATUS_COLORS = {
    "healthy": "#2ecc71",
    "at_risk": "#f39c12",
    "degraded": "#e74c3c",
}


def render_legend() -> None:
    """Render all three land-health legend items in the sidebar."""
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Legend")
    st.sidebar.markdown("🟢 **Healthy** — NDVI ≥ 0.55")
    st.sidebar.markdown("🟡 **At Risk** — NDVI 0.35–0.54")
    st.sidebar.markdown("🔴 **Degraded** — NDVI < 0.35")


def render_sidebar() -> dict:
    """
    Render shared sidebar with filters and return selected values.

    Returns:
        dict: Selected filter values (district, date_range, risk_threshold).
    """
    st.sidebar.title("🌍 Punjab Land Monitor")
    st.sidebar.markdown("**SDG 15: Life on Land**")

    render_legend()

    st.sidebar.divider()

    district = st.sidebar.selectbox("District", DISTRICTS, index=0)

    today = date.today()
    date_range = st.sidebar.date_input(
        "Date Range",
        value=(today - timedelta(days=365), today),
        max_value=today,
    )

    risk_threshold = st.sidebar.slider(
        "Risk Threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
        help="Filter map markers above this risk score",
    )

    return {
        "district": district if district != "All" else None,
        "date_range": date_range,
        "risk_threshold": risk_threshold,
    }
