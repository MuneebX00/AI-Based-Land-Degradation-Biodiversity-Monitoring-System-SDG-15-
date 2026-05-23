"""
Environmental risk index — predictive composite, NOT derived from land_status.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_drought_index(rainfall: float, ndvi: float, temperature: float) -> float:
    """
    Drought stress index in [0, 1] from rainfall deficit and vegetation stress.

    Args:
        rainfall: Mean rainfall (mm).
        ndvi: NDVI value.
        temperature: Mean temperature (C).

    Returns:
        float: Drought index.
    """
    rain_norm = np.clip(1.0 - rainfall / 120.0, 0.0, 1.0)
    veg_stress = np.clip(1.0 - ndvi, 0.0, 1.0)
    temp_stress = np.clip((temperature - 30.0) / 15.0, 0.0, 1.0)
    return float(0.45 * rain_norm + 0.40 * veg_stress + 0.15 * temp_stress)


def compute_environmental_risk_score(
    ndvi: float,
    rainfall: float,
    temperature: float,
    humidity: float,
    ndvi_trend: float = 0.0,
    rng: np.random.Generator | None = None,
) -> float:
    """
    Weighted environmental risk index — independent of land_status label.

    Components:
        - Low NDVI increases risk
        - Low rainfall / high temperature increase drought component
        - Negative vegetation trend increases risk
        - Small stochastic component for sensor ambiguity

    Args:
        ndvi: NDVI value [0, 1].
        rainfall: Mean rainfall (mm).
        temperature: Mean temperature (C).
        humidity: Mean humidity (%).
        ndvi_trend: NDVI change vs district mean.
        rng: Optional RNG for reproducible noise.

    Returns:
        float: Risk score in [0, 1].
    """
    if rng is None:
        rng = np.random.default_rng()

    drought = compute_drought_index(rainfall, ndvi, temperature)
    low_ndvi = np.clip(1.0 - ndvi, 0.0, 1.0)
    trend_risk = np.clip(0.5 - ndvi_trend, 0.0, 1.0)  # negative trend -> higher risk
    humidity_stress = np.clip(1.0 - humidity / 100.0, 0.0, 1.0) * 0.2

    base = (
        0.35 * low_ndvi
        + 0.30 * drought
        + 0.20 * trend_risk
        + 0.15 * humidity_stress
    )
    noise = rng.normal(0, 0.04)
    return float(np.clip(base + noise, 0.0, 1.0))


def assign_land_status_from_ndvi(ndvi: float) -> str:
    """Assign degradation label from NDVI thresholds."""
    from src.utils.constants import NDVI_AT_RISK_MIN, NDVI_HEALTHY_MIN

    if ndvi >= NDVI_HEALTHY_MIN:
        return "healthy"
    if ndvi >= NDVI_AT_RISK_MIN:
        return "at_risk"
    return "degraded"
