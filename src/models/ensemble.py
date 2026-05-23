"""Ensemble model combining Random Forest classifier and LSTM forecaster."""

import logging
from typing import Dict, List

import pandas as pd

from src.models.classifier import LandClassifier
from src.models.forecaster import LSTMForecaster

logger = logging.getLogger(__name__)


class EnsembleModel:
    """
    Combine classification and forecasting for comprehensive land assessment.

    Merges RF/XGBoost land status with LSTM degradation risk forecast.
    """

    def __init__(self):
        """Initialize ensemble with classifier and forecaster."""
        self.classifier = LandClassifier(model_type="random_forest")
        self.forecaster = LSTMForecaster()
        self._loaded = False

    def load(self) -> None:
        """Load both sub-models from disk."""
        self.classifier.load()
        self.forecaster.load()
        self._loaded = True
        logger.info("Ensemble models loaded")

    def predict(
        self,
        features_df: pd.DataFrame,
        ndvi_series: pd.Series,
    ) -> Dict:
        """
        Run ensemble prediction combining classification and forecast.

        Args:
            features_df: Feature DataFrame for classifier.
            ndvi_series: Historical NDVI for forecaster.

        Returns:
            dict: Combined classification and forecast results.
        """
        if not self._loaded:
            self.load()

        classification = self.classifier.predict(features_df)[0]
        forecast = self.forecaster.forecast(ndvi_series)

        combined_risk = (
            0.6 * forecast["degradation_risk"]
            + 0.4 * (1 - classification["confidence"])
        )

        if classification["land_status"] == "degraded" or combined_risk > 0.7:
            overall_status = "degraded"
        elif classification["land_status"] == "at_risk" or combined_risk > 0.4:
            overall_status = "at_risk"
        else:
            overall_status = "healthy"

        return {
            "land_status": overall_status,
            "classification": classification,
            "forecast": forecast,
            "combined_risk_score": round(combined_risk, 4),
            "recommendation_urgency": "high" if combined_risk > 0.7 else "medium" if combined_risk > 0.4 else "low",
        }
