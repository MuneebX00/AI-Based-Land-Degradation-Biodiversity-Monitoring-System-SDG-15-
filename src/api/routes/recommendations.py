"""GET /api/v1/recommendations — conservation action recommendations."""

import logging
from datetime import datetime

from fastapi import APIRouter, Depends, Query

from src.api.middleware.auth import verify_token
from src.api.models.schemas import APIResponse
from src.recommendation.engine import RecommendationEngine

logger = logging.getLogger(__name__)
router = APIRouter()

_engine: RecommendationEngine = None


def get_engine() -> RecommendationEngine:
    """Lazy-load recommendation engine singleton."""
    global _engine
    if _engine is None:
        _engine = RecommendationEngine()
    return _engine


@router.get("/recommendations", response_model=APIResponse)
async def get_recommendations(
    latitude: float = Query(..., ge=27.7, le=34.2),
    longitude: float = Query(..., ge=69.3, le=75.4),
    land_status: str = Query("at_risk"),
    risk_score: float = Query(0.5, ge=0.0, le=1.0),
    drought_index: float = Query(0.0, ge=0.0, le=1.0),
    district: str = Query(None),
    token: dict = Depends(verify_token),
) -> APIResponse:
    """
    Get conservation recommendations for a land parcel.

    Args:
        latitude: Point latitude.
        longitude: Point longitude.
        land_status: Current land status.
        risk_score: Risk score 0-1.
        drought_index: Drought index 0-1.
        district: Optional district name.
        token: JWT auth payload.

    Returns:
        APIResponse: Prioritized conservation actions.
    """
    engine = get_engine()
    recommendations = engine.get_recommendations(
        land_status=land_status,
        risk_score=risk_score,
        drought_index=drought_index,
        district=district,
    )
    summary = engine.get_summary(land_status, risk_score)

    data = {
        "latitude": latitude,
        "longitude": longitude,
        "land_status": land_status,
        "risk_score": risk_score,
        "recommendations": recommendations,
        "summary": summary,
    }

    return APIResponse(
        success=True,
        data=data,
        message=f"Generated {len(recommendations)} conservation recommendations",
        timestamp=datetime.utcnow().isoformat() + "Z",
    )
