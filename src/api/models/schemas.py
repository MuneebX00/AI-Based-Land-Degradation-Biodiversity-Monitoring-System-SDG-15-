"""Pydantic request/response schemas for the land monitoring API."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    """Request body for land analysis endpoint."""

    latitude: float = Field(..., ge=27.7, le=34.2, description="Latitude within Punjab")
    longitude: float = Field(..., ge=69.3, le=75.4, description="Longitude within Punjab")
    date: Optional[str] = Field(None, description="Analysis date YYYY-MM-DD")
    district: Optional[str] = Field(None, description="District name")


class AnalyzeResponse(BaseModel):
    """Land analysis result."""

    latitude: float
    longitude: float
    ndvi: float
    land_status: str
    confidence: float
    risk_score: float
    probabilities: Dict[str, float]


class ForecastRequest(BaseModel):
    """Query parameters for forecast endpoint."""

    latitude: float = Field(..., ge=27.7, le=34.2)
    longitude: float = Field(..., ge=69.3, le=75.4)
    district: Optional[str] = None


class ForecastPoint(BaseModel):
    """Single month forecast point."""

    date: str
    ndvi: float
    lower_bound: float
    upper_bound: float
    risk_level: str


class ForecastResponse(BaseModel):
    """6-month forecast response."""

    latitude: float
    longitude: float
    forecast_months: int
    predictions: List[ForecastPoint]
    trend: str
    degradation_risk: float


class RecommendationItem(BaseModel):
    """Single conservation recommendation."""

    action_type: str
    priority: str
    description: str
    priority_score: int
    land_status: str


class RecommendationsResponse(BaseModel):
    """Recommendations list response."""

    latitude: float
    longitude: float
    land_status: str
    risk_score: float
    recommendations: List[RecommendationItem]
    summary: Dict[str, Any]


class TrendPoint(BaseModel):
    """Single trend data point."""

    date: str
    ndvi: float
    district: Optional[str] = None


class TrendsResponse(BaseModel):
    """Historical trends response."""

    latitude: float
    longitude: float
    district: Optional[str]
    trends: List[TrendPoint]
    ndvi_mean: float
    ndvi_trend_slope: float


class APIResponse(BaseModel):
    """Standard API response wrapper."""

    success: bool
    data: Any
    message: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
