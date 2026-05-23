"""
Build classification feature matrices without leakage features.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Tuple

import pandas as pd
from sklearn.preprocessing import LabelEncoder

from src.utils.constants import (
    DEFAULT_CLASSIFICATION_FEATURES,
    LEAKAGE_FEATURES,
    OPTIONAL_RISK_FEATURE,
)

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def load_land_records(samples_dir: Path | None = None) -> pd.DataFrame:
    """Load land_records.csv from samples directory."""
    samples_dir = samples_dir or PROJECT_ROOT / "data" / "samples"
    path = samples_dir / "land_records.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run scripts/download_sample_data.py first.")
    return pd.read_csv(path)


def enrich_records(df: pd.DataFrame, samples_dir: Path | None = None) -> pd.DataFrame:
    """
    Merge seasonal NDVI and climate aggregates when not already present.

    Args:
        df: Land records DataFrame.
        samples_dir: Path to data/samples.

    Returns:
        pd.DataFrame: Enriched records.
    """
    samples_dir = samples_dir or PROJECT_ROOT / "data" / "samples"
    out = df.copy()

    if "district_encoded" not in out.columns:
        enc = LabelEncoder()
        out["district_encoded"] = enc.fit_transform(out["district"])

    if "seasonal_ndvi" not in out.columns:
        ndvi_path = samples_dir / "ndvi_timeseries.csv"
        if ndvi_path.exists():
            ndvi = pd.read_csv(ndvi_path)
            seasonal = ndvi.groupby("district")["ndvi"].mean().reset_index()
            seasonal.columns = ["district", "seasonal_ndvi"]
            out = out.merge(seasonal, on="district", how="left")
        else:
            out["seasonal_ndvi"] = out["ndvi_value"]

    for col in ("avg_temperature", "avg_rainfall", "avg_humidity", "ndvi_trend", "ndvi_volatility", "drought_index"):
        if col not in out.columns:
            if col == "drought_index" and "avg_rainfall" in out.columns:
                out["drought_index"] = (
                    (1.0 - out["avg_rainfall"] / 120.0) * 0.5 + (1.0 - out["ndvi_value"]) * 0.5
                ).round(4)
            elif col == "ndvi_trend" and "seasonal_ndvi" in out.columns:
                out["ndvi_trend"] = (out["ndvi_value"] - out["seasonal_ndvi"]).round(4)
            else:
                out[col] = 0.0

    return out


def get_training_feature_columns(include_risk_score: bool = True) -> List[str]:
    """
    Return ordered feature column names for training (no leakage).

    Args:
        include_risk_score: Whether to include environmental risk_score.

    Returns:
        list: Feature names.
    """
    cols = list(DEFAULT_CLASSIFICATION_FEATURES)
    if include_risk_score:
        cols.append(OPTIONAL_RISK_FEATURE)
    return cols


def build_xy(
    df: pd.DataFrame | None = None,
    include_risk_score: bool = True,
) -> Tuple[pd.DataFrame, pd.Series, List[str], LabelEncoder]:
    """
    Build X, y for classification without leakage features.

    Args:
        df: Optional pre-loaded land records.
        include_risk_score: Include risk_score in features.

    Returns:
        X, y, feature_columns, district_encoder (unused if district_encoded present)
    """
    if df is None:
        df = load_land_records()

    df = enrich_records(df)
    feature_cols = get_training_feature_columns(include_risk_score=include_risk_score)

    for leak in LEAKAGE_FEATURES:
        if leak in feature_cols:
            raise ValueError(f"Leakage feature '{leak}' must not be in training features")

    missing = [c for c in feature_cols if c not in df.columns]
    if missing:
        logger.warning("Missing columns %s — filling with 0", missing)
        for c in missing:
            df[c] = 0.0

    X = df[feature_cols].fillna(0)
    y = df["land_status"]

    district_enc = LabelEncoder()
    district_enc.fit(df["district"])

    return X, y, feature_cols, district_enc
