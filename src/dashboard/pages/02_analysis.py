"""Analysis page: land classification by coordinates."""

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.dashboard.components.sidebar import STATUS_COLORS, render_sidebar
from src.data_pipeline.sentinel_client import SentinelClient
from src.features.feature_pipeline import FeaturePipeline
from src.models.classifier import LandClassifier

st.set_page_config(page_title="Analysis | Punjab Land Monitor", page_icon="🔬", layout="wide")

filters = render_sidebar()

st.title("🔬 Land Classification Analysis")
st.markdown("Enter coordinates within Punjab to classify land health status.")

col1, col2 = st.columns(2)
with col1:
    latitude = st.number_input("Latitude", min_value=27.7, max_value=34.2, value=31.5204, step=0.0001)
with col2:
    longitude = st.number_input("Longitude", min_value=69.3, max_value=75.4, value=74.3587, step=0.0001)

district = st.selectbox(
    "Nearest District",
    ["Lahore", "Faisalabad", "Multan", "Rawalpindi", "Gujranwala"],
    index=0,
)

analyze_btn = st.button("🔍 Analyze Land", type="primary")

if analyze_btn:
    with st.spinner("Running AI classification..."):
        try:
            from src.data_pipeline.sentinel_client import get_latest_ndvi_lahore, get_ndvi_data, create_lahore_polygon

            live_ndvi = None
            ndvi_source = "synthetic"
            try:
                agro = get_ndvi_data(
                    create_lahore_polygon()["geometry"]["coordinates"][0],
                    "2024-01-01",
                    datetime.now().strftime("%Y-%m-%d"),
                )
                live_ndvi = agro.get("ndvi_value")
                ndvi_source = agro.get("source", "synthetic")
            except Exception:
                pass

            sentinel = SentinelClient()
            ndvi = float(live_ndvi) if live_ndvi is not None else sentinel.get_ndvi_for_point(latitude, longitude)

            badge_color = "#2ecc71" if ndvi_source == "agromonitoring" else "#95a5a6"
            st.markdown(
                f'<span style="background:{badge_color};color:white;padding:4px 12px;'
                f'border-radius:12px;font-size:12px;">'
                f'NDVI Source: {"🛰️ Live Agro API" if ndvi_source == "agromonitoring" else "📁 Synthetic Sample"}'
                f'</span>',
                unsafe_allow_html=True,
            )

            pipeline = FeaturePipeline()
            classifier = LandClassifier()
            classifier.load()

            features_df = pipeline.prepare_inference_features(
                ndvi=ndvi,
                temperature=30.0,
                rainfall=45.0,
                humidity=55.0,
            )

            result = classifier.predict(features_df)[0]
            status = result["land_status"]
            color = STATUS_COLORS.get(status, "#95a5a6")

            st.success(f"Analysis complete for ({latitude:.4f}, {longitude:.4f})")

            m1, m2, m3 = st.columns(3)
            m1.metric("NDVI", f"{ndvi:.3f}")
            m2.metric("Land Status", status.replace("_", " ").title())
            m3.metric("Confidence", f"{result['confidence']:.1%}")

            st.markdown(
                f'<motion-div style="background:{color}22;border-left:4px solid {color};'
                f'padding:1rem;border-radius:4px;">'
                f'<h3 style="color:{color};margin:0;">{status.replace("_", " ").title()}</h3>'
                f'<p>Classification confidence: {result["confidence"]:.1%}</p></motion-div>',
                unsafe_allow_html=True,
            )

            st.subheader("Class Probabilities")
            prob_df = pd.DataFrame([
                {"Status": k.replace("_", " ").title(), "Probability": v}
                for k, v in result["probabilities"].items()
            ])
            st.bar_chart(prob_df.set_index("Status"))

        except Exception as exc:
            st.error(f"Analysis failed: {exc}")

st.divider()
st.subheader("Batch Analysis from Sample Data")
samples_path = PROJECT_ROOT / "data" / "samples" / "land_records.csv"
if samples_path.exists():
    sample_df = pd.read_csv(samples_path).head(20)
    if filters["district"]:
        sample_df = sample_df[sample_df["district"] == filters["district"]]
    st.dataframe(
        sample_df[["district", "latitude", "longitude", "ndvi_value", "land_status", "risk_score"]],
        use_container_width=True,
    )
