"""Recommendations page: conservation action cards."""

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.dashboard.components.sidebar import render_sidebar
from src.recommendation.engine import RecommendationEngine

st.set_page_config(page_title="Recommendations | Punjab Land Monitor", page_icon="🌱", layout="wide")

filters = render_sidebar()

st.title("🌱 Conservation Recommendations")
st.markdown("AI-powered conservation actions based on land health status.")

col1, col2 = st.columns(2)
with col1:
    land_status = st.selectbox(
        "Land Status",
        ["healthy", "at_risk", "degraded"],
        format_func=lambda x: x.replace("_", " ").title(),
        index=1,
    )
with col2:
    district = st.selectbox(
        "District",
        ["Lahore", "Faisalabad", "Multan", "Rawalpindi", "Gujranwala"],
    )

risk_score = st.slider("Risk Score", 0.0, 1.0, 0.55, 0.05)
drought_index = st.slider("Drought Index", 0.0, 1.0, 0.3, 0.05)

engine = RecommendationEngine()
summary = engine.get_summary(land_status, risk_score)
recommendations = engine.get_recommendations(
    land_status=land_status,
    risk_score=risk_score,
    drought_index=drought_index,
    district=district,
)

urgency_colors = {"low": "#2ecc71", "medium": "#f39c12", "high": "#e74c3c"}
urgency = summary["urgency"]
st.markdown(
    f'<motion-div style="background:{urgency_colors[urgency]}22;border-left:4px solid {urgency_colors[urgency]};'
    f'padding:1rem;border-radius:4px;margin-bottom:1rem;">'
    f'<h3 style="margin:0;">Urgency: {urgency.upper()}</h3>'
    f'<p><b>Primary Action:</b> {summary["primary_action"].replace("_", " ").title()}</p>'
    f'<p>{summary["primary_description"]}</p></motion-div>',
    unsafe_allow_html=True,
)

priority_colors = {"high": "🔴", "medium": "🟡", "low": "🟢"}

st.subheader(f"Recommended Actions ({len(recommendations)})")
for i, rec in enumerate(recommendations, 1):
    icon = priority_colors.get(rec["priority"], "⚪")
    with st.expander(f"{icon} {i}. {rec['action_type'].replace('_', ' ').title()} — Score: {rec['priority_score']}"):
        st.markdown(f"**Priority:** {rec['priority'].upper()}")
        st.markdown(f"**Description:** {rec['description']}")
        st.progress(rec["priority_score"] / 100)

st.divider()
st.subheader("SDG 15 Alignment")
st.markdown("""
| Action | SDG 15 Target |
|--------|---------------|
| Tree Plantation | 15.2 — Restore degraded ecosystems |
| Soil Restoration | 15.3 — Combat desertification |
| Water Harvesting | 15.1 — Conserve terrestrial ecosystems |
| Biodiversity Survey | 15.5 — Reduce biodiversity loss |
| Grazing Control | 15.4 — Conserve mountain ecosystems |
""")
