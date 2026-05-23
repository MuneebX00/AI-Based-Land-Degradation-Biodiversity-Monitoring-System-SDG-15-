"""Tests for ML models."""

import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture(scope="module")
def training_data():
    """Load or generate training data."""
    samples_path = PROJECT_ROOT / "data" / "samples" / "training_features.csv"
    if not samples_path.exists():
        from scripts.download_sample_data import generate_training_features
        return generate_training_features()
    return pd.read_csv(samples_path)


def test_classifier_train_and_predict(training_data):
    """Test Random Forest training and prediction."""
    from src.models.classifier import LandClassifier

    clf = LandClassifier(model_type="random_forest")
    metrics = clf.train(training_data, tune=False)
    assert metrics["test_accuracy"] > 0.3

    predictions = clf.predict(training_data.head(5))
    assert len(predictions) == 5
    assert predictions[0]["land_status"] in ("healthy", "at_risk", "degraded")


def test_forecaster_forecast():
    """Test sklearn forecaster linear fallback and full forecast pipeline."""
    from src.models.forecaster import LSTMForecaster

    series = pd.Series([0.4, 0.45, 0.5, 0.48, 0.52, 0.55] * 4)
    forecaster = LSTMForecaster()
    fallback = forecaster._fallback_forecast(series.values)
    assert len(fallback) == 6

    forecaster.train(series, epochs=50)
    result = forecaster.forecast(series)
    assert len(result["predictions"]) == 6
    assert "lower_bound" in result["predictions"][0]
    assert "label" in result["predictions"][0]
    assert result["predictions"][0]["upper_bound"] - result["predictions"][0]["lower_bound"] == pytest.approx(0.1, abs=0.01)
