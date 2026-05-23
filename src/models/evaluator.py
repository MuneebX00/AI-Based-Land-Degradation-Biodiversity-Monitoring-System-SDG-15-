"""Model evaluation metrics and report generation."""

import logging
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    roc_auc_score,
)

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"


class ModelEvaluator:
    """
    Evaluate classification and forecasting models.

    Computes accuracy, F1, confusion matrix, ROC-AUC for classifiers
    and RMSE, MAE, MAPE for forecasters.
    """

    def evaluate_classification(
        self,
        y_true: List[str],
        y_pred: List[str],
        labels: Optional[List[str]] = None,
    ) -> Dict:
        """
        Evaluate classification model performance.

        Args:
            y_true: True labels.
            y_pred: Predicted labels.
            labels: Optional label ordering.

        Returns:
            dict: Classification metrics and report.
        """
        labels = labels or sorted(set(y_true) | set(y_pred))

        accuracy = accuracy_score(y_true, y_pred)
        f1_weighted = f1_score(y_true, y_pred, average="weighted", labels=labels, zero_division=0)
        f1_macro = f1_score(y_true, y_pred, average="macro", labels=labels, zero_division=0)
        cm = confusion_matrix(y_true, y_pred, labels=labels)
        report = classification_report(y_true, y_pred, labels=labels, zero_division=0)

        result = {
            "accuracy": round(accuracy, 4),
            "f1_weighted": round(f1_weighted, 4),
            "f1_macro": round(f1_macro, 4),
            "confusion_matrix": cm.tolist(),
            "labels": labels,
            "classification_report": report,
        }

        try:
            from sklearn.preprocessing import LabelEncoder
            le = LabelEncoder()
            le.fit(labels)
            y_true_enc = le.transform(y_true)
            y_pred_enc = le.transform(y_pred)
            if len(labels) == 2:
                result["roc_auc"] = round(float(roc_auc_score(y_true_enc, y_pred_enc)), 4)
        except Exception:
            pass

        logger.info("Classification accuracy=%.4f, f1_weighted=%.4f", accuracy, f1_weighted)
        return result

    def evaluate_forecast(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
    ) -> Dict:
        """
        Evaluate forecasting model performance.

        Args:
            y_true: Actual values.
            y_pred: Predicted values.

        Returns:
            dict: RMSE, MAE, MAPE metrics.
        """
        rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
        mae = float(mean_absolute_error(y_true, y_pred))
        mape = float(np.mean(np.abs((y_true - y_pred) / np.clip(y_true, 1e-8, None))) * 100)

        result = {
            "rmse": round(rmse, 6),
            "mae": round(mae, 6),
            "mape": round(mape, 4),
            "n_samples": len(y_true),
        }
        logger.info("Forecast RMSE=%.6f, MAE=%.6f, MAPE=%.2f%%", rmse, mae, mape)
        return result

    def save_report(self, report: Dict, filename: str) -> Path:
        """
        Save evaluation report to docs directory.

        Args:
            report: Evaluation metrics dict.
            filename: Output filename.

        Returns:
            Path: Saved report path.
        """
        DOCS_DIR.mkdir(parents=True, exist_ok=True)
        path = DOCS_DIR / filename

        lines = ["# Model Evaluation Report\n"]
        for key, value in report.items():
            if key == "classification_report":
                lines.append("## Classification Report\n```\n" + str(value) + "\n```\n")
            elif key == "confusion_matrix":
                lines.append(f"## Confusion Matrix\n{value}\n")
            else:
                lines.append(f"- **{key}**: {value}")

        path.write_text("\n".join(lines), encoding="utf-8")
        logger.info("Saved evaluation report to %s", path)
        return path
