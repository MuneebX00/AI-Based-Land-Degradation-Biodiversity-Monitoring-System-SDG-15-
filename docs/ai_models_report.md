# AI Models Report — Land Degradation & Biodiversity Monitoring System

**Generated:** 2026-05-23 15:07:37
**Institute:** NIAI NETSOL Institute of Artificial Intelligence
**Region:** Punjab, Pakistan | **SDG Goal:** 15 — Life on Land

---

## 1. Dataset Overview

| Property | Value |
|---|---|
| Total Records | 500 |
| Districts | Lahore, Faisalabad, Multan, Rawalpindi, Gujranwala |
| Features | latitude, longitude, district, ndvi_value, land_status, risk_score, ndvi_category, avg_temperature, avg_rainfall, avg_humidity, seasonal_ndvi, ndvi_trend, ndvi_volatility, drought_index, recorded_at |
| Date Range | 2026-05-23T15:06:33.845686 |

**Class Distribution:**

- **Healthy**: 331 records (66.2%)
- **At_Risk**: 120 records (24.0%)
- **Degraded**: 49 records (9.8%)


---
## 2. Feature Engineering Pipeline

### Input Features (Leakage-Free)

> **Note:** `ndvi_category` is excluded from training because it directly encodes the target. It may appear in the dataset for dashboard visualization only.

| Feature | Description |
|---|---|
| `ndvi_value` | Normalized Difference Vegetation Index (0.0 – 1.0) |
| `latitude` | Geographic latitude of the land parcel |
| `longitude` | Geographic longitude of the land parcel |
| `district_encoded` | Label-encoded district identifier |
| `seasonal_ndvi` | District mean NDVI from time series |
| `avg_temperature` | District mean temperature (C) |
| `avg_rainfall` | District mean rainfall (mm) |
| `avg_humidity` | District mean humidity (%) |
| `drought_index` | Composite drought stress index |
| `ndvi_trend` | NDVI deviation from district seasonal mean |
| `ndvi_volatility` | District NDVI standard deviation |
| `risk_score` | Environmental risk index (NDVI, climate, trend — not derived from label) |

**Target Variable:** `land_status` → encoded with LabelEncoder

**Classes:** at_risk, degraded, healthy


---
## 3. Train / Test Split

| Split | Samples | Percentage |
|---|---|---|
| Training | 400 | 80% |
| Testing | 100 | 20% |
| Total | 500 | 100% |

**Strategy:** Stratified split (equal class proportions in train/test)


---
## 4. Model Training & Evaluation

### Classification Models (Land Status: Healthy / At Risk / Degraded)

| Model | Accuracy | F1 Score | Precision | Recall | Status |
|---|---|---|---|---|---|
| Random Forest | 97.0% | 0.969 | 0.971 | 0.970 | ✅ Pass |
| Decision Tree | 96.0% | 0.959 | 0.960 | 0.960 | ✅ Pass |
| Gradient Boosting | 95.0% | 0.950 | 0.950 | 0.950 | ✅ Pass |
| Logistic Regression | 89.0% | 0.883 | 0.885 | 0.890 | ✅ Pass |
| K-Nearest Neighbors | 85.0% | 0.849 | 0.849 | 0.850 | ✅ Pass |
| XGBoost | 96.0% | 0.959 | 0.960 | 0.960 | ✅ Pass |

**Target Accuracy:** ≥ 85%

**Best Model:** Random Forest (97.0% accuracy)


### Best Model: Random Forest

```
              precision    recall  f1-score   support

     at_risk       1.00      0.88      0.93        24
    degraded       0.91      1.00      0.95        10
     healthy       0.97      1.00      0.99        66

    accuracy                           0.97       100
   macro avg       0.96      0.96      0.96       100
weighted avg       0.97      0.97      0.97       100

```


---
## 5. Forecasting Model (6-Month NDVI Prediction)

**Model:** MLPRegressor (scikit-learn Neural Network)

**Architecture:**
- Input: 12 months of historical NDVI values
- Hidden layers: (64, 32) neurons
- Output: 6 future NDVI predictions
- Activation: ReLU
- Optimizer: Adam
- Confidence band: ±0.05 NDVI

| Metric | Value | Interpretation |
|---|---|---|
| RMSE | 0.0393 | Average prediction error in NDVI units |
| MAE | 0.0301 | Mean absolute error in NDVI units |
| Training sequences | 328 | Time-series windows used for training |
| Test sequences | 82 | Held-out sequences for evaluation |

**Interpretation:** RMSE of 0.0393 means predictions are off by ~0.039 NDVI units on average. NDVI ranges 0–1, so this is a 3.9% average error.


---
## 6. Complete Methodology Pipeline

```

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

```


---
## 6b. Dataset Limitations & Synthetic Data Disclaimer

The current dataset is semi-synthetic and designed to validate the proposed AI pipeline architecture. The achieved model performance reflects controlled environmental conditions and engineered feature relationships. Future work includes integration with real-world satellite and climate datasets to improve generalization and robustness.

- **Overlapping NDVI ranges** introduce realistic class ambiguity.
- **Gaussian sensor noise** (σ≈0.03) simulates satellite and seasonal variation.
- **Adjacent label noise** (3–7%) models field survey uncertainty.
- **`ndvi_category` is excluded** from training to prevent target leakage.


---
## 6c. Cross-Validation Results (5-fold)

| Model | Test Accuracy | CV Mean | CV Std |
|---|---|---|---|
| Random Forest | 97.0% | 94.6% | 0.034 |
| Xgboost | 97.0% | 93.2% | 0.031 |
| Gradient Boosting | 97.0% | 82.0% | 0.176 |
| Logistic Regression | 93.0% | 81.8% | 0.147 |
| Knn | 90.0% | 67.8% | 0.179 |
| Decision Tree | 95.0% | 93.2% | 0.028 |


---
## 6d. Risk Score Ablation

| Model | Variant | Test Accuracy | CV Mean |
|---|---|---|---|
| random_forest | with_risk_score | 97.0% | 94.6% |
| xgboost | with_risk_score | 97.0% | 93.2% |
| gradient_boosting | with_risk_score | 97.0% | 82.0% |
| logistic_regression | with_risk_score | 93.0% | 81.8% |
| knn | with_risk_score | 90.0% | 67.8% |
| decision_tree | with_risk_score | 95.0% | 93.2% |
| random_forest | without_risk_score | 97.0% | 94.4% |
| xgboost | without_risk_score | 97.0% | 92.8% |
| gradient_boosting | without_risk_score | 96.0% | 83.8% |
| logistic_regression | without_risk_score | 93.0% | 81.6% |
| knn | without_risk_score | 91.0% | 66.4% |
| decision_tree | without_risk_score | 95.0% | 95.4% |


---
## 6e. Feature Importance & Error Analysis

Feature importance plots for Random Forest, XGBoost, and Gradient Boosting are saved under `docs/plots/` (e.g. `fi_random_forest_with_risk.png`). Confusion matrices are saved as `cm_*_with_risk.png`.

**Error analysis:** Misclassifications typically occur in the overlapping NDVI band (0.35–0.55) where healthy and at-risk parcels share similar vegetation indices.


---
## 6f. Future Improvements

- Integrate Sentinel-2 / Landsat ground-truth labels
- Expand temporal features (multi-year NDVI trends)
- Calibrate risk_score against field surveys
- Deploy model monitoring and drift detection in production


---
## 7. All AI Models Summary

| # | Model | Type | Task | Library | Target Met |
|---|---|---|---|---|---|
| 1 | Random Forest | Ensemble (100 trees) | Classification | scikit-learn | ✅ |
| 2 | XGBoost | Gradient Boosting | Classification | xgboost | ✅ |
| 3 | Gradient Boosting | Ensemble | Classification | scikit-learn | ✅ |
| 4 | Decision Tree | Tree-based | Classification | scikit-learn | ✅ |
| 5 | Logistic Regression | Linear | Classification | scikit-learn | ✅ |
| 6 | K-Nearest Neighbors | Instance-based | Classification | scikit-learn | ✅ |
| 7 | MLPRegressor | Neural Network | Forecasting | scikit-learn | ✅ |
| 8 | Recommendation Engine | Rule-based | Action Planning | Custom | ✅ |

**Total AI/ML Models: 8**

**Models meeting ≥85% accuracy target:** Random Forest, Decision Tree, Gradient Boosting, Logistic Regression, K-Nearest Neighbors, XGBoost
