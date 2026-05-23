"""Master feature engineering pipeline combining NDVI and climate features."""

import logging
from pathlib import Path
from typing import Optional

import pandas as pd

from src.data_pipeline.data_cleaner import DataCleaner
from src.features.climate_features import extract_climate_features
from src.features.ndvi_features import extract_ndvi_features

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SAMPLES_DIR = PROJECT_ROOT / "data" / "samples"


class FeaturePipeline:
    """
    Orchestrate feature extraction from raw NDVI and climate data.

    Combines NDVI temporal features, climate indices, and cleaning steps
    into a unified feature matrix for model training and inference.
    """

    FEATURE_COLUMNS = [
        "ndvi_value", "ndvi_mean", "ndvi_std", "ndvi_trend",
        "seasonal_variation", "volatility_index", "drought_index",
        "soil_moisture_index", "avg_temperature", "avg_rainfall", "avg_humidity",
    ]

    def __init__(self):
        """Initialize FeaturePipeline with DataCleaner."""
        self.cleaner = DataCleaner()

    def load_sample_data(self) -> tuple:
        """
        Load sample NDVI and climate datasets.

        Returns:
            tuple: (ndvi_df, climate_df, land_df)
        """
        ndvi_path = SAMPLES_DIR / "ndvi_timeseries.csv"
        climate_path = SAMPLES_DIR / "climate_records.csv"
        land_path = SAMPLES_DIR / "land_records.csv"

        ndvi_df = pd.read_csv(ndvi_path) if ndvi_path.exists() else pd.DataFrame()
        climate_df = pd.read_csv(climate_path) if climate_path.exists() else pd.DataFrame()
        land_df = pd.read_csv(land_path) if land_path.exists() else pd.DataFrame()

        return ndvi_df, climate_df, land_df

    def build_features(
        self,
        ndvi_df: Optional[pd.DataFrame] = None,
        climate_df: Optional[pd.DataFrame] = None,
        land_df: Optional[pd.DataFrame] = None,
    ) -> pd.DataFrame:
        """
        Build combined feature matrix from input datasets.

        Args:
            ndvi_df: NDVI time series DataFrame.
            climate_df: Climate records DataFrame.
            land_df: Land records with labels.

        Returns:
            pd.DataFrame: Feature matrix ready for modeling.
        """
        if ndvi_df is None or climate_df is None or land_df is None:
            ndvi_df, climate_df, land_df = self.load_sample_data()

        if land_df.empty:
            raise ValueError("Land records required for feature building")

        ndvi_features = extract_ndvi_features(ndvi_df, group_col="district")
        climate_features = extract_climate_features(climate_df, group_col="district")

        ndvi_features = ndvi_features.rename(columns={
            "ndvi_mean": "ndvi_district_mean",
            "ndvi_std": "ndvi_district_std",
        })

        features = land_df.merge(
            ndvi_features,
            left_on="district",
            right_on="district",
            how="left",
        )
        features = features.merge(
            climate_features,
            on="district",
            how="left",
        )

        features["drought_index"] = features.apply(
            lambda r: (100 - r.get("rainfall_mean", 50)) / 100 * (1 - r.get("ndvi_value", 0.5)),
            axis=1,
        )

        numeric_cols = features.select_dtypes(include="number").columns.tolist()
        label_cols = ["id", "risk_score"]
        process_cols = [c for c in numeric_cols if c not in label_cols]
        features = self.cleaner.handle_missing_values(features, method="mean")

        logger.info("Built feature matrix: %d rows, %d columns", len(features), len(features.columns))
        return features

    def prepare_inference_features(
        self,
        ndvi: float,
        temperature: float,
        rainfall: float,
        humidity: float,
        latitude: float = 31.5,
        longitude: float = 74.3,
        district: str = "Lahore",
        ndvi_trend: float = 0.0,
        seasonal_ndvi: float | None = None,
        ndvi_volatility: float = 0.05,
    ) -> pd.DataFrame:
        """
        Build single-row feature vector aligned with saved classifier columns.

        Excludes leakage features (ndvi_category). Matches train_models feature_columns.pkl.

        Args:
            ndvi: Current NDVI value.
            temperature: Temperature in Celsius.
            rainfall: Rainfall in mm.
            humidity: Humidity percentage.
            latitude: Point latitude.
            longitude: Point longitude.
            district: Punjab district name for encoding.
            ndvi_trend: NDVI change vs seasonal mean.
            seasonal_ndvi: District seasonal NDVI mean (defaults to ndvi).
            ndvi_volatility: District NDVI std proxy.

        Returns:
            pd.DataFrame: Single-row feature DataFrame for LandClassifier.predict.
        """
        from sklearn.preprocessing import LabelEncoder

        from src.utils.risk_index import compute_drought_index, compute_environmental_risk_score

        seasonal = seasonal_ndvi if seasonal_ndvi is not None else ndvi
        trend = ndvi_trend if ndvi_trend != 0.0 else ndvi - seasonal
        drought = compute_drought_index(rainfall, ndvi, temperature)
        risk = compute_environmental_risk_score(
            ndvi=ndvi,
            rainfall=rainfall,
            temperature=temperature,
            humidity=humidity,
            ndvi_trend=trend,
        )

        district_enc = 0
        enc_path = PROJECT_ROOT / "src" / "models" / "saved_models" / "district_encoder.pkl"
        if enc_path.exists():
            import joblib
            enc = joblib.load(enc_path)
            if district in enc.classes_:
                district_enc = int(enc.transform([district])[0])
        else:
            le = LabelEncoder()
            le.fit(["Lahore", "Faisalabad", "Multan", "Rawalpindi", "Gujranwala"])
            if district in le.classes_:
                district_enc = int(le.transform([district])[0])

        return pd.DataFrame([{
            "ndvi_value": ndvi,
            "latitude": latitude,
            "longitude": longitude,
            "district_encoded": district_enc,
            "seasonal_ndvi": seasonal,
            "avg_temperature": temperature,
            "avg_rainfall": rainfall,
            "avg_humidity": humidity,
            "drought_index": drought,
            "ndvi_trend": trend,
            "ndvi_volatility": ndvi_volatility,
            "risk_score": risk,
        }])
