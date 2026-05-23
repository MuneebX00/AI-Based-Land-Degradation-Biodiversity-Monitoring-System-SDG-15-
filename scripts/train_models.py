"""Train classifiers (leakage-free) and sklearn forecaster; save evaluation artifacts."""

import logging
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    """Regenerate data if missing, train classifiers, train forecaster."""
    samples_dir = PROJECT_ROOT / "data" / "samples"
    land_path = samples_dir / "land_records.csv"

    if not land_path.exists():
        logger.info("Sample data missing — generating...")
        from scripts.download_sample_data import main as download_main
        download_main()

    from src.training.trainer import run_full_training_pipeline

    summary = run_full_training_pipeline()
    best_with = max(
        summary["with_risk_score"].items(),
        key=lambda x: x[1]["f1_weighted"],
    )
    logger.info(
        "Best model (with risk_score): %s | acc=%.3f",
        best_with[0],
        best_with[1]["test_accuracy"],
    )

    logger.info("Training sklearn forecaster...")
    from src.models.forecaster import LSTMForecaster

    ndvi_df = pd.read_csv(samples_dir / "ndvi_timeseries.csv")
    ndvi_series = ndvi_df.groupby("date")["ndvi"].mean().sort_index()
    forecaster = LSTMForecaster()
    forecaster.train(ndvi_series, epochs=150)
    forecaster.save()
    logger.info("Training pipeline complete.")


if __name__ == "__main__":
    main()
