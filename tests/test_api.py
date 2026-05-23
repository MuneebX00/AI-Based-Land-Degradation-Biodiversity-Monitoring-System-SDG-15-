"""Tests for FastAPI endpoints."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture(scope="module")
def client():
    """Create test client with sample data."""
    samples_dir = PROJECT_ROOT / "data" / "samples"
    if not (samples_dir / "land_records.csv").exists():
        from scripts.download_sample_data import main
        main()

    from src.api.main import app
    return TestClient(app)


def test_root_endpoint(client):
    """Test API root."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Punjab" in response.json()["region"]


def test_health_endpoint(client):
    """Test health check."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_endpoint(client):
    """Test land analysis endpoint."""
    response = client.post(
        "/api/v1/analyze",
        json={"latitude": 31.52, "longitude": 74.35, "district": "Lahore"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["land_status"] in ("healthy", "at_risk", "degraded")


def test_trends_endpoint(client):
    """Test trends endpoint."""
    response = client.get(
        "/api/v1/trends",
        params={"latitude": 31.52, "longitude": 74.35, "district": "Lahore"},
    )
    assert response.status_code == 200
    assert len(response.json()["data"]["trends"]) > 0


def test_recommendations_endpoint(client):
    """Test recommendations endpoint."""
    response = client.get(
        "/api/v1/recommendations",
        params={"latitude": 31.52, "longitude": 74.35, "land_status": "at_risk"},
    )
    assert response.status_code == 200
    assert len(response.json()["data"]["recommendations"]) > 0
