"""Tests for data pipeline modules."""

import pandas as pd
import pytest

from src.data_pipeline.climate_client import ClimateClient
from src.data_pipeline.data_cleaner import DataCleaner
from src.data_pipeline.sentinel_client import SentinelClient


@pytest.fixture
def sample_df():
    """Create sample DataFrame with missing values and outliers."""
    return pd.DataFrame({
        "ndvi": [0.5, 0.6, None, 0.4, 0.55, 10.0, 0.45],
        "temperature": [30, 32, 31, None, 29, 33, 30],
        "rainfall": [50, 45, 60, 55, None, 48, 52],
    })


def test_data_cleaner_missing_values(sample_df):
    """Test missing value interpolation."""
    cleaner = DataCleaner()
    result = cleaner.handle_missing_values(sample_df)
    assert result.isna().sum().sum() == 0


def test_data_cleaner_outliers(sample_df):
    """Test IQR outlier removal."""
    cleaner = DataCleaner()
    result = cleaner.remove_outliers(sample_df, columns=["ndvi"])
    assert all(result["ndvi"] < 5)


def test_sentinel_client_bounding_box():
    """Test Punjab bounding box."""
    client = SentinelClient()
    bbox = client.get_bounding_box()
    assert bbox[0] == pytest.approx(27.7)
    assert bbox[1] == pytest.approx(34.2)


def test_sentinel_ndvi_for_point():
    """Test NDVI retrieval for a Punjab point."""
    client = SentinelClient()
    ndvi = client.get_ndvi_for_point(31.52, 74.35)
    assert 0.0 <= ndvi <= 1.0


def test_climate_client_current_weather():
    """Test climate data fetch for Lahore."""
    client = ClimateClient()
    weather = client.fetch_current_weather("Lahore")
    assert "temperature" in weather
    assert weather["city"] == "Lahore"
