"""Global Forest Watch API client for deforestation alerts."""

import logging
import os
from pathlib import Path
from typing import Optional

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class ForestWatchClient:
    """
    Fetch forest cover and deforestation data from Global Forest Watch.

    Uses GFW API when available; provides synthetic alerts as fallback.
    """

    BASE_URL = "https://data-api.globalforestwatch.org"

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ForestWatchClient.

        Args:
            api_key: Optional GFW API key.
        """
        self.api_key = api_key or os.getenv("GFW_API_KEY", "")
        self.raw_dir = PROJECT_ROOT / "data" / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    def fetch_deforestation_alerts(
        self,
        lat_min: float = 27.7,
        lat_max: float = 34.2,
        lon_min: float = 69.3,
        lon_max: float = 75.4,
    ) -> pd.DataFrame:
        """
        Fetch deforestation alert points within bounding box.

        Args:
            lat_min: Minimum latitude.
            lat_max: Maximum latitude.
            lon_min: Minimum longitude.
            lon_max: Maximum longitude.

        Returns:
            pd.DataFrame: Deforestation alert records.
        """
        if self.api_key and not self.api_key.startswith("your_"):
            try:
                headers = {"Authorization": f"Bearer {self.api_key}"}
                params = {
                    "geostore_origin": "admin",
                    "geostore_id": "PAK",
                }
                response = requests.get(
                    f"{self.BASE_URL}/dataset/umd_tree_cover_loss/latest/alerts",
                    headers=headers,
                    params=params,
                    timeout=30,
                )
                if response.status_code == 200:
                    data = response.json().get("data", [])
                    df = pd.DataFrame(data)
                    logger.info("Fetched %d GFW alerts", len(df))
                    return df
            except requests.RequestException as exc:
                logger.error("GFW API failed: %s", exc)

        return self._generate_sample_alerts(lat_min, lat_max, lon_min, lon_max)

    def _generate_sample_alerts(
        self,
        lat_min: float,
        lat_max: float,
        lon_min: float,
        lon_max: float,
        n_alerts: int = 20,
    ) -> pd.DataFrame:
        """
        Generate synthetic deforestation alerts for demo purposes.

        Args:
            lat_min: Minimum latitude.
            lat_max: Maximum latitude.
            lon_min: Minimum longitude.
            lon_max: Maximum longitude.
            n_alerts: Number of alerts to generate.

        Returns:
            pd.DataFrame: Synthetic alert records.
        """
        import numpy as np

        rng = np.random.default_rng(42)
        alerts = []
        districts = ["Lahore", "Faisalabad", "Multan", "Rawalpindi", "Gujranwala"]

        for i in range(n_alerts):
            alerts.append({
                "alert_id": f"GFW-{i+1:04d}",
                "latitude": round(rng.uniform(lat_min, lat_max), 4),
                "longitude": round(rng.uniform(lon_min, lon_max), 4),
                "district": rng.choice(districts),
                "area_ha": round(rng.uniform(0.5, 50), 2),
                "confidence": round(rng.uniform(0.6, 0.99), 2),
                "alert_type": rng.choice(["deforestation", "degradation"]),
            })

        df = pd.DataFrame(alerts)
        output_path = self.raw_dir / "gfw_alerts_sample.csv"
        df.to_csv(output_path, index=False)
        logger.info("Generated %d sample GFW alerts", len(df))
        return df
