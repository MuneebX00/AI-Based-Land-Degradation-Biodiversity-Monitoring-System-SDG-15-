# Project Charter

## Project Title
AI-Based Land Degradation & Biodiversity Monitoring System

## Institution
NIAI NETSOL Institute of Artificial Intelligence

## SDG Alignment
**SDG 15: Life on Land** — Protect, restore and promote sustainable use of terrestrial ecosystems.

## Region
Punjab, Pakistan (27.7°–34.2°N, 69.3°–75.4°E)

## Timeline
2 weeks

## Objectives
1. Collect satellite (Sentinel-2 NDVI) and climate data for Punjab
2. Classify land health: Healthy | At Risk | Degraded
3. Forecast degradation risk 6 months ahead using LSTM
4. Recommend conservation actions via rule-based engine
5. Display results on interactive Streamlit dashboard

## Stakeholders
- Course instructors (NIAI NETSOL)
- Punjab Forest Department (conceptual)
- Local farming communities

## Success Criteria
- End-to-end demo with sample data (no API keys required)
- Classification accuracy > 70% on test set
- Dashboard with map, trends, forecast, and recommendations
- Docker deployment ready
- API documentation at `/docs`

## Risks & Mitigations
| Risk | Mitigation |
|------|------------|
| API key delays | Synthetic sample data in `data/samples/` |
| TensorFlow install issues | Fallback linear forecast in forecaster |
| PostgreSQL unavailable | SQLite fallback in `setup_db.py` |
