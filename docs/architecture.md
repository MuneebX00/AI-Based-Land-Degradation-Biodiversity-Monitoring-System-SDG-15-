# System Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     Streamlit Dashboard                          │
│  Home | Analysis | Trends | Forecast | Recommendations           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                      FastAPI Backend                               │
│  /analyze  /forecast  /recommendations  /trends                  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────────┐
│ Data Pipeline│  │  ML Models   │  │ Recommendation   │
│ Sentinel     │  │ RF / XGBoost │  │ Rule Engine      │
│ Climate      │  │ LSTM         │  │                  │
│ GFW          │  │ Ensemble     │  │                  │
└──────┬───────┘  └──────────────┘  └──────────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│  PostgreSQL + PostGIS  (SQLite fallback) │
│  Redis (Celery task queue)               │
└──────────────────────────────────────┘
```

## Data Flow

1. **Ingestion** — Sentinel Hub (NDVI), OpenWeatherMap (climate), GFW (deforestation)
2. **Cleaning** — Missing values, IQR outliers, MinMax scaling
3. **Features** — NDVI trends, drought index, soil moisture index
4. **Classification** — Random Forest / XGBoost → Healthy / At Risk / Degraded
5. **Forecasting** — LSTM on 24-month NDVI → 6-month ahead prediction
6. **Recommendations** — Rule engine maps status → conservation actions
7. **Presentation** — Streamlit dashboard + REST API

## Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.9+ |
| ML | scikit-learn, XGBoost, TensorFlow/Keras |
| Geospatial | GeoPandas, Rasterio |
| API | FastAPI, Pydantic, JWT |
| Dashboard | Streamlit, Plotly, Folium |
| Database | PostgreSQL + PostGIS, SQLite fallback |
| Queue | Celery + Redis |
| DevOps | Docker Compose, GitHub Actions |

## Model Details

### Classifier
- **Input:** NDVI, climate features, drought index (11+ features)
- **Output:** land_status + confidence + probabilities
- **Tuning:** GridSearchCV on Random Forest

### Forecaster
- **Input:** 24 months NDVI sequence
- **Output:** 6 months NDVI + confidence bands
- **Architecture:** 2-layer LSTM (64→32 units)

### Recommendation Engine
- Rule-based mapping: status → prioritized actions
- Score adjustment: risk_score, drought_index, NDVI trend

## Deployment

```bash
docker-compose up --build
```

Services: `api`, `dashboard`, `postgres`, `redis`, `pipeline`
