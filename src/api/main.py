"""FastAPI application entry point for land monitoring system."""

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

from src.api.routes import analyze, forecast, recommendations, trends

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler for startup/shutdown.

    Pre-loads ML models on startup for faster first requests.
    """
    logger.info("Starting Land Monitoring API...")
    try:
        from src.models.classifier import LandClassifier
        from src.models.forecaster import LSTMForecaster

        classifier = LandClassifier()
        classifier.load()
        logger.info("Classifier loaded")

        forecaster = LSTMForecaster()
        forecaster.load()
        logger.info("Forecaster loaded")
    except Exception as exc:
        logger.warning("Model pre-loading failed (will lazy-load): %s", exc)

    yield
    logger.info("Shutting down Land Monitoring API...")


app = FastAPI(
    title="AI Land Degradation & Biodiversity Monitoring API",
    description="Monitor land health and biodiversity across Punjab, Pakistan (SDG 15)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze.router, prefix="/api/v1", tags=["Analysis"])
app.include_router(forecast.router, prefix="/api/v1", tags=["Forecast"])
app.include_router(recommendations.router, prefix="/api/v1", tags=["Recommendations"])
app.include_router(trends.router, prefix="/api/v1", tags=["Trends"])


@app.get("/")
async def root():
    """Health check — service running."""
    return {"status": "running", "version": "1.0", "service": "ALDBMS API"}


@app.get("/health")
async def health_check():
    """Legacy health endpoint."""
    return {"status": "healthy", "service": "land-monitoring-api", "version": "1.0"}


@app.get("/api/v1/health")
async def api_health_detailed():
    """Detailed health: DB, models, API."""
    import pandas as pd

    db_ok = False
    record_count = 0
    samples = PROJECT_ROOT / "data" / "samples" / "land_records.csv"
    if samples.exists():
        db_ok = True
        record_count = len(pd.read_csv(samples))

    model_ok = (PROJECT_ROOT / "src" / "models" / "saved_models" / "random_forest_classifier.pkl").exists()
    forecaster_ok = (PROJECT_ROOT / "src" / "models" / "saved_models" / "sklearn_forecaster.pkl").exists()

    return {
        "status": "healthy" if db_ok and model_ok else "degraded",
        "version": "1.0.0",
        "database": {"connected": db_ok, "records": record_count},
        "models": {"classifier_loaded": model_ok, "forecaster_available": forecaster_ok},
        "api": "operational",
    }


@app.get("/api/v1/districts")
async def list_districts():
    """Punjab districts with latest land health stats."""
    import pandas as pd

    path = PROJECT_ROOT / "data" / "samples" / "land_records.csv"
    if not path.exists():
        return {"districts": [], "message": "No sample data"}

    df = pd.read_csv(path)
    districts = []
    for name, grp in df.groupby("district"):
        districts.append({
            "name": name,
            "records": int(len(grp)),
            "avg_ndvi": round(float(grp["ndvi_value"].mean()), 4),
            "avg_risk": round(float(grp["risk_score"].mean()), 4),
            "healthy_pct": round((grp["land_status"] == "healthy").mean() * 100, 1),
            "at_risk_pct": round((grp["land_status"] == "at_risk").mean() * 100, 1),
            "degraded_pct": round((grp["land_status"] == "degraded").mean() * 100, 1),
        })
    return {"districts": districts, "count": len(districts)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host="0.0.0.0", port=8000, reload=True)
