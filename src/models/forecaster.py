"""
NDVI time-series forecaster for 6-month land degradation risk.

Uses scikit-learn only (MLPRegressor + LinearRegression fallback).
No TensorFlow/Keras dependency — works on Windows without DLL issues.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import MinMaxScaler

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = Path(__file__).resolve().parent / "saved_models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

SEQUENCE_LENGTH = 12
FORECAST_HORIZON = 6
CONFIDENCE_MARGIN = 0.05

# Classification thresholds (aligned with dashboard sample data)
NDVI_HEALTHY_MIN = 0.55
NDVI_AT_RISK_MIN = 0.35


def _classify_ndvi(ndvi: float) -> str:
    """Map NDVI to land status label."""
    if ndvi >= NDVI_HEALTHY_MIN:
        return "Healthy"
    if ndvi >= NDVI_AT_RISK_MIN:
        return "At Risk"
    return "Degraded"


def _risk_level(ndvi: float) -> str:
    """Map NDVI to low/medium/high risk for API compatibility."""
    if ndvi >= NDVI_HEALTHY_MIN:
        return "low"
    if ndvi >= NDVI_AT_RISK_MIN:
        return "medium"
    return "high"


class LSTMForecaster:
    """
    Forecast NDVI 6 months ahead using sklearn MLPRegressor.

    Class name kept as ``LSTMForecaster`` for backward compatibility with
    existing imports; implementation is fully scikit-learn based.
    """

    def __init__(
        self,
        sequence_length: int = SEQUENCE_LENGTH,
        forecast_horizon: int = FORECAST_HORIZON,
    ) -> None:
        self.sequence_length = sequence_length
        self.forecast_horizon = forecast_horizon
        self.model: Optional[MLPRegressor] = None
        self._is_fitted = False
        self._scaler = MinMaxScaler(feature_range=(0, 1))

    def _create_sequences(self, series: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Build (X, y) sliding windows: X = last N months, y = next H months."""
        X, y = [], []
        need = self.sequence_length + self.forecast_horizon
        for i in range(len(series) - need + 1):
            X.append(series[i : i + self.sequence_length])
            y.append(series[i + self.sequence_length : i + need])
        return np.array(X), np.array(y)

    def train(self, ndvi_series: pd.Series, epochs: int = 50, batch_size: int = 8) -> Dict:
        """
        Train MLPRegressor on historical NDVI windows.

        Args:
            ndvi_series: Historical monthly NDVI values.
            epochs: Passed as max_iter for MLPRegressor.
            batch_size: Unused; kept for API compatibility.

        Returns:
            dict: Training metrics.
        """
        values = ndvi_series.values.astype(float).reshape(-1, 1)
        if len(values) < self.sequence_length + self.forecast_horizon:
            pad_len = self.sequence_length + self.forecast_horizon - len(values) + 1
            pad_val = float(values.mean()) if len(values) else 0.45
            values = np.concatenate([np.full((pad_len, 1), pad_val), values])

        scaled = self._scaler.fit_transform(values).flatten()
        X, y = self._create_sequences(scaled)

        if len(X) == 0:
            raise ValueError("Insufficient data to create training sequences")

        self.model = MLPRegressor(
            hidden_layer_sizes=(64, 32),
            activation="relu",
            solver="adam",
            max_iter=max(epochs, 100),
            random_state=42,
            early_stopping=True,
            validation_fraction=0.15,
            n_iter_no_change=15,
        )
        self.model.fit(X, y)

        train_pred = self.model.predict(X)
        mse = float(np.mean((train_pred - y) ** 2))

        self._is_fitted = True
        metrics = {
            "model_type": "MLPRegressor",
            "final_loss": round(mse, 6),
            "final_mae": round(float(np.mean(np.abs(train_pred - y))), 6),
            "n_sequences": len(X),
            "epochs": epochs,
        }
        logger.info("MLP forecaster training complete: mse=%.6f", metrics["final_loss"])
        return metrics

    def forecast(self, ndvi_series: pd.Series) -> Dict:
        """
        Forecast NDVI for the next 6 months with ±0.05 confidence bands.

        Args:
            ndvi_series: Recent NDVI history (12+ months recommended).

        Returns:
            dict: predictions, trend, degradation_risk, forecast_months.
        """
        if not self._is_fitted:
            self.load()

        values = ndvi_series.values.astype(float).reshape(-1, 1)
        if len(values) < self.sequence_length:
            pad_len = self.sequence_length - len(values)
            pad_val = float(values.mean()) if len(values) else 0.45
            values = np.concatenate([np.full((pad_len, 1), pad_val), values])

        recent = values[-self.sequence_length :]
        self._scaler.fit(values)
        scaled_recent = self._scaler.transform(recent).flatten()

        if self.model is not None:
            pred_scaled = self.model.predict(scaled_recent.reshape(1, -1))[0]
            pred_2d = pred_scaled.reshape(-1, 1)
            predictions = self._scaler.inverse_transform(pred_2d).flatten()
        else:
            predictions = self._fallback_forecast(recent.flatten())

        predictions = np.clip(predictions, 0.15, 0.80)

        dates = pd.date_range(
            start=pd.Timestamp.now().replace(day=1) + pd.DateOffset(months=1),
            periods=self.forecast_horizon,
            freq="MS",
        )

        recent_flat = recent.flatten()
        prediction_rows: List[dict] = []
        for d, v in zip(dates, predictions):
            v = float(v)
            label = _classify_ndvi(v)
            prediction_rows.append({
                "date": d.strftime("%Y-%m-%d"),
                "ndvi": round(v, 4),
                "lower_bound": round(max(0.1, v - CONFIDENCE_MARGIN), 4),
                "upper_bound": round(min(0.8, v + CONFIDENCE_MARGIN), 4),
                "risk_level": _risk_level(v),
                "label": label,
                "land_status": label.lower().replace(" ", "_"),
            })

        trend = "declining" if predictions[-1] < recent_flat[-1] - 0.02 else (
            "improving" if predictions[-1] > recent_flat[-1] + 0.02 else "stable"
        )

        return {
            "forecast_months": self.forecast_horizon,
            "predictions": prediction_rows,
            "trend": trend,
            "degradation_risk": float(1 - np.clip(predictions.mean(), 0, 1)),
            "model_type": "MLPRegressor" if self.model is not None else "LinearRegression",
        }

    def _fallback_forecast(self, recent: np.ndarray) -> np.ndarray:
        """Linear regression extrapolation when MLP is unavailable."""
        x = np.arange(len(recent)).reshape(-1, 1)
        y = recent.reshape(-1, 1)
        reg = LinearRegression()
        reg.fit(x, y)
        future_x = np.arange(len(recent), len(recent) + self.forecast_horizon).reshape(-1, 1)
        return reg.predict(future_x).flatten()

    def save(self, filename: str = "sklearn_forecaster.pkl") -> Path:
        """Persist MLP model and scaler to disk."""
        if self.model is None:
            raise RuntimeError("No model to save — train first")

        path = MODELS_DIR / filename
        joblib.dump(
            {
                "model": self.model,
                "scaler": self._scaler,
                "sequence_length": self.sequence_length,
                "forecast_horizon": self.forecast_horizon,
            },
            path,
        )
        logger.info("Saved sklearn forecaster to %s", path)
        return path

    def load(self, filename: str = "sklearn_forecaster.pkl") -> None:
        """Load saved model or train on sample NDVI data."""
        path = MODELS_DIR / filename

        if path.exists():
            try:
                bundle = joblib.load(path)
                self.model = bundle["model"]
                self._scaler = bundle["scaler"]
                self.sequence_length = bundle.get("sequence_length", SEQUENCE_LENGTH)
                self.forecast_horizon = bundle.get("forecast_horizon", FORECAST_HORIZON)
                self._is_fitted = True
                logger.info("Loaded sklearn forecaster from %s", path)
                return
            except Exception as exc:
                logger.warning("Failed to load forecaster bundle: %s", exc)

        logger.info("Training forecaster on sample NDVI data (sklearn)...")
        self._train_on_samples()

    def _train_on_samples(self) -> None:
        """Train on bundled sample NDVI time series."""
        samples_path = PROJECT_ROOT / "data" / "samples" / "ndvi_timeseries.csv"
        if samples_path.exists():
            df = pd.read_csv(samples_path)
            series = df.groupby("date")["ndvi"].mean().sort_index()
        else:
            rng = np.random.default_rng(42)
            series = pd.Series(rng.uniform(0.35, 0.65, 36))

        self.train(series, epochs=150)
        try:
            self.save()
        except Exception as exc:
            logger.warning("Could not save forecaster: %s", exc)


# Alias for clearer imports in new code
NDVIForecaster = LSTMForecaster
