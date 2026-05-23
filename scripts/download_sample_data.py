"""Generate realistic synthetic sample data for Punjab land monitoring."""

import logging
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.training.data_generation import (
    generate_climate_data,
    generate_land_records,
    generate_ndvi_timeseries,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def generate_training_features(seed: int = 42) -> pd.DataFrame:
    """
    Export full training feature matrix (includes ndvi_category for viz only).

    Args:
        seed: Random seed.

    Returns:
        pd.DataFrame: Training features aligned with land_records.
    """
    return generate_land_records(n_records=500, seed=seed)


def main() -> None:
    """Generate and save all sample datasets to data/samples/."""
    samples_dir = PROJECT_ROOT / "data" / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)
    (PROJECT_ROOT / "data" / "raw").mkdir(parents=True, exist_ok=True)
    (PROJECT_ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)

    logger.info("Generating land records (realistic overlap + noise)...")
    land_df = generate_land_records()
    land_path = samples_dir / "land_records.csv"
    land_df.to_csv(land_path, index=False)
    logger.info("Saved %d land records to %s", len(land_df), land_path)

    logger.info("Generating NDVI time series...")
    ndvi_df = generate_ndvi_timeseries()
    ndvi_path = samples_dir / "ndvi_timeseries.csv"
    ndvi_df.to_csv(ndvi_path, index=False)
    logger.info("Saved NDVI time series to %s", ndvi_path)

    logger.info("Generating climate data...")
    climate_df = generate_climate_data()
    climate_path = samples_dir / "climate_records.csv"
    climate_df.to_csv(climate_path, index=False)
    logger.info("Saved climate data to %s", climate_path)

    logger.info("Saving training features export...")
    features_df = land_df.copy()
    features_path = samples_dir / "training_features.csv"
    features_df.to_csv(features_path, index=False)
    logger.info("Saved training features to %s", features_path)

    status_counts = land_df["land_status"].value_counts(normalize=True)
    logger.info("Land status distribution:\n%s", status_counts)
    logger.info(
        "ndvi_category retained for visualization only — excluded from model training."
    )
    logger.info("Sample data generation complete.")


if __name__ == "__main__":
    main()
