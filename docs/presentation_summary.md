# ALDBMS — NIAI NETSOL Presentation Summary

## Problem Statement

Punjab, Pakistan faces accelerating land degradation driven by urban expansion, water stress, and climate variability. Traditional monitoring is slow, expensive, and lacks integrated AI decision support for conservation planners.

## Solution

The **AI-Based Land Degradation & Biodiversity Monitoring System (ALDBMS)** combines satellite-derived NDVI, climate data, and machine learning to classify land health across five Punjab districts and deliver actionable conservation recommendations aligned with **SDG 15: Life on Land**.

## Technology Stack

| Layer | Tools |
|-------|--------|
| Data | Sentinel/Agro API, OpenWeatherMap, Pandas, synthetic Punjab samples |
| ML | scikit-learn (Random Forest, XGBoost, MLPRegressor forecast) |
| API | FastAPI, JWT middleware |
| Dashboard | Streamlit, Folium, Plotly |
| DevOps | Docker, GitHub Actions |

## Key Results

- **500** land monitoring records across Lahore, Faisalabad, Multan, Rawalpindi, Gujranwala
- **60% Healthy / 25% At Risk / 15% Degraded** balanced synthetic distribution
- Classifier targets **≥85% accuracy** on held-out test set
- **6-month NDVI forecast** without TensorFlow (Windows-compatible sklearn pipeline)
- Interactive map, trends, forecast alerts, and SDG-aligned recommendation engine

## SDG 15 Impact

| Target | Contribution |
|--------|----------------|
| 15.1 | Terrestrial ecosystem monitoring via NDVI |
| 15.3 | Early detection of degradation trends |
| 15.5 | Biodiversity protection through preventive recommendations |

## Demo Flow

1. **Home** — KPI cards, Punjab map, live weather
2. **Analysis** — Classify any coordinate; live/synthetic NDVI badge
3. **Trends** — 24-month NDVI patterns by district
4. **Forecast** — 6-month risk projection with alerts
5. **Recommendations** — Priority action plans + CSV export

## Team & Course

**NETSOL NIAI Institute of Artificial Intelligence** — Pilot region: Punjab, Pakistan.
