"""NDVI feature engineering: trends, seasonality, volatility."""

import logging
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def compute_ndvi_trend(ndvi_series: pd.Series) -> float:
    """
    Compute linear NDVI trend slope over time.

    Args:
        ndvi_series: Time-ordered NDVI values.

    Returns:
        float: Trend slope (positive = improving vegetation).
    """
    if len(ndvi_series) < 2:
        return 0.0
    x = np.arange(len(ndvi_series))
    slope, _ = np.polyfit(x, ndvi_series.values, 1)
    return float(slope)


def compute_seasonal_variation(ndvi_series: pd.Series, dates: pd.Series) -> float:
    """
    Compute seasonal NDVI amplitude (max - min per year).

    Args:
        ndvi_series: NDVI values.
        dates: Corresponding datetime series.

    Returns:
        float: Seasonal variation index.
    """
    if len(ndvi_series) < 4:
        return float(ndvi_series.std()) if len(ndvi_series) > 1 else 0.0

    df = pd.DataFrame({"ndvi": ndvi_series.values, "month": pd.to_datetime(dates).dt.month})
    monthly_mean = df.groupby("month")["ndvi"].mean()
    return float(monthly_mean.max() - monthly_mean.min())


def compute_volatility_index(ndvi_series: pd.Series, window: int = 3) -> float:
    """
    Compute rolling NDVI volatility (standard deviation of changes).

    Args:
        ndvi_series: Time-ordered NDVI values.
        window: Rolling window size.

    Returns:
        float: Volatility index.
    """
    if len(ndvi_series) < window + 1:
        return float(ndvi_series.std()) if len(ndvi_series) > 1 else 0.0
    rolling_std = ndvi_series.diff().rolling(window=window).std()
    return float(rolling_std.mean())


def extract_ndvi_features(
    df: pd.DataFrame,
    ndvi_col: str = "ndvi",
    date_col: str = "date",
    group_col: Optional[str] = "district",
) -> pd.DataFrame:
    """
    Extract NDVI features from time series DataFrame.

    Args:
        df: Input DataFrame with NDVI time series.
        ndvi_col: Column name for NDVI values.
        date_col: Column name for dates.
        group_col: Optional grouping column (e.g. district).

    Returns:
        pd.DataFrame: One row per group with computed features.
    """
    if ndvi_col not in df.columns:
        raise ValueError(f"Column '{ndvi_col}' not found in DataFrame")

    df = df.copy()
    if date_col in df.columns:
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col)

    groups = [("_all", df)] if group_col is None or group_col not in df.columns else df.groupby(group_col)
    features_list: List[Dict] = []

    for name, group in groups:
        series = group[ndvi_col]
        dates = group[date_col] if date_col in group.columns else pd.Series(range(len(series)))

        feat = {
            "group": name,
            "ndvi_mean": float(series.mean()),
            "ndvi_std": float(series.std()),
            "ndvi_min": float(series.min()),
            "ndvi_max": float(series.max()),
            "ndvi_trend": compute_ndvi_trend(series),
            "seasonal_variation": compute_seasonal_variation(series, dates),
            "volatility_index": compute_volatility_index(series),
            "ndvi_latest": float(series.iloc[-1]),
            "ndvi_change_3m": float(series.iloc[-1] - series.iloc[max(0, len(series) - 4)]),
        }
        features_list.append(feat)

    result = pd.DataFrame(features_list)
    if group_col and group_col in df.columns:
        result = result.rename(columns={"group": group_col})

    logger.info("Extracted NDVI features for %d groups", len(result))
    return result


def ndvi_to_health_indicator(ndvi: float) -> str:
    """
    Map NDVI value to preliminary health indicator.

    Args:
        ndvi: NDVI value (0-1).

    Returns:
        str: 'healthy', 'at_risk', or 'degraded'.
    """
    if ndvi >= 0.55:
        return "healthy"
    if ndvi >= 0.35:
        return "at_risk"
    return "degraded"
