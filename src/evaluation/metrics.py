"""
Evaluation metrics, cross-validation, and comparison tables.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import LabelEncoder, label_binarize

logger = logging.getLogger(__name__)


def evaluate_classifier(
    model,
    X_test: pd.DataFrame,
    y_test: np.ndarray,
    label_enc: LabelEncoder,
) -> Dict[str, Any]:
    """Compute hold-out metrics for a fitted classifier."""
    y_pred = model.predict(X_test)
    metrics: Dict[str, Any] = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "f1_weighted": float(f1_score(y_test, y_pred, average="weighted")),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(
            y_test, y_pred, target_names=label_enc.classes_, output_dict=True
        ),
    }

    try:
        if hasattr(model, "predict_proba"):
            y_proba = model.predict_proba(X_test)
            n_classes = len(label_enc.classes_)
            y_bin = label_binarize(y_test, classes=list(range(n_classes)))
            if n_classes > 2:
                metrics["roc_auc_ovr"] = float(
                    roc_auc_score(y_bin, y_proba, multi_class="ovr", average="weighted")
                )
            else:
                metrics["roc_auc"] = float(roc_auc_score(y_test, y_proba[:, 1]))
    except Exception as exc:
        logger.debug("ROC-AUC skipped: %s", exc)

    return metrics


def cross_validate_model(
    model,
    X: pd.DataFrame,
    y: np.ndarray,
    cv: int = 5,
    random_state: int = 42,
) -> Dict[str, float]:
    """
    Run stratified cross-validation and return mean/std accuracy.

    Args:
        model: Unfitted sklearn estimator (cloned internally per fold).
        X: Feature matrix.
        y: Encoded labels.
        cv: Number of folds.
        random_state: Seed for CV splitter.

    Returns:
        dict: mean_accuracy, std_accuracy, scores list.
    """
    scores = cross_val_score(
        clone(model),
        X,
        y,
        cv=cv,
        scoring="accuracy",
        n_jobs=-1,
    )
    return {
        "cv_mean_accuracy": float(scores.mean()),
        "cv_std_accuracy": float(scores.std()),
        "cv_scores": scores.tolist(),
    }


def build_comparison_dataframe(results: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
    """Build model comparison table from evaluation results."""
    rows = []
    for name, res in results.items():
        rows.append({
            "model": name,
            "test_accuracy": res.get("test_accuracy"),
            "f1_weighted": res.get("f1_weighted"),
            "cv_mean_accuracy": res.get("cv_mean_accuracy"),
            "cv_std_accuracy": res.get("cv_std_accuracy"),
            "roc_auc": res.get("roc_auc_ovr") or res.get("roc_auc"),
        })
    return pd.DataFrame(rows)
