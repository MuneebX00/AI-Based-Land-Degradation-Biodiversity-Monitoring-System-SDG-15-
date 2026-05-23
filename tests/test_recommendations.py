"""Tests for recommendation engine."""

import pytest

from src.recommendation.engine import RecommendationEngine


@pytest.fixture
def engine():
    """Create recommendation engine instance."""
    return RecommendationEngine()


def test_healthy_recommendations(engine):
    """Test recommendations for healthy land."""
    recs = engine.get_recommendations("healthy", risk_score=0.1)
    assert len(recs) > 0
    assert all(r["priority_score"] < 50 for r in recs)


def test_degraded_recommendations(engine):
    """Test recommendations for degraded land."""
    recs = engine.get_recommendations("degraded", risk_score=0.9, drought_index=0.8)
    assert len(recs) > 0
    assert recs[0]["priority"] == "high"
    assert recs[0]["priority_score"] > 80


def test_summary(engine):
    """Test recommendation summary."""
    summary = engine.get_summary("at_risk", risk_score=0.6)
    assert summary["urgency"] == "medium"
    assert "primary_action" in summary
