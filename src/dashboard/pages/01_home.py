"""Home page: Punjab map with land health markers and live weather."""

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.dashboard.components.chart_components import risk_by_district_chart, status_distribution_chart
from src.dashboard.components.map_component import render_punjab_map
from src.dashboard.components.sidebar import render_sidebar

st.set_page_config(page_title="Home | Punjab Land Monitor", page_icon="🌍", layout="wide")

filters = render_sidebar()

st.markdown(
    """
    <div style="background: linear-gradient(90deg, #1e5631, #27ae60);
                padding: 20px 24px; border-radius: 10px; color: white; margin-bottom: 16px;">
        <h2 style="margin:0;color:white;">🌍 Punjab Land Health Monitor</h2>
        <p style="margin:8px 0 0 0;opacity:0.9;">
            AI-Based Land Degradation &amp; Biodiversity Monitoring | SDG 15: Life on Land
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

samples_path = PROJECT_ROOT / "data" / "samples" / "land_records.csv"
if samples_path.exists():
    full_df = pd.read_csv(samples_path)
else:
    st.warning("Sample data not found. Run: `python scripts/download_sample_data.py`")
    full_df = pd.DataFrame()

# Metrics use full dataset (district filter only — NOT risk filter)
metrics_df = full_df.copy()
if not metrics_df.empty and filters["district"]:
    metrics_df = metrics_df[metrics_df["district"] == filters["district"]]

# Map can highlight high-risk zones
map_df = metrics_df.copy()
if not map_df.empty:
    map_df = map_df[map_df["risk_score"] >= filters["risk_threshold"]]

# --- Live Weather row ---
st.subheader("🌤️ Live Weather — Punjab Districts")
try:
    from src.data_pipeline.climate_client import get_all_districts_weather

    weather_rows = get_all_districts_weather()
    live_count = sum(1 for w in weather_rows if w.get("source") == "openweathermap")

    if weather_rows and len(weather_rows) > 0:
        wcols = st.columns(len(weather_rows))
        for col, w in zip(wcols, weather_rows):
            with col:
                st.metric(
                    label=f"{w.get('emoji', '🌡️')} {w['district']}",
                    value=f"{w.get('temperature_c', '—')}°C",
                    delta=w.get("description", ""),
                )
                st.caption(f"Humidity: {w.get('humidity_pct', '—')}%")

        if live_count >= 1:
            st.success(f"🟢 OpenWeatherMap live — {live_count}/5 districts updated")
        else:
            st.caption("📦 Data source: Local sample climate data")
    else:
        st.caption("📦 Data source: Local sample climate data")
except Exception as exc:
    st.caption(f"📦 Data source: Local sample climate data ({exc})")

if not metrics_df.empty:
    total = len(metrics_df)
    healthy_pct = (metrics_df["land_status"] == "healthy").mean() * 100
    at_risk_pct = (metrics_df["land_status"] == "at_risk").mean() * 100
    degraded_pct = (metrics_df["land_status"] == "degraded").mean() * 100
    at_risk_districts = metrics_df.groupby("district")["land_status"].apply(
        lambda s: (s == "at_risk").mean()
    )
    worst_district = at_risk_districts.idxmax() if len(at_risk_districts) else "N/A"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Records", total)
    c2.metric("Healthy", f"{healthy_pct:.1f}%", delta="NDVI ≥ 0.55")
    c3.metric("At Risk", f"{at_risk_pct:.1f}%", delta="NDVI 0.35–0.54", delta_color="off")
    c4.metric("Degraded", f"{degraded_pct:.1f}%", delta="NDVI < 0.35", delta_color="inverse")

    st.caption(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Data: Synthetic + API")

    if degraded_pct > 10:
        st.error(
            f"⚠️ **{degraded_pct:.0f}%** of monitored areas are **Degraded**. "
            f"Highest concern district: **{worst_district}**. Immediate action recommended."
        )
    elif at_risk_pct > 20:
        st.warning(
            f"⚠️ **{at_risk_pct:.0f}%** of areas are **At Risk** in **{worst_district}** and other districts. "
            "Preventive monitoring recommended."
        )
    else:
        st.success("✅ Land health is predominantly stable across the monitored Punjab districts.")

st.subheader("Punjab Land Health Map")
st.caption("Click any point for land status details. Marker size reflects monitoring priority.")

if not map_df.empty:
    render_punjab_map(map_df)
elif not metrics_df.empty:
    st.info("No records above the current risk threshold — showing all districts on map.")
    render_punjab_map(metrics_df)
else:
    st.info("No land records to display. Generate sample data first.")

if not metrics_df.empty:
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.plotly_chart(status_distribution_chart(metrics_df), use_container_width=True)
    with chart_col2:
        st.plotly_chart(risk_by_district_chart(metrics_df), use_container_width=True)
