"""
Production-grade classification training with CV, risk_score ablation, and artifacts.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from src.evaluation.metrics import build_comparison_dataframe, cross_validate_model, evaluate_classifier
from src.evaluation.visualization import (
    plot_confusion_matrix,
    plot_feature_importance,
    plot_model_comparison,
)
from src.training.feature_builder import build_xy, get_training_feature_columns

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = PROJECT_ROOT / "src" / "models" / "saved_models"
DOCS_DIR = PROJECT_ROOT / "docs"
PLOTS_DIR = DOCS_DIR / "plots"
METRICS_DIR = DOCS_DIR / "metrics"

RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_FOLDS = 5


def _model_registry() -> Dict[str, Any]:
    """Return sklearn estimators for comparison (unscaled tree models use raw X)."""
    return {
        "random_forest": RandomForestClassifier(
            n_estimators=200, max_depth=12, min_samples_leaf=3, random_state=RANDOM_STATE, n_jobs=-1
        ),
        "xgboost": XGBClassifier(
            n_estimators=150,
            learning_rate=0.08,
            max_depth=5,
            subsample=0.85,
            colsample_bytree=0.85,
            random_state=RANDOM_STATE,
            eval_metric="mlogloss",
        ),
        "gradient_boosting": GradientBoostingClassifier(
            n_estimators=120, learning_rate=0.08, max_depth=4, random_state=RANDOM_STATE
        ),
        "logistic_regression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE, multi_class="multinomial")),
        ]),
        "knn": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", KNeighborsClassifier(n_neighbors=7, weights="distance")),
        ]),
        "decision_tree": DecisionTreeClassifier(max_depth=8, min_samples_leaf=5, random_state=RANDOM_STATE),
    }


def _extract_importance(model, feature_names: List[str]) -> Optional[np.ndarray]:
    """Get feature importances from tree-based models or pipeline inner estimator."""
    est = model
    if isinstance(model, Pipeline):
        est = model.named_steps.get("clf", model.steps[-1][1])

    if hasattr(est, "feature_importances_"):
        return np.asarray(est.feature_importances_)
    if hasattr(est, "coef_"):
        return np.mean(np.abs(est.coef_), axis=0)
    return None


def train_all(
    include_risk_score: bool = True,
    save_artifacts: bool = True,
) -> Tuple[Dict[str, Any], pd.DataFrame, List[str], LabelEncoder]:
    """
    Train and evaluate all classifiers; optionally persist best model.

    Args:
        include_risk_score: Include environmental risk_score in features.
        save_artifacts: Write pickles, plots, and CSV summaries.

    Returns:
        results dict, comparison DataFrame, feature_columns, label_encoder
    """
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    X, y, feature_cols, district_enc = build_xy(include_risk_score=include_risk_score)
    label_enc = LabelEncoder()
    y_enc = label_enc.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y_enc
    )

    results: Dict[str, Any] = {}
    fitted_models: Dict[str, Any] = {}

    for name, model in _model_registry().items():
        logger.info("Training %s (risk_score=%s)...", name, include_risk_score)
        model.fit(X_train, y_train)
        fitted_models[name] = model

        holdout = evaluate_classifier(model, X_test, y_test, label_enc)
        cv = cross_validate_model(model, X, y_enc, cv=CV_FOLDS, random_state=RANDOM_STATE)

        results[name] = {
            **holdout,
            **cv,
            "test_accuracy": holdout["accuracy"],
        }

        plot_confusion_matrix(
            y_test,
            model.predict(X_test),
            list(label_enc.classes_),
            f"{name.replace('_', ' ').title()} — {'with' if include_risk_score else 'without'} risk",
            f"cm_{name}_{'with' if include_risk_score else 'no'}_risk.png",
        )

        imp = _extract_importance(model, feature_cols)
        if imp is not None and name in ("random_forest", "xgboost", "gradient_boosting"):
            plot_feature_importance(
                imp,
                feature_cols,
                f"{name} Feature Importance",
                f"fi_{name}_{'with' if include_risk_score else 'no'}_risk.png",
            )

    comparison_df = build_comparison_dataframe(results)
    suffix = "with_risk" if include_risk_score else "no_risk"
    comparison_df.to_csv(METRICS_DIR / f"model_comparison_{suffix}.csv", index=False)

    with open(METRICS_DIR / f"evaluation_{suffix}.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=str)

    best_name = max(results, key=lambda k: results[k]["f1_weighted"])
    best_model = fitted_models[best_name]
    logger.info(
        "Best model (%s): acc=%.3f cv=%.3f±%.3f",
        best_name,
        results[best_name]["test_accuracy"],
        results[best_name]["cv_mean_accuracy"],
        results[best_name]["cv_std_accuracy"],
    )

    if save_artifacts and include_risk_score:
        joblib.dump(fitted_models["random_forest"], MODELS_DIR / "random_forest_classifier.pkl")
        joblib.dump(fitted_models["xgboost"], MODELS_DIR / "xgboost_classifier.pkl")
        joblib.dump(label_enc, MODELS_DIR / "label_encoder.pkl")
        joblib.dump(feature_cols, MODELS_DIR / "feature_columns.pkl")
        joblib.dump(district_enc, MODELS_DIR / "district_encoder.pkl")
        joblib.dump(best_model, MODELS_DIR / "best_classifier.pkl")
        joblib.dump(best_name, MODELS_DIR / "best_model_name.pkl")

        report_lines = [
            "ALDBMS Model Evaluation Report (leakage-free pipeline)",
            "=" * 55,
            f"Samples: {len(X)}",
            f"Features (no ndvi_category): {feature_cols}",
            f"Risk score included: {include_risk_score}",
            "",
        ]
        for name, res in results.items():
            report_lines.append(
                f"{name}: test_acc={res['test_accuracy']:.4f} "
                f"cv={res['cv_mean_accuracy']:.4f}±{res['cv_std_accuracy']:.4f}"
            )
        report_lines.append(f"\nBest model: {best_name}")
        (DOCS_DIR / "model_evaluation.txt").write_text("\n".join(report_lines), encoding="utf-8")

    return results, comparison_df, feature_cols, label_enc


def run_full_training_pipeline() -> Dict[str, Any]:
    """
    Train with and without risk_score; save comparison plot and primary artifacts.

    Returns:
        dict: Summary of both ablation runs.
    """
    logger.info("=== Training WITH risk_score ===")
    with_risk, cmp_with, feats_with, _ = train_all(include_risk_score=True, save_artifacts=True)

    logger.info("=== Training WITHOUT risk_score (ablation) ===")
    without_risk, cmp_without, _, _ = train_all(include_risk_score=False, save_artifacts=False)

    combined = pd.concat([
        cmp_with.assign(variant="with_risk_score"),
        cmp_without.assign(variant="without_risk_score"),
    ], ignore_index=True)
    combined.to_csv(METRICS_DIR / "model_comparison_ablation.csv", index=False)
    plot_model_comparison(cmp_with, "model_comparison_with_risk.png")

    ablation = {
        "with_risk_score": with_risk,
        "without_risk_score": without_risk,
        "feature_columns_production": feats_with,
    }
    with open(METRICS_DIR / "training_summary.json", "w", encoding="utf-8") as f:
        json.dump(ablation, f, indent=2, default=str)

    return ablation
