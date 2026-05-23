"""
Realistic semi-synthetic dataset generation with overlap, noise, and label ambiguity.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from src.utils.constants import (
    LABEL_NOISE_RATE_MAX,
    LABEL_NOISE_RATE_MIN,
    NDVI_SAMPLE_RANGES,
    NOISE_STD_NDVI,
    STATUS_DISTRIBUTION,
)
from src.utils.risk_index import assign_land_status_from_ndvi, compute_environmental_risk_score

logger = logging.getLogger(__name__)

DISTRICTS: Dict[str, Tuple[float, float]] = {
    "Lahore": (31.5204, 74.3587),
    "Faisalabad": (31.4504, 73.1350),
    "Multan": (30.1575, 71.5249),
    "Rawalpindi": (33.5651, 73.0169),
    "Gujranwala": (32.1877, 74.1945),
}

PUNJAB_LAT_MIN, PUNJAB_LAT_MAX = 27.7, 34.2
PUNJAB_LON_MIN, PUNJAB_LON_MAX = 69.3, 75.4

ADJACENT_FLIPS = {
    "healthy": "at_risk",
    "at_risk": "degraded",
    "degraded": "at_risk",
}


def _sample_ndvi_for_status(status: str, rng: np.random.Generator) -> float:
    """Sample NDVI from overlapping class-conditional range."""
    lo, hi = NDVI_SAMPLE_RANGES[status]
    return float(rng.uniform(lo, hi))


def _apply_label_noise(label: str, rng: np.random.Generator) -> str:
    """Flip label to adjacent class with small probability (3–7%)."""
    rate = rng.uniform(LABEL_NOISE_RATE_MIN, LABEL_NOISE_RATE_MAX)
    if rng.random() > rate:
        return label
    return ADJACENT_FLIPS.get(label, label)


def _ndvi_category_for_viz(ndvi: float) -> int:
    """NDVI bin for visualization only — NOT for training."""
    if ndvi >= 0.55:
        return 2
    if ndvi >= 0.35:
        return 1
    return 0


def generate_land_records(n_records: int = 500, seed: int = 42) -> pd.DataFrame:
    """
    Generate realistic land records with overlapping NDVI and environmental risk.

    Pipeline:
        1. Sample intended class stratum (60/25/15)
        2. Draw NDVI from overlapping range + Gaussian noise
        3. Assign label from noisy NDVI (may disagree with stratum)
        4. Apply adjacent label noise (3–7%)
        5. Compute risk_score from environmental factors only

    Args:
        n_records: Total records.
        seed: Random seed.

    Returns:
        pd.DataFrame: Land records with features and labels.
    """
    rng = np.random.default_rng(seed)
    climate_df = generate_climate_data(months=24, seed=seed)
    climate_agg = (
        climate_df.groupby("district")
        .agg(
            avg_temperature=("temperature", "mean"),
            avg_rainfall=("rainfall", "mean"),
            avg_humidity=("humidity", "mean"),
        )
        .reset_index()
    )

    ndvi_ts = generate_ndvi_timeseries(months=24, seed=seed)
    ndvi_agg = (
        ndvi_ts.groupby("district")
        .agg(ndvi_mean=("ndvi", "mean"), ndvi_std=("ndvi", "std"))
        .reset_index()
    )

    districts = list(DISTRICTS.keys())
    per_district = n_records // len(districts)
    status_slots = {
        "healthy": int(per_district * STATUS_DISTRIBUTION["healthy"]),
        "at_risk": int(per_district * STATUS_DISTRIBUTION["at_risk"]),
        "degraded": per_district - int(per_district * STATUS_DISTRIBUTION["healthy"])
        - int(per_district * STATUS_DISTRIBUTION["at_risk"]),
    }

    records: List[dict] = []
    for district in districts:
        center_lat, center_lon = DISTRICTS[district]
        district_statuses = (
            ["healthy"] * status_slots["healthy"]
            + ["at_risk"] * status_slots["at_risk"]
            + ["degraded"] * status_slots["degraded"]
        )
        rng.shuffle(district_statuses)

        cl = climate_agg[climate_agg["district"] == district]
        avg_temp = float(cl["avg_temperature"].iloc[0]) if len(cl) else 30.0
        avg_rain = float(cl["avg_rainfall"].iloc[0]) if len(cl) else 45.0
        avg_hum = float(cl["avg_humidity"].iloc[0]) if len(cl) else 55.0

        nd = ndvi_agg[ndvi_agg["district"] == district]
        ndvi_mean_d = float(nd["ndvi_mean"].iloc[0]) if len(nd) else 0.45
        ndvi_std_d = float(nd["ndvi_std"].iloc[0]) if len(nd) else 0.05

        for stratum in district_statuses:
            lat = float(np.clip(center_lat + rng.uniform(-0.35, 0.35), PUNJAB_LAT_MIN, PUNJAB_LAT_MAX))
            lon = float(np.clip(center_lon + rng.uniform(-0.35, 0.35), PUNJAB_LON_MIN, PUNJAB_LON_MAX))

            ndvi = _sample_ndvi_for_status(stratum, rng)
            ndvi += rng.normal(0, NOISE_STD_NDVI)
            ndvi = float(np.clip(ndvi, 0.0, 1.0))

            label = assign_land_status_from_ndvi(ndvi)
            label = _apply_label_noise(label, rng)

            ndvi_trend = ndvi - ndvi_mean_d
            risk = compute_environmental_risk_score(
                ndvi=ndvi,
                rainfall=avg_rain,
                temperature=avg_temp,
                humidity=avg_hum,
                ndvi_trend=ndvi_trend,
                rng=rng,
            )

            records.append({
                "latitude": round(lat, 6),
                "longitude": round(lon, 6),
                "district": district,
                "ndvi_value": round(ndvi, 4),
                "land_status": label,
                "risk_score": round(risk, 4),
                "ndvi_category": _ndvi_category_for_viz(ndvi),
                "avg_temperature": round(avg_temp, 2),
                "avg_rainfall": round(avg_rain, 2),
                "avg_humidity": round(avg_hum, 2),
                "seasonal_ndvi": round(ndvi_mean_d, 4),
                "ndvi_trend": round(ndvi_trend, 4),
                "ndvi_volatility": round(ndvi_std_d, 4),
                "drought_index": round(
                    (1.0 - avg_rain / 120.0) * 0.5 + (1.0 - ndvi) * 0.5, 4
                ),
                "recorded_at": datetime.now().isoformat(),
            })

    df = pd.DataFrame(records)
    logger.info(
        "Generated %d records | label noise applied | overlap ranges used",
        len(df),
    )
    return df


def generate_ndvi_timeseries(months: int = 24, seed: int = 42) -> pd.DataFrame:
    """Generate monthly NDVI time series with seasonal variation and noise."""
    rng = np.random.default_rng(seed)
    end_date = datetime.now().replace(day=1)
    dates = [end_date - timedelta(days=30 * i) for i in range(months - 1, -1, -1)]
    rows = []

    for district, (lat, lon) in DISTRICTS.items():
        base_ndvi = rng.uniform(0.35, 0.65)
        for dt in dates:
            seasonal = 0.08 * np.sin(2 * np.pi * dt.month / 12)
            noise = rng.normal(0, NOISE_STD_NDVI)
            ndvi = float(np.clip(base_ndvi + seasonal + noise, 0.1, 0.9))
            rows.append({
                "district": district,
                "date": dt.strftime("%Y-%m-%d"),
                "ndvi": round(ndvi, 4),
                "latitude": lat,
                "longitude": lon,
            })

    return pd.DataFrame(rows)


def generate_climate_data(months: int = 24, seed: int = 42) -> pd.DataFrame:
    """Generate monthly climate records for Punjab districts."""
    rng = np.random.default_rng(seed)
    end_date = datetime.now().replace(day=1)
    dates = [end_date - timedelta(days=30 * i) for i in range(months - 1, -1, -1)]
    rows = []

    for district, (lat, lon) in DISTRICTS.items():
        for dt in dates:
            month = dt.month
            temp = 28 + 8 * np.sin(2 * np.pi * (month - 4) / 12) + rng.normal(0, 2)
            rainfall = max(0.0, 40 + 60 * np.sin(2 * np.pi * (month - 7) / 12) + rng.normal(0, 15))
            humidity = float(np.clip(55 + 20 * np.sin(2 * np.pi * month / 12) + rng.normal(0, 5), 20, 95))
            rows.append({
                "district": district,
                "latitude": lat,
                "longitude": lon,
                "date": dt.strftime("%Y-%m-%d"),
                "temperature": round(temp, 2),
                "rainfall": round(rainfall, 2),
                "humidity": round(humidity, 2),
            })

    return pd.DataFrame(rows)
