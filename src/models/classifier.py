"""Land status classifier using Random Forest and XGBoost."""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, cross_val_score, train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = Path(__file__).resolve().parent / "saved_models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

LABEL_MAP = {0: "healthy", 1: "at_risk", 2: "degraded"}
REVERSE_LABEL_MAP = {v: k for k, v in LABEL_MAP.items()}

FEATURE_COLS = [
    "ndvi_value", "ndvi_mean", "ndvi_std", "ndvi_trend",
    "seasonal_variation", "volatility_index", "drought_index",
    "soil_moisture_index", "avg_temperature", "avg_rainfall", "avg_humidity",
    "rainfall_mean", "temperature_mean", "humidity_mean",
    "ndvi_district_mean", "ndvi_district_std", "ndvi_min", "ndvi_max",
    "ndvi_latest", "ndvi_change_3m", "risk_score",
]


class LandClassifier:
    """
    Classify land into Healthy / At Risk / Degraded using ensemble ML.

    Supports Random Forest and XGBoost with GridSearchCV tuning.
    """

    def __init__(self, model_type: str = "random_forest"):
        """
        Initialize LandClassifier.

        Args:
            model_type: 'random_forest' or 'xgboost'.
        """
        self.model_type = model_type
        self.model = None
        self.label_encoder = LabelEncoder()
        self.feature_columns: List[str] = []
        self._is_fitted = False

    def _get_model(self):
        """Return sklearn-compatible classifier instance."""
        if self.model_type == "xgboost":
            return XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                use_label_encoder=False,
                eval_metric="mlogloss",
            )
        return RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)

    def _select_features(self, df: pd.DataFrame, for_training: bool = False) -> pd.DataFrame:
        """
        Select available feature columns from DataFrame.

        Args:
            df: Input DataFrame.
            for_training: If True, detect and store feature columns from data.

        Returns:
            pd.DataFrame: Feature subset aligned to model expectations.
        """
        if for_training or not self.feature_columns:
            available = [c for c in FEATURE_COLS if c in df.columns]
            if not available:
                numeric = df.select_dtypes(include=[np.number]).columns.tolist()
                available = [
                    c for c in numeric
                    if c not in ("id",) and "status" not in c and c != "land_status"
                ]
            self.feature_columns = available

        return df.reindex(columns=self.feature_columns, fill_value=0).fillna(0)

    def train(
        self,
        df: pd.DataFrame,
        label_col: str = "land_status",
        tune: bool = True,
    ) -> Dict:
        """
        Train classifier on labeled dataset.

        Args:
            df: Training DataFrame with features and labels.
            label_col: Target column name.
            tune: Whether to run GridSearchCV hyperparameter tuning.

        Returns:
            dict: Training metrics and best parameters.
        """
        X = self._select_features(df)
        y = self.label_encoder.fit_transform(df[label_col])

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        if tune and self.model_type == "random_forest":
            param_grid = {
                "n_estimators": [50, 100, 200],
                "max_depth": [5, 10, None],
                "min_samples_split": [2, 5],
            }
            base_model = RandomForestClassifier(random_state=42, n_jobs=-1)
            grid = GridSearchCV(base_model, param_grid, cv=3, scoring="f1_weighted", n_jobs=-1)
            grid.fit(X_train, y_train)
            self.model = grid.best_estimator_
            best_params = grid.best_params_
        elif tune and self.model_type == "xgboost":
            param_grid = {
                "n_estimators": [50, 100],
                "max_depth": [4, 6, 8],
                "learning_rate": [0.05, 0.1],
            }
            base_model = XGBClassifier(random_state=42, use_label_encoder=False, eval_metric="mlogloss")
            grid = GridSearchCV(base_model, param_grid, cv=3, scoring="f1_weighted", n_jobs=-1)
            grid.fit(X_train, y_train)
            self.model = grid.best_estimator_
            best_params = grid.best_params_
        else:
            self.model = self._get_model()
            self.model.fit(X_train, y_train)
            best_params = {}

        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test)
        cv_scores = cross_val_score(self.model, X, y, cv=5, scoring="f1_weighted")

        self._is_fitted = True
        metrics = {
            "train_accuracy": round(train_score, 4),
            "test_accuracy": round(test_score, 4),
            "cv_f1_mean": round(cv_scores.mean(), 4),
            "cv_f1_std": round(cv_scores.std(), 4),
            "best_params": best_params,
            "n_features": len(self.feature_columns),
            "n_samples": len(df),
        }
        logger.info("Training complete: test_accuracy=%.4f, cv_f1=%.4f", test_score, cv_scores.mean())
        return metrics

    def predict(self, df: pd.DataFrame) -> List[Dict]:
        """
        Predict land status for input features.

        Args:
            df: Feature DataFrame (one or more rows).

        Returns:
            list: Predictions with status, confidence, and probabilities.
        """
        if not self._is_fitted:
            self.load()

        X = df.copy()
        if self.feature_columns:
            for col in self.feature_columns:
                if col not in X.columns:
                    X[col] = 0.0
            X = X[self.feature_columns]
        else:
            X = self._select_features(df)
        if self.feature_columns:
            X = X.reindex(columns=self.feature_columns, fill_value=0)
        predictions = self.model.predict(X)
        probas = self.model.predict_proba(X)

        results = []
        for i, (pred, proba) in enumerate(zip(predictions, probas)):
            status = self.label_encoder.inverse_transform([pred])[0]
            results.append({
                "land_status": status,
                "confidence": float(proba.max()),
                "probabilities": {
                    self.label_encoder.inverse_transform([j])[0]: float(p)
                    for j, p in enumerate(proba)
                },
            })
        return results

    def save(self, filename: Optional[str] = None) -> Path:
        """
        Save trained model to disk.

        Args:
            filename: Optional custom filename.

        Returns:
            Path: Saved model path.
        """
        if not self._is_fitted:
            raise RuntimeError("Model not trained. Call train() first.")

        fname = filename or f"land_classifier_{self.model_type}.pkl"
        path = MODELS_DIR / fname
        joblib.dump(
            {
                "model": self.model,
                "label_encoder": self.label_encoder,
                "feature_columns": self.feature_columns,
                "model_type": self.model_type,
            },
            path,
        )
        logger.info("Saved classifier to %s", path)
        return path

    def load(self, filename: Optional[str] = None) -> None:
        """
        Load trained model from disk.

        Prefers scripts/train_models.py artifacts:
        random_forest_classifier.pkl, feature_columns.pkl, label_encoder.pkl

        Args:
            filename: Optional custom filename.
        """
        if filename:
            path = MODELS_DIR / filename
            if path.exists():
                data = joblib.load(path)
                if isinstance(data, dict):
                    self.model = data["model"]
                    self.label_encoder = data["label_encoder"]
                    self.feature_columns = data["feature_columns"]
                else:
                    self.model = data
                self._is_fitted = True
                return

        rf_path = MODELS_DIR / "random_forest_classifier.pkl"
        feat_path = MODELS_DIR / "feature_columns.pkl"
        label_path = MODELS_DIR / "label_encoder.pkl"
        best_path = MODELS_DIR / "best_classifier.pkl"

        if self.model_type == "xgboost" and (MODELS_DIR / "xgboost_classifier.pkl").exists():
            self.model = joblib.load(MODELS_DIR / "xgboost_classifier.pkl")
        elif best_path.exists():
            self.model = joblib.load(best_path)
        elif rf_path.exists():
            self.model = joblib.load(rf_path)
        else:
            legacy = MODELS_DIR / f"land_classifier_{self.model_type}.pkl"
            if legacy.exists():
                data = joblib.load(legacy)
                self.model = data["model"]
                self.label_encoder = data.get("label_encoder", self.label_encoder)
                self.feature_columns = data.get("feature_columns", [])
                self._is_fitted = True
                logger.info("Loaded legacy classifier from %s", legacy)
                return
            logger.warning("No saved model found; training on sample data")
            self._train_on_samples()
            return

        if label_path.exists():
            self.label_encoder = joblib.load(label_path)
        if feat_path.exists():
            self.feature_columns = joblib.load(feat_path)
        self._is_fitted = True
        logger.info("Loaded classifier (%s) from saved_models/", self.model_type)

    def _train_on_samples(self) -> None:
        """Train classifier on sample data if no saved model exists."""
        samples_path = PROJECT_ROOT / "data" / "samples" / "training_features.csv"
        if samples_path.exists():
            df = pd.read_csv(samples_path)
        else:
            from scripts.download_sample_data import generate_training_features
            df = generate_training_features()

        if "land_status" not in df.columns:
            raise ValueError("Training data must contain 'land_status' column")

        self.train(df, tune=False)
        self.save()
