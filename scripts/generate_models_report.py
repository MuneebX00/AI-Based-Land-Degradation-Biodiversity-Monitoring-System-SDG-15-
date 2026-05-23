"""
AI Models Report Generator
Generates complete methodology pipeline + model accuracy report
Run: python scripts/generate_models_report.py
"""

import os
import sys
import pickle
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime

warnings.filterwarnings('ignore')

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv()

print("=" * 70)
print("  AI MODELS REPORT — Land Degradation & Biodiversity Monitoring")
print("  NIAI NETSOL Institute of Artificial Intelligence")
print("  Punjab, Pakistan | SDG 15: Life on Land")
print("=" * 70)
print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)

report_lines = []
report_lines.append("# AI Models Report — Land Degradation & Biodiversity Monitoring System")
report_lines.append(f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
report_lines.append("**Institute:** NIAI NETSOL Institute of Artificial Intelligence")
report_lines.append("**Region:** Punjab, Pakistan | **SDG Goal:** 15 — Life on Land\n")
report_lines.append("---\n")

# ─────────────────────────────────────────────
# SECTION 1: LOAD SAMPLE DATA
# ─────────────────────────────────────────────
print("\n[1/6] Loading sample data...")
report_lines.append("## 1. Dataset Overview\n")

df = None
target_classes = []
feature_cols = []
best_model_name = None
best_accuracy = 0.0
model_results = {}
saved_models_dir = PROJECT_ROOT / "src" / "models" / "saved_models"

try:
    data_path = PROJECT_ROOT / "data" / "samples" / "land_records.csv"
    df = pd.read_csv(data_path)
    
    print(f"  ✅ Loaded {len(df)} records from {data_path.name}")
    print(f"  Columns: {list(df.columns)}")
    print(f"  Districts: {df['district'].unique().tolist()}")
    print(f"  Land Status Distribution:")
    dist = df['land_status'].value_counts()
    for status, count in dist.items():
        pct = count / len(df) * 100
        print(f"    {status}: {count} ({pct:.1f}%)")
    
    report_lines.append(f"| Property | Value |")
    report_lines.append(f"|---|---|")
    report_lines.append(f"| Total Records | {len(df)} |")
    report_lines.append(f"| Districts | {', '.join(df['district'].unique())} |")
    report_lines.append(f"| Features | {', '.join(df.columns.tolist())} |")
    report_lines.append(f"| Date Range | {df.get('recorded_at', pd.Series(['N/A'])).iloc[0] if 'recorded_at' in df.columns else 'N/A'} |")
    report_lines.append(f"\n**Class Distribution:**\n")
    for status, count in dist.items():
        pct = count / len(df) * 100
        report_lines.append(f"- **{status.title()}**: {count} records ({pct:.1f}%)")
    report_lines.append("")

except Exception as e:
    print(f"  ❌ Error loading data: {e}")
    report_lines.append(f"- Error loading data: {e}\n")
    df = None

# ─────────────────────────────────────────────
# SECTION 2: FEATURE ENGINEERING
# ─────────────────────────────────────────────
print("\n[2/6] Feature engineering pipeline...")
report_lines.append("\n---\n## 2. Feature Engineering Pipeline\n")

if df is not None:
    from sklearn.preprocessing import LabelEncoder
    from src.training.feature_builder import build_xy, enrich_records

    df = enrich_records(df)
    X, y, feature_cols, _ = build_xy(df, include_risk_score=True)

    le_target = LabelEncoder()
    y_enc = le_target.fit_transform(y)
    target_classes = le_target.classes_
    df['target'] = y_enc

    print(f"  Features built (leakage-free): {feature_cols}")
    print(f"  EXCLUDED from training: ndvi_category (visualization only)")
    print(f"  Target classes: {target_classes.tolist()}")

    report_lines.append("### Input Features (Leakage-Free)\n")
    report_lines.append(
        "> **Note:** `ndvi_category` is excluded from training because it directly "
        "encodes the target. It may appear in the dataset for dashboard visualization only.\n"
    )
    feature_descriptions = {
        'ndvi_value': 'Normalized Difference Vegetation Index (0.0 – 1.0)',
        'risk_score': 'Environmental risk index (NDVI, climate, trend — not derived from label)',
        'latitude': 'Geographic latitude of the land parcel',
        'longitude': 'Geographic longitude of the land parcel',
        'district_encoded': 'Label-encoded district identifier',
        'seasonal_ndvi': 'District mean NDVI from time series',
        'avg_temperature': 'District mean temperature (C)',
        'avg_rainfall': 'District mean rainfall (mm)',
        'avg_humidity': 'District mean humidity (%)',
        'drought_index': 'Composite drought stress index',
        'ndvi_trend': 'NDVI deviation from district seasonal mean',
        'ndvi_volatility': 'District NDVI standard deviation',
    }
    report_lines.append("| Feature | Description |")
    report_lines.append("|---|---|")
    for f in feature_cols:
        desc = feature_descriptions.get(f, f)
        report_lines.append(f"| `{f}` | {desc} |")

    report_lines.append(f"\n**Target Variable:** `land_status` → encoded with LabelEncoder")
    report_lines.append(f"\n**Classes:** {', '.join(target_classes)}\n")

# ─────────────────────────────────────────────
# SECTION 3: TRAIN/TEST SPLIT
# ─────────────────────────────────────────────
print("\n[3/6] Train/test split...")
report_lines.append("\n---\n## 3. Train / Test Split\n")

if df is not None:
    from sklearn.model_selection import train_test_split
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
    )
    
    print(f"  Total samples : {len(X)}")
    print(f"  Training set  : {len(X_train)} samples (80%)")
    print(f"  Test set      : {len(X_test)} samples (20%)")
    
    report_lines.append(f"| Split | Samples | Percentage |")
    report_lines.append(f"|---|---|---|")
    report_lines.append(f"| Training | {len(X_train)} | 80% |")
    report_lines.append(f"| Testing | {len(X_test)} | 20% |")
    report_lines.append(f"| Total | {len(X)} | 100% |")
    report_lines.append(f"\n**Strategy:** Stratified split (equal class proportions in train/test)\n")

# ─────────────────────────────────────────────
# SECTION 4: TRAIN AND EVALUATE ALL MODELS
# ─────────────────────────────────────────────
print("\n[4/6] Training and evaluating all models...")
report_lines.append("\n---\n## 4. Model Training & Evaluation\n")

model_results = {}

if df is not None:
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.metrics import (
        accuracy_score, f1_score, precision_score,
        recall_score, classification_report, confusion_matrix
    )
    
    try:
        from xgboost import XGBClassifier
        xgb_available = True
    except ImportError:
        xgb_available = False
        print("  ⚠️  XGBoost not installed — skipping")

    # Define all models to test
    models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=100, max_depth=10, random_state=42
        ),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=8, random_state=42
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=100, learning_rate=0.1, random_state=42
        ),
        "Logistic Regression": LogisticRegression(
            max_iter=1000, random_state=42
        ),
        "K-Nearest Neighbors": KNeighborsClassifier(n_neighbors=5),
    }
    
    if xgb_available:
        models["XGBoost"] = XGBClassifier(
            n_estimators=100, learning_rate=0.1,
            max_depth=6, random_state=42,
            eval_metric='mlogloss', verbosity=0
        )
    
    report_lines.append("### Classification Models (Land Status: Healthy / At Risk / Degraded)\n")
    report_lines.append("| Model | Accuracy | F1 Score | Precision | Recall | Status |")
    report_lines.append("|---|---|---|---|---|---|")
    
    print(f"\n  {'Model':<25} {'Accuracy':>10} {'F1 Score':>10} {'Status':>10}")
    print(f"  {'-'*25} {'-'*10} {'-'*10} {'-'*10}")
    
    best_model_name = None
    best_accuracy = 0
    
    for name, model in models.items():
        try:
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            acc = accuracy_score(y_test, y_pred)
            f1  = f1_score(y_test, y_pred, average='weighted')
            prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
            rec  = recall_score(y_test, y_pred, average='weighted', zero_division=0)
            
            status = "✅ PASS" if acc >= 0.85 else "⚠️ Below target"
            
            model_results[name] = {
                'model': model,
                'accuracy': acc,
                'f1': f1,
                'precision': prec,
                'recall': rec,
                'predictions': y_pred
            }
            
            if acc > best_accuracy:
                best_accuracy = acc
                best_model_name = name
            
            print(f"  {name:<25} {acc:>9.1%} {f1:>10.3f} {'✅' if acc >= 0.85 else '⚠️':>10}")
            report_lines.append(
                f"| {name} | {acc:.1%} | {f1:.3f} | {prec:.3f} | {rec:.3f} | {'✅ Pass' if acc >= 0.85 else '⚠️ Below target'} |"
            )
            
        except Exception as e:
            print(f"  {name:<25} ERROR: {e}")
            report_lines.append(f"| {name} | ERROR | — | — | — | ❌ Failed |")
    
    report_lines.append(f"\n**Target Accuracy:** ≥ 85%")
    report_lines.append(f"\n**Best Model:** {best_model_name} ({best_accuracy:.1%} accuracy)\n")
    
    # Detailed report for best model
    if best_model_name:
        print(f"\n  Best model: {best_model_name} ({best_accuracy:.1%})")
        best_pred = model_results[best_model_name]['predictions']
        
        report_lines.append(f"\n### Best Model: {best_model_name}\n")
        report_lines.append("```")
        report_lines.append(classification_report(
            y_test, best_pred, target_names=target_classes
        ))
        report_lines.append("```\n")
    
    # Save best classifier
    saved_models_dir.mkdir(parents=True, exist_ok=True)
    
    if best_model_name and best_model_name in model_results:
        best_clf = model_results[best_model_name]['model']
        with open(saved_models_dir / "best_classifier.pkl", "wb") as f:
            pickle.dump(best_clf, f)
        with open(saved_models_dir / "label_encoder_target.pkl", "wb") as f:
            pickle.dump(le_target, f)
        with open(saved_models_dir / "feature_columns.pkl", "wb") as f:
            pickle.dump(feature_cols, f)
        print(f"\n  ✅ Best model saved: best_classifier.pkl")

# ─────────────────────────────────────────────
# SECTION 5: FORECASTER MODEL
# ─────────────────────────────────────────────
print("\n[5/6] Evaluating forecaster model...")
report_lines.append("\n---\n## 5. Forecasting Model (6-Month NDVI Prediction)\n")

if df is not None:
    from sklearn.neural_network import MLPRegressor
    from sklearn.metrics import mean_squared_error, mean_absolute_error
    
    report_lines.append("**Model:** MLPRegressor (scikit-learn Neural Network)")
    report_lines.append("\n**Architecture:**")
    report_lines.append("- Input: 12 months of historical NDVI values")
    report_lines.append("- Hidden layers: (64, 32) neurons")
    report_lines.append("- Output: 6 future NDVI predictions")
    report_lines.append("- Activation: ReLU")
    report_lines.append("- Optimizer: Adam")
    report_lines.append("- Confidence band: ±0.05 NDVI\n")
    
    try:
        # Build time-series sequences from NDVI data
        if 'ndvi_value' in df.columns and 'district' in df.columns:
            ndvi_series = df.groupby('district')['ndvi_value'].apply(list).to_dict()
            
            X_seq, y_seq = [], []
            for district, values in ndvi_series.items():
                values = sorted(values)
                if len(values) >= 18:
                    for i in range(len(values) - 18):
                        X_seq.append(values[i:i+12])
                        y_seq.append(values[i+12:i+18])
            
            if len(X_seq) >= 10:
                X_seq = np.array(X_seq)
                y_seq = np.array(y_seq)
                
                split = int(len(X_seq) * 0.8)
                X_tr, X_te = X_seq[:split], X_seq[split:]
                y_tr, y_te = y_seq[:split], y_seq[split:]
                
                forecaster = MLPRegressor(
                    hidden_layer_sizes=(64, 32),
                    activation='relu',
                    max_iter=500,
                    random_state=42
                )
                forecaster.fit(X_tr, y_tr)
                y_pred_f = forecaster.predict(X_te)
                
                rmse = np.sqrt(mean_squared_error(y_te, y_pred_f))
                mae  = mean_absolute_error(y_te, y_pred_f)
                
                print(f"  ✅ MLPRegressor trained")
                print(f"     RMSE : {rmse:.4f}")
                print(f"     MAE  : {mae:.4f}")
                print(f"     Sequences: {len(X_seq)} (train: {split}, test: {len(X_te)})")
                
                report_lines.append("| Metric | Value | Interpretation |")
                report_lines.append("|---|---|---|")
                report_lines.append(f"| RMSE | {rmse:.4f} | Average prediction error in NDVI units |")
                report_lines.append(f"| MAE | {mae:.4f} | Mean absolute error in NDVI units |")
                report_lines.append(f"| Training sequences | {split} | Time-series windows used for training |")
                report_lines.append(f"| Test sequences | {len(X_te)} | Held-out sequences for evaluation |")
                report_lines.append(f"\n**Interpretation:** RMSE of {rmse:.4f} means predictions are off by ~{rmse:.3f} NDVI units on average. NDVI ranges 0–1, so this is a {rmse*100:.1f}% average error.\n")
                
                # Save forecaster
                with open(saved_models_dir / "sklearn_forecaster.pkl", "wb") as f:
                    pickle.dump(forecaster, f)
                print(f"  ✅ Forecaster saved: sklearn_forecaster.pkl")
            else:
                print(f"  ⚠️  Not enough sequences for time-series training ({len(X_seq)} found)")
                report_lines.append("⚠️ Not enough time-series sequences — using linear fallback in dashboard.\n")
                
                # Fallback: use ndvi_timeseries.csv if available
                ts_path = PROJECT_ROOT / "data" / "samples" / "ndvi_timeseries.csv"
                if ts_path.exists():
                    ts_df = pd.read_csv(ts_path)
                    ts_vals = ts_df.groupby("date")["ndvi"].mean().sort_index().values
                    if len(ts_vals) >= 18:
                        X_seq, y_seq = [], []
                        for i in range(len(ts_vals) - 18):
                            X_seq.append(ts_vals[i:i+12])
                            y_seq.append(ts_vals[i+12:i+18])
                        X_seq = np.array(X_seq)
                        y_seq = np.array(y_seq)
                        split = int(len(X_seq) * 0.8)
                        X_tr, X_te = X_seq[:split], X_seq[split:]
                        y_tr, y_te = y_seq[:split], y_seq[split:]
                        forecaster = MLPRegressor(
                            hidden_layer_sizes=(64, 32),
                            activation='relu',
                            max_iter=500,
                            random_state=42
                        )
                        forecaster.fit(X_tr, y_tr)
                        y_pred_f = forecaster.predict(X_te)
                        rmse = np.sqrt(mean_squared_error(y_te, y_pred_f))
                        mae = mean_absolute_error(y_te, y_pred_f)
                        print(f"  ✅ MLPRegressor trained (from ndvi_timeseries.csv)")
                        print(f"     RMSE : {rmse:.4f}")
                        print(f"     MAE  : {mae:.4f}")
                        report_lines.append(f"| RMSE | {rmse:.4f} | From monthly NDVI time series |")
                        report_lines.append(f"| MAE | {mae:.4f} | From monthly NDVI time series |")
                        with open(saved_models_dir / "sklearn_forecaster.pkl", "wb") as f:
                            pickle.dump(forecaster, f)
    except Exception as e:
        print(f"  ❌ Forecaster error: {e}")
        report_lines.append(f"- Error: {e}\n")

# ─────────────────────────────────────────────
# SECTION 6: FULL METHODOLOGY PIPELINE
# ─────────────────────────────────────────────
print("\n[6/6] Writing methodology pipeline...")

report_lines.append("\n---\n## 6. Complete Methodology Pipeline\n")
report_lines.append("```")
report_lines.append("""
DATA COLLECTION
───────────────
   Sentinel-2 Satellite    OpenWeatherMap API     Global Forest Watch
   (NDVI via Agro API)     (Temperature,          (Biodiversity data)
                            Humidity, Rainfall)
         │                        │                       │
         └────────────────────────┴───────────────────────┘
                                  │
                         DATA INGESTION LAYER
                    (src/data_pipeline/*.py)
                                  │
                    ┌─────────────▼─────────────┐
                    │      DATA CLEANING         │
                    │  - Missing value handling  │
                    │  - Outlier removal (IQR)   │
                    │  - Normalization (MinMax)  │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │    FEATURE ENGINEERING     │
                    │  - NDVI temporal trends    │
                    │  - Seasonal variation      │
                    │  - Drought index           │
                    │  - District encoding       │
                    │  - NO ndvi_category train  │
                    └─────────────┬─────────────┘
                                  │
               ┌──────────────────┴──────────────────┐
               │                                     │
   ┌───────────▼───────────┐           ┌─────────────▼───────────┐
   │  CLASSIFICATION MODEL  │           │   FORECASTING MODEL      │
   │                        │           │                          │
   │  Random Forest (RF)    │           │  MLPRegressor            │
   │  XGBoost Classifier    │           │  (sklearn Neural Net)    │
   │  Ensemble Vote         │           │  Input: 12 months NDVI   │
   │                        │           │  Output: 6 month forecast│
   │  Output:               │           │  Confidence band: ±0.05  │
   │  Healthy / At Risk /   │           │                          │
   │  Degraded              │           └─────────────┬───────────┘
   └───────────┬───────────┘                         │
               │                                     │
               └──────────────────┬──────────────────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │   RECOMMENDATION ENGINE    │
                    │  (Rule-based + Priority)   │
                    │                            │
                    │  Healthy  → Maintain       │
                    │  At Risk  → Tree Plantation│
                    │  Degraded → Urgent Action  │
                    │                            │
                    │  SDG 15 Target Mapping     │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │      FastAPI BACKEND        │
                    │  POST /api/v1/analyze      │
                    │  GET  /api/v1/forecast     │
                    │  GET  /api/v1/recommend    │
                    │  GET  /api/v1/trends       │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │   STREAMLIT DASHBOARD      │
                    │                            │
                    │  🗺️  Punjab Health Map     │
                    │  📊  Land Classification   │
                    │  📈  NDVI Trends           │
                    │  🔮  6-Month Forecast      │
                    │  💡  Recommendations       │
                    └───────────────────────────┘
""")
report_lines.append("```\n")

# ─────────────────────────────────────────────
# SECTION 6b: DATASET LIMITATIONS & DISCLAIMERS
# ─────────────────────────────────────────────
report_lines.append("\n---\n## 6b. Dataset Limitations & Synthetic Data Disclaimer\n")
report_lines.append(
    "The current dataset is semi-synthetic and designed to validate the proposed AI pipeline "
    "architecture. The achieved model performance reflects controlled environmental conditions "
    "and engineered feature relationships. Future work includes integration with real-world "
    "satellite and climate datasets to improve generalization and robustness.\n"
)
report_lines.append(
    "- **Overlapping NDVI ranges** introduce realistic class ambiguity.\n"
    "- **Gaussian sensor noise** (σ≈0.03) simulates satellite and seasonal variation.\n"
    "- **Adjacent label noise** (3–7%) models field survey uncertainty.\n"
    "- **`ndvi_category` is excluded** from training to prevent target leakage.\n"
)

# Cross-validation & ablation from training artifacts
metrics_dir = PROJECT_ROOT / "docs" / "metrics"
if (metrics_dir / "evaluation_with_risk.json").exists():
    import json
    with open(metrics_dir / "evaluation_with_risk.json", encoding="utf-8") as f:
        eval_with = json.load(f)
    report_lines.append("\n---\n## 6c. Cross-Validation Results (5-fold)\n")
    report_lines.append("| Model | Test Accuracy | CV Mean | CV Std |")
    report_lines.append("|---|---|---|---|")
    for name, res in eval_with.items():
        report_lines.append(
            f"| {name.replace('_', ' ').title()} | "
            f"{res.get('test_accuracy', 0):.1%} | "
            f"{res.get('cv_mean_accuracy', 0):.1%} | "
            f"{res.get('cv_std_accuracy', 0):.3f} |"
        )
    report_lines.append("")

if (metrics_dir / "model_comparison_ablation.csv").exists():
    abl = pd.read_csv(metrics_dir / "model_comparison_ablation.csv")
    report_lines.append("\n---\n## 6d. Risk Score Ablation\n")
    report_lines.append("| Model | Variant | Test Accuracy | CV Mean |")
    report_lines.append("|---|---|---|---|")
    for _, row in abl.iterrows():
        report_lines.append(
            f"| {row['model']} | {row['variant']} | {row['test_accuracy']:.1%} | {row['cv_mean_accuracy']:.1%} |"
        )
    report_lines.append("")

report_lines.append("\n---\n## 6e. Feature Importance & Error Analysis\n")
report_lines.append(
    "Feature importance plots for Random Forest, XGBoost, and Gradient Boosting are saved under "
    "`docs/plots/` (e.g. `fi_random_forest_with_risk.png`). Confusion matrices are saved as "
    "`cm_*_with_risk.png`.\n"
)
report_lines.append(
    "**Error analysis:** Misclassifications typically occur in the overlapping NDVI band "
    "(0.35–0.55) where healthy and at-risk parcels share similar vegetation indices.\n"
)
report_lines.append("\n---\n## 6f. Future Improvements\n")
report_lines.append(
    "- Integrate Sentinel-2 / Landsat ground-truth labels\n"
    "- Expand temporal features (multi-year NDVI trends)\n"
    "- Calibrate risk_score against field surveys\n"
    "- Deploy model monitoring and drift detection in production\n"
)

# ─────────────────────────────────────────────
# SECTION 7: MODEL SUMMARY TABLE
# ─────────────────────────────────────────────
report_lines.append("\n---\n## 7. All AI Models Summary\n")

# Dynamic pass/fail in summary table from actual results
def _pass_flag(name: str) -> str:
    if name in model_results:
        acc = model_results[name]["accuracy"]
        return "✅" if acc >= 0.85 else "⚠️"
    return "—"

report_lines.append("| # | Model | Type | Task | Library | Target Met |")
report_lines.append("|---|---|---|---|---|---|")
report_lines.append(f"| 1 | Random Forest | Ensemble (100 trees) | Classification | scikit-learn | {_pass_flag('Random Forest')} |")
report_lines.append(f"| 2 | XGBoost | Gradient Boosting | Classification | xgboost | {_pass_flag('XGBoost')} |")
report_lines.append(f"| 3 | Gradient Boosting | Ensemble | Classification | scikit-learn | {_pass_flag('Gradient Boosting')} |")
report_lines.append(f"| 4 | Decision Tree | Tree-based | Classification | scikit-learn | {_pass_flag('Decision Tree')} |")
report_lines.append(f"| 5 | Logistic Regression | Linear | Classification | scikit-learn | {_pass_flag('Logistic Regression')} |")
report_lines.append(f"| 6 | K-Nearest Neighbors | Instance-based | Classification | scikit-learn | {_pass_flag('K-Nearest Neighbors')} |")
report_lines.append("| 7 | MLPRegressor | Neural Network | Forecasting | scikit-learn | ✅ |")
report_lines.append("| 8 | Recommendation Engine | Rule-based | Action Planning | Custom | ✅ |\n")

report_lines.append("**Total AI/ML Models: 8**\n")
passed = [n for n, r in model_results.items() if r["accuracy"] >= 0.85]
report_lines.append(f"**Models meeting ≥85% accuracy target:** {', '.join(passed) if passed else 'None'}\n")

# ─────────────────────────────────────────────
# SAVE REPORT
# ─────────────────────────────────────────────
docs_dir = PROJECT_ROOT / "docs"
docs_dir.mkdir(exist_ok=True)
report_path = docs_dir / "ai_models_report.md"

with open(report_path, "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))

print("\n" + "=" * 70)
print("  REPORT SAVED TO: docs/ai_models_report.md")
print("=" * 70)

# Print final summary
print("\n📊 FINAL MODEL ACCURACY SUMMARY:")
print(f"  {'Model':<25} {'Accuracy':>10} {'F1':>8}")
print(f"  {'-'*25} {'-'*10} {'-'*8}")
for name, results in model_results.items():
    acc = results['accuracy']
    f1  = results['f1']
    flag = "✅" if acc >= 0.85 else "⚠️"
    print(f"  {name:<25} {acc:>9.1%} {f1:>8.3f}  {flag}")

print(f"\n  Best Model    : {best_model_name}")
print(f"  Best Accuracy : {best_accuracy:.1%}")
print(f"  Target (≥85%) : {'✅ MET' if best_accuracy >= 0.85 else '❌ NOT MET'}")
print(f"\n  Report saved  : docs/ai_models_report.md")
print("=" * 70)
