"""POST /api/v1/analyze — land status classification endpoint."""

import logging
from datetime import datetime

from fastapi import APIRouter, Depends

from src.api.middleware.auth import verify_token
from src.api.models.schemas import AnalyzeRequest, APIResponse
from src.data_pipeline.climate_client import ClimateClient
from src.data_pipeline.sentinel_client import SentinelClient
from src.features.climate_features import compute_point_climate_features
from src.features.feature_pipeline import FeaturePipeline
from src.models.classifier import LandClassifier

logger = logging.getLogger(__name__)
router = APIRouter()

_classifier: LandClassifier = None
_pipeline: FeaturePipeline = None


def get_classifier() -> LandClassifier:
    """Lazy-load land classifier singleton."""
    global _classifier
    if _classifier is None:
        _classifier = LandClassifier(model_type="random_forest")
        _classifier.load()
    return _classifier


def get_pipeline() -> FeaturePipeline:
    """Lazy-load feature pipeline singleton."""
    global _pipeline
    if _pipeline is None:
        _pipeline = FeaturePipeline()
    return _pipeline


@router.post("/analyze", response_model=APIResponse)
async def analyze_land(
    request: AnalyzeRequest,
    token: dict = Depends(verify_token),
) -> APIResponse:
    """
    Analyze land health at given coordinates.

    Fetches NDVI and climate data, runs ML classifier, returns status.

    Args:
        request: Latitude, longitude, optional date and district.
        token: JWT auth payload.

    Returns:
        APIResponse: Classification result with confidence scores.
    """
    logger.info("Analyzing land at (%.4f, %.4f)", request.latitude, request.longitude)

    sentinel = SentinelClient()
    climate_client = ClimateClient()
    classifier = get_classifier()
    pipeline = get_pipeline()

    ndvi = sentinel.get_ndvi_for_point(request.latitude, request.longitude, request.date)

    city = request.district or "Lahore"
    weather = climate_client.fetch_current_weather(city)
    climate_feats = compute_point_climate_features(
        weather["temperature"],
        weather["rainfall"],
        weather["humidity"],
        ndvi,
    )

    features_df = pipeline.prepare_inference_features(
        ndvi=ndvi,
        temperature=climate_feats["temperature"],
        rainfall=climate_feats["rainfall"],
        humidity=climate_feats["humidity"],
        latitude=request.latitude,
        longitude=request.longitude,
        district=city,
    )

    predictions = classifier.predict(features_df)
    pred = predictions[0]

    risk_score = float(features_df["risk_score"].iloc[0])

    data = {
        "latitude": request.latitude,
        "longitude": request.longitude,
        "ndvi": round(ndvi, 4),
        "land_status": pred["land_status"],
        "confidence": round(pred["confidence"], 4),
        "risk_score": round(risk_score, 4),
        "probabilities": pred["probabilities"],
        "district": request.district,
        "analyzed_at": request.date or datetime.utcnow().strftime("%Y-%m-%d"),
    }

    return APIResponse(
        success=True,
        data=data,
        message=f"Land classified as '{pred['land_status']}' with {pred['confidence']:.0%} confidence",
        timestamp=datetime.utcnow().isoformat() + "Z",
    )
