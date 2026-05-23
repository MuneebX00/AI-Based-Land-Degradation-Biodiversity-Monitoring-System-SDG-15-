"""
Save evaluation plots and feature importance charts to docs/plots/.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import ConfusionMatrixDisplay

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PLOTS_DIR = PROJECT_ROOT / "docs" / "plots"
METRICS_DIR = PROJECT_ROOT / "docs" / "metrics"


def _ensure_dirs() -> None:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)


def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: List[str],
    title: str,
    filename: str,
) -> Path:
    """Save confusion matrix heatmap."""
    _ensure_dirs()
    fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay.from_predictions(
        y_true, y_pred, display_labels=class_names, ax=ax, cmap="Blues"
    )
    ax.set_title(title)
    path = PLOTS_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    logger.info("Saved confusion matrix: %s", path)
    return path


def plot_feature_importance(
    importances: np.ndarray,
    feature_names: List[str],
    title: str,
    filename: str,
    top_n: int = 15,
) -> Optional[Path]:
    """Save horizontal bar chart of feature importances."""
    if importances is None or len(importances) == 0:
        return None

    _ensure_dirs()
    order = np.argsort(importances)[::-1][:top_n]
    names = [feature_names[i] for i in order]
    values = importances[order]

    fig, ax = plt.subplots(figsize=(8, max(4, len(names) * 0.35)))
    sns.barplot(x=values, y=names, ax=ax, palette="viridis")
    ax.set_title(title)
    ax.set_xlabel("Importance")
    path = PLOTS_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    logger.info("Saved feature importance: %s", path)
    return path


def plot_model_comparison(comparison_df: pd.DataFrame, filename: str = "model_comparison.png") -> Path:
    """Bar chart comparing test accuracy across models."""
    _ensure_dirs()
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(comparison_df))
    width = 0.35
    ax.bar(x - width / 2, comparison_df["test_accuracy"], width, label="Test Accuracy")
    if "cv_mean_accuracy" in comparison_df.columns:
        ax.bar(x + width / 2, comparison_df["cv_mean_accuracy"], width, label="CV Mean Accuracy")
    ax.set_xticks(x)
    ax.set_xticklabels(comparison_df["model"], rotation=25, ha="right")
    ax.set_ylim(0.5, 1.0)
    ax.set_ylabel("Accuracy")
    ax.set_title("Model Comparison — With vs Without Risk Score")
    ax.legend()
    path = PLOTS_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path
