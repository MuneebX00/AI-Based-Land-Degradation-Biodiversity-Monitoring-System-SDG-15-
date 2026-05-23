"""Climate feature engineering: soil moisture index, drought index."""

import logging
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def compute_soil_moisture_index(
    rainfall: float,
    temperature: float,
    humidity: float,
) -> float:
    """
    Estimate soil moisture index from climate variables.

    Higher values indicate better soil moisture conditions.

    Args:
        rainfall: Monthly rainfall in mm.
        temperature: Average temperature in Celsius.
        humidity: Relative humidity percentage.

    Returns:
        float: Soil moisture index (0-1).
    """
    rain_component = min(rainfall / 150.0, 1.0)
    temp_penalty = max(0, (temperature - 25) / 20)
    humidity_component = humidity / 100.0
    smi = 0.5 * rain_component + 0.3 * humidity_component + 0.2 * (1 - temp_penalty)
    return float(np.clip(smi, 0.0, 1.0))


def compute_drought_index(
    rainfall: float,
    ndvi: float,
    temperature: float,
) -> float:
    """
    Compute drought stress index combining rainfall deficit and vegetation stress.

    Higher values indicate more severe drought/degradation risk.

    Args:
        rainfall: Monthly rainfall in mm.
        ndvi: Current NDVI value.
        temperature: Average temperature in Celsius.

    Returns:
        float: Drought index (0-1).
    """
    rain_deficit = max(0, 1 - rainfall / 100.0)
    vegetation_stress = max(0, 1 - ndvi)
    heat_stress = max(0, (temperature - 30) / 15)
    drought = 0.45 * rain_deficit + 0.40 * vegetation_stress + 0.15 * heat_stress
    return float(np.clip(drought, 0.0, 1.0))


def extract_climate_features(
    df: pd.DataFrame,
    group_col: Optional[str] = "district",
) -> pd.DataFrame:
    """
    Extract aggregated climate features from records DataFrame.

    Args:
        df: Climate DataFrame with temperature, rainfall, humidity.
        group_col: Column to group by.

    Returns:
        pd.DataFrame: Aggregated climate features per group.
    """
    required = {"temperature", "rainfall", "humidity"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    agg_funcs = {
        "temperature": ["mean", "max", "min", "std"],
        "rainfall": ["mean", "sum", "min", "max"],
        "humidity": ["mean", "min", "max"],
    }

    if group_col and group_col in df.columns:
        grouped = df.groupby(group_col).agg(agg_funcs)
        grouped.columns = ["_".join(col).strip() for col in grouped.columns]
        result = grouped.reset_index()
    else:
        result = pd.DataFrame([{
            "temperature_mean": df["temperature"].mean(),
            "rainfall_mean": df["rainfall"].mean(),
            "humidity_mean": df["humidity"].mean(),
        }])

    for _, row in result.iterrows():
        smi = compute_soil_moisture_index(
            row.get("rainfall_mean", 50),
            row.get("temperature_mean", 30),
            row.get("humidity_mean", 55),
        )
        result.loc[result.index[result.index == _], "soil_moisture_index"] = smi

    if "soil_moisture_index" not in result.columns:
        result["soil_moisture_index"] = result.apply(
            lambda r: compute_soil_moisture_index(
                r.get("rainfall_mean", 50),
                r.get("temperature_mean", 30),
                r.get("humidity_mean", 55),
            ),
            axis=1,
        )

    logger.info("Extracted climate features for %d groups", len(result))
    return result


def compute_point_climate_features(
    temperature: float,
    rainfall: float,
    humidity: float,
    ndvi: float,
) -> Dict[str, float]:
    """
    Compute climate features for a single observation point.

    Args:
        temperature: Temperature in Celsius.
        rainfall: Rainfall in mm.
        humidity: Humidity percentage.
        ndvi: NDVI value at the point.

    Returns:
        dict: Feature dictionary.
    """
    return {
        "soil_moisture_index": compute_soil_moisture_index(rainfall, temperature, humidity),
        "drought_index": compute_drought_index(rainfall, ndvi, temperature),
        "temperature": temperature,
        "rainfall": rainfall,
        "humidity": humidity,
    }
