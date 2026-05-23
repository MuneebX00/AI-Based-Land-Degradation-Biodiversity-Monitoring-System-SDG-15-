"""Streamlit main entry point — Home page with Punjab land health map."""

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.dashboard.components.chart_components import risk_by_district_chart, status_distribution_chart
from src.dashboard.components.map_component import render_punjab_map
from src.dashboard.components.sidebar import render_sidebar

st.set_page_config(
    page_title="Punjab Land Monitor | SDG 15",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Status toasts on first load (FastAPI backend vs OpenWeather are separate)
if "boot_toast" not in st.session_state:
    try:
        import httpx
        from src.data_pipeline.climate_client import is_openweather_live

        r = httpx.get("http://localhost:8000/health", timeout=2)
        if r.status_code == 200:
            st.toast("ALDBMS backend connected (port 8000)", icon="🟢")
        else:
            st.toast("ALDBMS backend offline — dashboard uses local data", icon="🔴")

        if is_openweather_live():
            st.toast("OpenWeatherMap live weather connected", icon="🌤️")
        else:
            st.toast("Weather: using sample data (check OPENWEATHER_API_KEY)", icon="🌤️")
    except Exception:
        st.toast("ALDBMS backend offline — dashboard uses local data", icon="🔴")
    st.session_state["boot_toast"] = True

filters = render_sidebar()

st.markdown(
    """
    <div style="background: linear-gradient(90deg, #1e5631, #27ae60);
                padding: 20px 24px; border-radius: 10px; color: white; margin-bottom: 16px;">
        <h2 style="margin:0;color:white;">🌍 AI-Based Land Degradation &amp; Biodiversity Monitoring</h2>
        <p style="margin:8px 0 0 0;opacity:0.9;">
            NETSOL NIAI Course Project | SDG 15: Life on Land | Punjab, Pakistan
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

metrics_df = full_df.copy()
if not metrics_df.empty and filters["district"]:
    metrics_df = metrics_df[metrics_df["district"] == filters["district"]]

map_df = metrics_df[metrics_df["risk_score"] >= filters["risk_threshold"]] if not metrics_df.empty else metrics_df

if not metrics_df.empty:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Records", len(metrics_df))
    c2.metric("Healthy", f"{(metrics_df['land_status'] == 'healthy').mean() * 100:.1f}%")
    c3.metric("At Risk", f"{(metrics_df['land_status'] == 'at_risk').mean() * 100:.1f}%")
    c4.metric("Degraded", f"{(metrics_df['land_status'] == 'degraded').mean() * 100:.1f}%")
    st.caption(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

st.subheader("Punjab Land Health Map")
display_df = map_df if not map_df.empty else metrics_df
if not display_df.empty:
    render_punjab_map(display_df)
else:
    st.info("No land records to display.")

if not metrics_df.empty:
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.plotly_chart(status_distribution_chart(metrics_df), use_container_width=True)
    with chart_col2:
        st.plotly_chart(risk_by_district_chart(metrics_df), use_container_width=True)
