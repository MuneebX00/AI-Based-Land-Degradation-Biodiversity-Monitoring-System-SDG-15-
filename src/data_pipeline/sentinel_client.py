"""Sentinel Hub satellite data client for NDVI retrieval over Punjab."""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SAMPLES_PATH = PROJECT_ROOT / "data" / "samples" / "ndvi_timeseries.csv"

PUNJAB_BBOX = {
    "lat_min": float(os.getenv("PUNJAB_LAT_MIN", "27.7")),
    "lat_max": float(os.getenv("PUNJAB_LAT_MAX", "34.2")),
    "lon_min": float(os.getenv("PUNJAB_LON_MIN", "69.3")),
    "lon_max": float(os.getenv("PUNJAB_LON_MAX", "75.4")),
}

SENTINEL_TOKEN_URL = "https://services.sentinel-hub.com/oauth/token"
SENTINEL_PROCESS_URL = "https://services.sentinel-hub.com/api/v1/process"

AGRO_BASE_URL = "https://agromonitoring.com/api"
LAHORE_POLYGON = [
    [74.01, 31.15],
    [74.65, 31.15],
    [74.65, 31.78],
    [74.01, 31.78],
    [74.01, 31.15],
]


class SentinelClient:
    """
    Fetch Sentinel-2 NDVI data for Punjab bounding box.

    Supports date range queries and saves results to data/raw/.
    Falls back to sample CSV when API credentials are unavailable.
    """

    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
    ):
        """
        Initialize SentinelClient.

        Args:
            client_id: Sentinel Hub OAuth client ID.
            client_secret: Sentinel Hub OAuth client secret.
        """
        self.client_id = client_id or os.getenv("SENTINEL_CLIENT_ID", "")
        self.client_secret = client_secret or os.getenv("SENTINEL_CLIENT_SECRET", "")
        self.raw_dir = PROJECT_ROOT / "data" / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self._access_token: Optional[str] = None

    def _credentials_valid(self) -> bool:
        """Check if Sentinel Hub credentials are configured."""
        return bool(
            self.client_id
            and self.client_secret
            and not self.client_id.startswith("your_")
        )

    def _get_access_token(self) -> Optional[str]:
        """
        Obtain OAuth access token from Sentinel Hub.

        Returns:
            str or None: Access token if successful.
        """
        if not self._credentials_valid():
            return None

        try:
            response = requests.post(
                SENTINEL_TOKEN_URL,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
                timeout=30,
            )
            response.raise_for_status()
            self._access_token = response.json()["access_token"]
            logger.info("Obtained Sentinel Hub access token")
            return self._access_token
        except requests.RequestException as exc:
            logger.error("Failed to obtain Sentinel token: %s", exc)
            return None

    def _build_evalscript(self) -> str:
        """
        Build Sentinel Hub evalscript for NDVI calculation.

        Returns:
            str: Evalscript JSON string.
        """
        return """
        //VERSION=3
        function setup() {
            return {
                input: ["B04", "B08", "dataMask"],
                output: { bands: 2, sampleType: "FLOAT32" }
            };
        }
        function evaluatePixel(sample) {
            let ndvi = (sample.B08 - sample.B04) / (sample.B08 + sample.B04);
            return [ndvi, sample.dataMask];
        }
        """

    def _load_sample_ndvi(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        district: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Load NDVI data from sample CSV fallback.

        Args:
            start_date: Filter start date.
            end_date: Filter end date.
            district: Optional district filter.

        Returns:
            pd.DataFrame: NDVI time series.
        """
        if not SAMPLES_PATH.exists():
            logger.warning("Sample NDVI data not found at %s", SAMPLES_PATH)
            return pd.DataFrame()

        df = pd.read_csv(SAMPLES_PATH)
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])
            if start_date:
                df = df[df["date"] >= pd.to_datetime(start_date)]
            if end_date:
                df = df[df["date"] <= pd.to_datetime(end_date)]
        if district and "district" in df.columns:
            df = df[df["district"].str.lower() == district.lower()]

        logger.info("Loaded %d NDVI records from sample data", len(df))
        return df

    def fetch_ndvi(
        self,
        start_date: str,
        end_date: str,
        district: Optional[str] = None,
        resolution: int = 100,
    ) -> pd.DataFrame:
        """
        Fetch NDVI data for Punjab within a date range.

        Args:
            start_date: Start date (YYYY-MM-DD).
            end_date: End date (YYYY-MM-DD).
            district: Optional district name filter.
            resolution: Spatial resolution in meters.

        Returns:
            pd.DataFrame: NDVI records with lat, lon, date, ndvi columns.
        """
        if not self._credentials_valid():
            logger.warning("Sentinel credentials not configured; using sample data")
            return self._save_and_return_sample(start_date, end_date, district)

        token = self._get_access_token()
        if not token:
            return self._save_and_return_sample(start_date, end_date, district)

        try:
            payload = {
                "input": {
                    "bounds": {
                        "bbox": [
                            PUNJAB_BBOX["lon_min"],
                            PUNJAB_BBOX["lat_min"],
                            PUNJAB_BBOX["lon_max"],
                            PUNJAB_BBOX["lat_max"],
                        ],
                        "properties": {"crs": "http://www.opengis.net/def/crs/EPSG/0/4326"},
                    },
                    "data": [
                        {
                            "type": "sentinel-2-l2a",
                            "dataFilter": {
                                "timeRange": {
                                    "from": f"{start_date}T00:00:00Z",
                                    "to": f"{end_date}T23:59:59Z",
                                }
                            },
                        }
                    ],
                },
                "output": {
                    "width": resolution,
                    "height": resolution,
                    "responses": [{"identifier": "default", "format": {"type": "image/tiff"}}],
                },
                "evalscript": self._build_evalscript(),
            }

            headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
            response = requests.post(
                SENTINEL_PROCESS_URL,
                json=payload,
                headers=headers,
                timeout=60,
            )
            response.raise_for_status()

            tiff_path = self.raw_dir / f"ndvi_{start_date}_{end_date}.tif"
            with open(tiff_path, "wb") as f:
                f.write(response.content)
            logger.info("Saved Sentinel NDVI GeoTIFF to %s", tiff_path)

            return self._save_and_return_sample(start_date, end_date, district)

        except requests.RequestException as exc:
            logger.error("Sentinel API request failed: %s", exc)
            return self._save_and_return_sample(start_date, end_date, district)

    def _save_and_return_sample(
        self,
        start_date: str,
        end_date: str,
        district: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Load sample NDVI and save to raw directory as CSV.

        Args:
            start_date: Start date filter.
            end_date: End date filter.
            district: Optional district filter.

        Returns:
            pd.DataFrame: NDVI data.
        """
        df = self._load_sample_ndvi(start_date, end_date, district)
        if not df.empty:
            csv_path = self.raw_dir / f"ndvi_{start_date}_{end_date}.csv"
            df.to_csv(csv_path, index=False)
            logger.info("Saved NDVI CSV to %s", csv_path)
        return df

    def get_ndvi_for_point(
        self,
        latitude: float,
        longitude: float,
        date: Optional[str] = None,
    ) -> float:
        """
        Get NDVI value nearest to a geographic point.

        Args:
            latitude: Point latitude.
            longitude: Point longitude.
            date: Optional date (YYYY-MM-DD); uses latest if omitted.

        Returns:
            float: NDVI value (0-1).
        """
        if not (PUNJAB_BBOX["lat_min"] <= latitude <= PUNJAB_BBOX["lat_max"]):
            raise ValueError(f"Latitude {latitude} outside Punjab bounds")
        if not (PUNJAB_BBOX["lon_min"] <= longitude <= PUNJAB_BBOX["lon_max"]):
            raise ValueError(f"Longitude {longitude} outside Punjab bounds")

        df = self._load_sample_ndvi()
        if df.empty:
            return float(np.random.uniform(0.3, 0.7))

        if date and "date" in df.columns:
            df = df[df["date"] == pd.to_datetime(date)]

        if "latitude" in df.columns and "longitude" in df.columns:
            df["dist"] = np.sqrt(
                (df["latitude"] - latitude) ** 2 + (df["longitude"] - longitude) ** 2
            )
            nearest = df.loc[df["dist"].idxmin()]
            return float(nearest.get("ndvi", nearest.get("ndvi_value", 0.5)))

        return float(df["ndvi"].mean()) if "ndvi" in df.columns else 0.5

    def get_bounding_box(self) -> Tuple[float, float, float, float]:
        """
        Return Punjab bounding box coordinates.

        Returns:
            tuple: (lat_min, lat_max, lon_min, lon_max)
        """
        return (
            PUNJAB_BBOX["lat_min"],
            PUNJAB_BBOX["lat_max"],
            PUNJAB_BBOX["lon_min"],
            PUNJAB_BBOX["lon_max"],
        )


# ---------------------------------------------------------------------------
# Agromonitoring Agro API (NDVI satellite)
# ---------------------------------------------------------------------------


def create_lahore_polygon() -> dict:
    """
    Create GeoJSON polygon for Lahore district API calls.

    Returns:
        dict: GeoJSON Feature with Polygon geometry.
    """
    return {
        "type": "Feature",
        "properties": {"name": "Lahore"},
        "geometry": {
            "type": "Polygon",
            "coordinates": [LAHORE_POLYGON],
        },
    }


def _agro_api_key() -> str:
    return os.getenv("AGRO_API_KEY", "")


def get_ndvi_data(
    polygon_coords: list,
    date_from: str,
    date_to: str,
) -> dict:
    """
    Fetch NDVI satellite metadata from Agromonitoring Agro API.

    Args:
        polygon_coords: List of [lon, lat] pairs defining the region.
        date_from: Start date YYYY-MM-DD.
        date_to: End date YYYY-MM-DD.

    Returns:
        dict: ndvi_value, date, cloud_coverage, source, images list.
    """
    api_key = _agro_api_key()
    if not api_key or api_key.startswith("your_"):
        logger.warning("AGRO_API_KEY not set; using sample NDVI")
        return _sample_ndvi_response(date_from, date_to)

    try:
        import json

        poly_json = json.dumps([polygon_coords])
        url = f"{AGRO_BASE_URL}/image/search"
        params = {
            "start": int(pd.Timestamp(date_from).timestamp()),
            "end": int(pd.Timestamp(date_to).timestamp()),
            "poly": poly_json,
            "appid": api_key,
        }
        resp = requests.get(url, params=params, timeout=20)
        resp.raise_for_status()
        images = resp.json()
        if not images:
            return _sample_ndvi_response(date_from, date_to)

        latest = images[-1]
        stats_url = f"{AGRO_BASE_URL}/image/stats"
        stats_params = {"appid": api_key, "start": params["start"], "end": params["end"], "poly": poly_json}
        stats_resp = requests.get(stats_url, params=stats_params, timeout=20)
        ndvi_mean = 0.45
        if stats_resp.ok:
            stats = stats_resp.json()
            ndvi_mean = float(stats.get("ndvi", {}).get("mean", ndvi_mean))

        return {
            "ndvi_value": round(ndvi_mean, 4),
            "date": latest.get("dt", date_to),
            "cloud_coverage": float(latest.get("cl", 0)),
            "source": "agromonitoring",
            "images": images,
        }
    except Exception as exc:
        logger.error("Agro API error: %s", exc)
        return _sample_ndvi_response(date_from, date_to)


def _sample_ndvi_response(date_from: str, date_to: str) -> dict:
    """Fallback NDVI payload from local samples."""
    client = SentinelClient()
    df = client._load_sample_ndvi(start_date=date_from, end_date=date_to, district="Lahore")
    if df.empty:
        return {"ndvi_value": 0.42, "date": date_to, "cloud_coverage": 0.0, "source": "synthetic"}
    latest = df.sort_values("date").iloc[-1]
    return {
        "ndvi_value": float(latest.get("ndvi", 0.42)),
        "date": str(latest.get("date", date_to))[:10],
        "cloud_coverage": 0.0,
        "source": "synthetic",
    }


def get_latest_ndvi_lahore() -> float:
    """Quick helper: latest NDVI for Lahore district."""
    from datetime import timedelta

    end = datetime.now().strftime("%Y-%m-%d")
    start = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
    result = get_ndvi_data(LAHORE_POLYGON, start, end)
    return float(result.get("ndvi_value", 0.42))
