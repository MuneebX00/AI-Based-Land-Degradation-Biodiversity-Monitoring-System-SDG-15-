"""Forecast page: 6-month land degradation risk predictions (sklearn, no TensorFlow)."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.dashboard.components.chart_components import forecast_chart, monthly_forecast_bar_chart
from src.dashboard.components.sidebar import render_sidebar
from src.models.forecaster import LSTMForecaster

st.set_page_config(page_title="Forecast | Punjab Land Monitor", page_icon="🔮", layout="wide")

filters = render_sidebar()

st.title("🔮 6-Month Degradation Forecast")
st.markdown(
    "MLP-based NDVI forecasting (scikit-learn) — no TensorFlow required. "
    "Confidence band: ±0.05 NDVI."
)

district = st.selectbox(
    "Select District for Forecast",
    ["Lahore", "Faisalabad", "Multan", "Rawalpindi", "Gujranwala"],
    index=0,
)

forecast_btn = st.button("Generate Forecast", type="primary")

if forecast_btn:
    with st.spinner("Running sklearn forecast model..."):
        try:
            ndvi_path = PROJECT_ROOT / "data" / "samples" / "ndvi_timeseries.csv"
            ndvi_df = pd.read_csv(ndvi_path)
            ndvi_df = ndvi_df[ndvi_df["district"] == district]
            ndvi_series = ndvi_df.groupby("date")["ndvi"].mean().sort_index()

            hist_df = (
                ndvi_df.sort_values("date")
                .groupby("date", as_index=False)["ndvi"]
                .mean()
                .tail(12)
            )

            forecaster = LSTMForecaster()
            forecaster.load()
            result = forecaster.forecast(ndvi_series)

            degradation_risk = result["degradation_risk"]
            model_type = result.get("model_type", "MLPRegressor")

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Forecast Horizon", f"{result['forecast_months']} months")
            col2.metric("Trend", result["trend"].title())
            col3.metric("Degradation Risk", f"{degradation_risk:.1%}")
            col4.metric("Model", model_type)

            fig = forecast_chart(
                result["predictions"],
                historical=hist_df,
                title=f"NDVI Forecast — {district}",
            )
            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                xaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
            )
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Monthly Predictions")
            forecast_df = pd.DataFrame(result["predictions"])
            label_col = "label" if "label" in forecast_df.columns else None

            bar_fig = monthly_forecast_bar_chart(
                result["predictions"],
                title=f"Monthly Predicted NDVI — {district}",
            )
            st.plotly_chart(bar_fig, use_container_width=True)

            def _row_style(row):
                lbl = row.get("label", "")
                # Dark-theme friendly: tinted background + light text
                colors = {
                    "Healthy": "background-color: rgba(46, 204, 113, 0.22); color: #FFFFFF",
                    "At Risk": "background-color: rgba(243, 156, 18, 0.22); color: #FFFFFF",
                    "Degraded": "background-color: rgba(231, 76, 60, 0.22); color: #FFFFFF",
                }
                return [colors.get(lbl, "color: #FFFFFF")] * len(row)

            display_cols = [
                c for c in ["date", "ndvi", "label", "lower_bound", "upper_bound", "risk_level"]
                if c in forecast_df.columns
            ]
            if label_col:
                st.dataframe(
                    forecast_df[display_cols].style.apply(_row_style, axis=1),
                    use_container_width=True,
                )
            else:
                st.dataframe(forecast_df[display_cols], use_container_width=True)

            degraded_months = sum(
                1 for p in result["predictions"]
                if p.get("label") == "Degraded" or p.get("risk_level") == "high"
            )
            if degraded_months > 0:
                st.error(
                    f"⚠️ **Risk Alert:** {degraded_months} month(s) predicted as **Degraded**. "
                    "Immediate conservation action recommended."
                )
            elif any(p.get("risk_level") == "medium" for p in result["predictions"]):
                st.warning("⚠️ Some months predicted at **At Risk** — monitor closely.")
            else:
                st.success("✅ No degraded months predicted in the next 6 months.")

        except Exception as exc:
            st.error(f"Forecast failed: {exc}")
            st.info("Ensure `data/samples/ndvi_timeseries.csv` exists. Run `python scripts/download_sample_data.py`.")

else:
    st.info("Click **Generate Forecast** to run the 6-month NDVI prediction model.")
