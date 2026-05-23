"""Climate data client for OpenWeatherMap API with sample data fallback."""

import logging
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import requests
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
# Load .env from project root (Streamlit cwd may not be the repo root)
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv()

# In-memory cache: avoid hammering OpenWeather on every Streamlit rerun
_weather_cache: Dict[str, Dict] = {}
_weather_cache_time: Dict[str, float] = {}
CACHE_TTL = 600  # 10 minutes
SAMPLES_PATH = PROJECT_ROOT / "data" / "samples" / "climate_records.csv"

PUNJAB_CITIES: Dict[str, Dict[str, float]] = {
    "Lahore": {"lat": 31.5204, "lon": 74.3587},
    "Faisalabad": {"lat": 31.4504, "lon": 73.1350},
    "Multan": {"lat": 30.1575, "lon": 71.5249},
    "Rawalpindi": {"lat": 33.5651, "lon": 73.0169},
    "Gujranwala": {"lat": 32.1877, "lon": 74.1945},
}


class ClimateClient:
    """
    Fetch historical and current climate data for Punjab cities.

    Uses OpenWeatherMap API when available; falls back to local CSV samples.
    """

    BASE_URL = "https://api.openweathermap.org/data/2.5"

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ClimateClient.

        Args:
            api_key: OpenWeatherMap API key; reads from env if not provided.
        """
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY", "")
        self.raw_dir = PROJECT_ROOT / "data" / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    def _load_sample_data(self, city: Optional[str] = None) -> pd.DataFrame:
        """
        Load climate data from sample CSV fallback.

        Args:
            city: Optional city filter.

        Returns:
            pd.DataFrame: Climate records.
        """
        if not SAMPLES_PATH.exists():
            logger.warning("Sample climate data not found at %s", SAMPLES_PATH)
            return pd.DataFrame()

        df = pd.read_csv(SAMPLES_PATH)
        if city and "district" in df.columns:
            df = df[df["district"].str.lower() == city.lower()]
        logger.info("Loaded %d climate records from sample data", len(df))
        return df

    def fetch_current_weather(self, city: str) -> Dict:
        """
        Fetch current weather for a Punjab city.

        Args:
            city: City name (e.g. 'Lahore').

        Returns:
            dict: Weather data with temperature, humidity, rainfall, source.
        """
        if city not in PUNJAB_CITIES:
            raise ValueError(f"Unknown city: {city}. Available: {list(PUNJAB_CITIES.keys())}")

        coords = PUNJAB_CITIES[city]

        # Return cached live result if still fresh
        if city in _weather_cache and time.time() - _weather_cache_time.get(city, 0) < CACHE_TTL:
            return _weather_cache[city]

        if not self.api_key or self.api_key.startswith("your_"):
            logger.warning("No valid API key; using sample data for %s", city)
            return self._sample_current_weather(city, coords)

        try:
            url = f"{self.BASE_URL}/weather"
            params = {
                "lat": coords["lat"],
                "lon": coords["lon"],
                "appid": self.api_key,
                "units": "metric",
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            result = {
                "city": city,
                "latitude": coords["lat"],
                "longitude": coords["lon"],
                "temperature": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "rainfall": data.get("rain", {}).get("1h", 0.0),
                "description": data["weather"][0]["description"] if data.get("weather") else "Clear",
                "recorded_at": datetime.utcnow().isoformat(),
                "source": "openweathermap",
            }
            _weather_cache[city] = result
            _weather_cache_time[city] = time.time()
            logger.info("Fetched live weather for %s: %.1f°C", city, result["temperature"])
            return result

        except requests.RequestException as exc:
            logger.error("OpenWeather API request failed for %s: %s", city, exc)
            return self._sample_current_weather(city, coords)

    def _sample_current_weather(self, city: str, coords: Dict) -> Dict:
        """
        Build current weather dict from latest sample record.

        Args:
            city: City name.
            coords: Lat/lon dict.

        Returns:
            dict: Weather data.
        """
        df = self._load_sample_data(city)
        if df.empty:
            return {
                "city": city,
                "latitude": coords["lat"],
                "longitude": coords["lon"],
                "temperature": 30.0,
                "humidity": 55.0,
                "rainfall": 0.0,
                "description": "Sample estimate",
                "recorded_at": datetime.utcnow().isoformat(),
                "source": "sample",
            }

        latest = df.sort_values("date").iloc[-1]
        return {
            "city": city,
            "latitude": coords["lat"],
            "longitude": coords["lon"],
            "temperature": float(latest.get("temperature", 30.0)),
            "humidity": float(latest.get("humidity", 55.0)),
            "rainfall": float(latest.get("rainfall", 0.0)),
            "description": "Sample climate data",
            "recorded_at": datetime.utcnow().isoformat(),
            "source": "sample",
        }

    def fetch_historical(
        self,
        city: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Fetch historical climate data for a city within a date range.

        Args:
            city: City name.
            start_date: Start date (YYYY-MM-DD).
            end_date: End date (YYYY-MM-DD).

        Returns:
            pd.DataFrame: Historical climate records.
        """
        df = self._load_sample_data(city)

        if df.empty:
            logger.warning("No historical data available for %s", city)
            return pd.DataFrame()

        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])
            if start_date:
                df = df[df["date"] >= pd.to_datetime(start_date)]
            if end_date:
                df = df[df["date"] <= pd.to_datetime(end_date)]

        output_path = self.raw_dir / f"climate_{city.lower()}_{datetime.now():%Y%m%d}.csv"
        df.to_csv(output_path, index=False)
        logger.info("Saved %d historical records to %s", len(df), output_path)
        return df

    def fetch_all_cities(self, days_back: int = 30) -> pd.DataFrame:
        """
        Fetch recent climate data for all Punjab cities.

        Args:
            days_back: Number of days of history to include.

        Returns:
            pd.DataFrame: Combined climate data for all cities.
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        frames = []

        for city in PUNJAB_CITIES:
            df = self.fetch_historical(
                city,
                start_date=start_date.strftime("%Y-%m-%d"),
                end_date=end_date.strftime("%Y-%m-%d"),
            )
            if not df.empty:
                frames.append(df)

        if not frames:
            return self._load_sample_data()

        combined = pd.concat(frames, ignore_index=True)
        logger.info("Fetched climate data for %d cities, %d total records", len(frames), len(combined))
        return combined


def _weather_emoji(description: str, temp: float) -> str:
    """Pick a weather emoji from OpenWeather description."""
    d = (description or "").lower()
    if "rain" in d or "drizzle" in d:
        return "🌧️"
    if "cloud" in d:
        return "⛅"
    if "clear" in d or "sun" in d:
        return "☀️"
    if temp > 35:
        return "🌡️"
    return "🌤️"


def get_current_weather(district: str) -> Dict:
    """
    Fetch current weather for a Punjab district.

    Args:
        district: District name (Lahore, Faisalabad, etc.).

    Returns:
        dict: temperature_c, humidity_pct, rainfall_mm, description, emoji.
    """
    client = ClimateClient()
    raw = client.fetch_current_weather(district)
    desc = raw.get("description", "Partly cloudy")
    temp = float(raw.get("temperature", 30.0))
    source = raw.get("source", "sample")
    return {
        "district": district,
        "temperature_c": round(temp, 1),
        "humidity_pct": round(float(raw.get("humidity", 55)), 1),
        "rainfall_mm": round(float(raw.get("rainfall", 0)), 1),
        "description": desc if isinstance(desc, str) else "Sample estimate",
        "emoji": _weather_emoji(str(desc), temp),
        "source": source,
    }


def get_historical_weather(district: str, months: int = 12) -> pd.DataFrame:
    """
    Fetch last N months of climate data (sample CSV + seasonal patterns).

    Args:
        district: District name.
        months: Number of months of history.

    Returns:
        pd.DataFrame: date, temperature, humidity, rainfall columns.
    """
    client = ClimateClient()
    end = datetime.now()
    start = end - timedelta(days=30 * months)
    df = client.fetch_historical(
        district,
        start_date=start.strftime("%Y-%m-%d"),
        end_date=end.strftime("%Y-%m-%d"),
    )
    if df.empty:
        return pd.DataFrame(columns=["date", "temperature", "humidity", "rainfall"])
    rename = {}
    if "temperature" not in df.columns and "avg_temperature" in df.columns:
        rename["avg_temperature"] = "temperature"
    df = df.rename(columns=rename)
    cols = [c for c in ["date", "temperature", "humidity", "rainfall"] if c in df.columns]
    return df[cols].tail(months * 2)


def get_all_districts_weather() -> List[Dict]:
    """Return current weather for all Punjab districts."""
    results: List[Dict] = []
    for city in PUNJAB_CITIES:
        try:
            results.append(get_current_weather(city))
        except Exception as exc:
            logger.warning("Weather failed for %s: %s", city, exc)
            results.append({
                "district": city,
                "temperature_c": 30.0,
                "humidity_pct": 55.0,
                "rainfall_mm": 0.0,
                "description": "Cached estimate",
                "emoji": "🌤️",
                "source": "fallback",
            })
    return results


def is_openweather_live() -> bool:
    """True if at least one district returned live OpenWeather data."""
    rows = get_all_districts_weather()
    return any(r.get("source") == "openweathermap" for r in rows)
