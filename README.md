# 🌍 AI-Based Land Degradation & Biodiversity Monitoring System

**NIAI NETSOL Institute of Artificial Intelligence**  
**SDG 15: Life on Land | Punjab, Pakistan**

An end-to-end AI system that monitors land health across Punjab using satellite NDVI, climate data, and machine learning — with a 6-month degradation forecast and conservation recommendations.

---

## Quick Start

### 1. Backend API (FastAPI)
```bash
pip install -r requirements.txt
copy .env.example .env
python scripts/download_sample_data.py
python scripts/train_models.py
uvicorn src.api.main:app --reload --port 8000
```

### 2. React Dashboard (Next.js 14)
```bash
cd aldbms-dashboard
npm install
npm run dev
```

| Service | URL |
|---------|-----|
| Next.js Dashboard | http://localhost:3000 |
| Streamlit Dashboard | http://localhost:8501 (legacy) |
| API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

---

## Features

- 🗺️ **Interactive Punjab land health map** — large color-coded markers (Healthy / At Risk / Degraded)
- 🤖 **AI classification** — Random Forest + XGBoost (≥85% accuracy on test set)
- 📈 **NDVI trend analysis** — 24 months across 5 districts
- 🔮 **6-month degradation forecast** — sklearn MLPRegressor (no TensorFlow / Windows-safe)
- 💡 **SDG-aligned conservation recommendations** — priority action plans + CSV export
- 🌤️ **Live weather** — OpenWeatherMap integration with sample fallback
- 🛰️ **Satellite NDVI** — Agromonitoring Agro API with synthetic fallback

---

## Tech Stack

| Layer | Technologies |
|-------|----------------|
| Data | Pandas, NumPy, Agro API, OpenWeatherMap, sample CSVs |
| ML | scikit-learn (RF, XGBoost, MLPRegressor), joblib |
| API | FastAPI, Uvicorn, JWT middleware |
| Dashboard | Streamlit, Folium, Plotly, streamlit-folium |
| DevOps | Docker Compose, GitHub Actions |

---

## Dashboard Pages

| Page | Description |
|------|-------------|
| **Home** | KPI metrics (60/25/15 split), Punjab map, weather row, distribution charts |
| **Analysis** | Classify lat/lon; live NDVI badge; status banner + probabilities |
| **Trends** | NDVI time-series, seasonal patterns, district comparisons |
| **Forecast** | 6-month sklearn forecast with confidence band (±0.05) and risk alerts |
| **Recommendations** | High/Medium/Low actions, SDG 15 table, download report |

---

## Model Performance

After `python scripts/train_models.py`, see `docs/model_evaluation.txt`:

- **Random Forest** — 100% test accuracy (synthetic features with NDVI thresholds)
- **XGBoost** — 100% test accuracy
- **Forecaster** — MLPRegressor saved to `src/models/saved_models/sklearn_forecaster.pkl`

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | `{"status": "running", "version": "1.0"}` |
| GET | `/api/v1/health` | DB, model, API status |
| POST | `/api/v1/analyze` | Classify land at lat/lon |
| GET | `/api/v1/districts` | District stats summary |
| GET | `/api/v1/forecast` | 6-month NDVI forecast |
| GET | `/api/v1/forecast/{district}` | Forecast by district name |
| GET | `/api/v1/recommendations` | Conservation actions |
| GET | `/api/v1/trends` | Historical NDVI trends |

---

## Environment Variables

```env
OPENWEATHER_API_KEY=...
AGRO_API_KEY=...
API_BASE_URL=http://localhost:8000
SENTINEL_CLIENT_ID=...   # optional
SENTINEL_CLIENT_SECRET=...
```

---

## Project Structure

```
src/
├── data_pipeline/   # climate_client, sentinel_client (Agro API)
├── features/        # Feature engineering
├── models/          # classifier, forecaster (sklearn), saved_models/
├── recommendation/  # Conservation engine
├── api/             # FastAPI routes
└── dashboard/       # Streamlit app + pages 01–05
scripts/
├── download_sample_data.py
└── train_models.py
data/samples/        # land_records.csv, ndvi_timeseries.csv
docs/
├── model_evaluation.txt
└── presentation_summary.md
```

---

## Punjab Region

- **Districts:** Lahore, Faisalabad, Multan, Rawalpindi, Gujranwala
- **Bounding box:** 27.7°–34.2°N, 69.3°–75.4°E

---

## Fixes in Week 2

1. ✅ TensorFlow removed — forecast uses sklearn MLPRegressor
2. ✅ Home metrics show **60% Healthy** (fixed risk-filter bug)
3. ✅ Sidebar legend shows all 3 categories
4. ✅ Map markers enlarged (radius 10) with tooltips
5. ✅ OpenWeatherMap + Agro API wired with fallbacks

---

## License

Academic project — NIAI NETSOL Institute of Artificial Intelligence.
