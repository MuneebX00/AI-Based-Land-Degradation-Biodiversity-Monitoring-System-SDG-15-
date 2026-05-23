"""
Project-wide constants for NDVI thresholds and ML configuration.

Classification thresholds align with dashboard and API conventions.
"""

from typing import Final, List

# NDVI thresholds for label assignment (visualization / post-hoc labeling only)
NDVI_HEALTHY_MIN: Final[float] = 0.55
NDVI_AT_RISK_MIN: Final[float] = 0.35

# Overlapping sampling ranges for realistic synthetic data (intentional class overlap)
NDVI_SAMPLE_RANGES: Final[dict] = {
    "healthy": (0.55, 0.95),
    "at_risk": (0.30, 0.75),
    "degraded": (0.10, 0.50),
}

STATUS_DISTRIBUTION: Final[dict] = {
    "healthy": 0.60,
    "at_risk": 0.25,
    "degraded": 0.15,
}

# Features that must NEVER be used for model training (target leakage)
LEAKAGE_FEATURES: Final[List[str]] = [
    "ndvi_category",
    "land_status",
    "target",
]

# Default non-leaking feature set for classification
DEFAULT_CLASSIFICATION_FEATURES: Final[List[str]] = [
    "ndvi_value",
    "latitude",
    "longitude",
    "district_encoded",
    "seasonal_ndvi",
    "avg_temperature",
    "avg_rainfall",
    "avg_humidity",
    "drought_index",
    "ndvi_trend",
    "ndvi_volatility",
]

OPTIONAL_RISK_FEATURE: Final[str] = "risk_score"

NOISE_STD_NDVI: Final[float] = 0.03
LABEL_NOISE_RATE_MIN: Final[float] = 0.03
LABEL_NOISE_RATE_MAX: Final[float] = 0.07
