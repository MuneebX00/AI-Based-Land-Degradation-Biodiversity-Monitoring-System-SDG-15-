"""Trends page: historical NDVI time-series charts."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.dashboard.components.chart_components import ndvi_trend_chart
from src.dashboard.components.sidebar import render_sidebar
from src.features.ndvi_features import compute_ndvi_trend, compute_seasonal_variation, compute_volatility_index

st.set_page_config(page_title="Trends | Punjab Land Monitor", page_icon="📈", layout="wide")

filters = render_sidebar()

st.title("📈 NDVI Trends")
st.markdown("Historical vegetation index trends across Punjab districts.")

ndvi_path = PROJECT_ROOT / "data" / "samples" / "ndvi_timeseries.csv"
if not ndvi_path.exists():
    st.warning("Run `python scripts/download_sample_data.py` to generate sample data.")
    st.stop()

ndvi_df = pd.read_csv(ndvi_path)
ndvi_df["date"] = pd.to_datetime(ndvi_df["date"])

if filters["district"]:
    ndvi_df = ndvi_df[ndvi_df["district"] == filters["district"]]

st.plotly_chart(
    ndvi_trend_chart(ndvi_df, title="NDVI Time Series — Punjab Districts"),
    use_container_width=True,
)

st.subheader("District Statistics")
stats_rows = []
for district, group in ndvi_df.groupby("district"):
    series = group["ndvi"]
    stats_rows.append({
        "District": district,
        "Mean NDVI": round(series.mean(), 4),
        "Trend": round(compute_ndvi_trend(series), 6),
        "Seasonal Variation": round(compute_seasonal_variation(series, group["date"]), 4),
        "Volatility": round(compute_volatility_index(series), 4),
        "Latest NDVI": round(series.iloc[-1], 4),
    })

stats_df = pd.DataFrame(stats_rows)
st.dataframe(stats_df, use_container_width=True)

trend_icon = lambda t: "📈" if t > 0.005 else "📉" if t < -0.005 else "➡️"
for _, row in stats_df.iterrows():
    st.markdown(f"{trend_icon(row['Trend'])} **{row['District']}**: trend={row['Trend']:.4f}, latest NDVI={row['Latest NDVI']}")
