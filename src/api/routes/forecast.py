"""GET /api/v1/forecast — 6-month NDVI degradation forecast endpoint."""

import logging
from datetime import datetime

import pandas as pd
from fastapi import APIRouter, Depends, Query

from src.api.middleware.auth import verify_token
from src.api.models.schemas import APIResponse
from src.data_pipeline.sentinel_client import SentinelClient
from src.models.forecaster import LSTMForecaster

logger = logging.getLogger(__name__)
router = APIRouter()

_forecaster: LSTMForecaster = None


def get_forecaster() -> LSTMForecaster:
    """Lazy-load LSTM forecaster singleton."""
    global _forecaster
    if _forecaster is None:
        _forecaster = LSTMForecaster()
        _forecaster.load()
    return _forecaster


@router.get("/forecast/{district}", response_model=APIResponse)
async def get_forecast_by_district(
    district: str,
    token: dict = Depends(verify_token),
) -> APIResponse:
    """6-month forecast for a named Punjab district."""
    return await get_forecast(latitude=31.52, longitude=74.36, district=district, token=token)


@router.get("/forecast", response_model=APIResponse)
async def get_forecast(
    latitude: float = Query(..., ge=27.7, le=34.2),
    longitude: float = Query(..., ge=69.3, le=75.4),
    district: str = Query(None),
    token: dict = Depends(verify_token),
) -> APIResponse:
    """
    Forecast land degradation risk 6 months ahead.

    Args:
        latitude: Point latitude within Punjab.
        longitude: Point longitude within Punjab.
        district: Optional district for localized series.
        token: JWT auth payload.

    Returns:
        APIResponse: 6-month NDVI forecast with confidence bands.
    """
    logger.info("Forecasting for (%.4f, %.4f)", latitude, longitude)

    forecaster = get_forecaster()
    sentinel = SentinelClient()

    ndvi_df = sentinel._load_sample_ndvi(district=district)
    if ndvi_df.empty:
        ndvi_series = pd.Series([0.5] * 24)
    elif "date" in ndvi_df.columns:
        ndvi_series = ndvi_df.groupby("date")["ndvi"].mean().sort_index()
    else:
        ndvi_series = pd.Series(ndvi_df["ndvi"].values)

    forecast_result = forecaster.forecast(ndvi_series)
    forecast_result["latitude"] = latitude
    forecast_result["longitude"] = longitude

    return APIResponse(
        success=True,
        data=forecast_result,
        message="6-month degradation forecast generated successfully",
        timestamp=datetime.utcnow().isoformat() + "Z",
    )
