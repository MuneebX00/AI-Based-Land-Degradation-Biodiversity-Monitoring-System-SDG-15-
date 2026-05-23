"""Rule-based conservation recommendation engine."""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

RECOMMENDATION_RULES = {
    "healthy": [
        {
            "action_type": "monitoring",
            "priority": "low",
            "description": "Continue regular satellite monitoring every 30 days.",
            "score": 20,
        },
        {
            "action_type": "community_education",
            "priority": "low",
            "description": "Conduct community awareness sessions on sustainable land use.",
            "score": 15,
        },
        {
            "action_type": "biodiversity_survey",
            "priority": "medium",
            "description": "Schedule annual biodiversity survey to track species diversity.",
            "score": 25,
        },
    ],
    "at_risk": [
        {
            "action_type": "tree_plantation",
            "priority": "high",
            "description": "Plant native drought-resistant trees (Kikar, Shisham) on 20% of affected area.",
            "score": 85,
        },
        {
            "action_type": "soil_conservation",
            "priority": "medium",
            "description": "Implement contour bunding and mulching to reduce soil erosion.",
            "score": 70,
        },
        {
            "action_type": "water_harvesting",
            "priority": "medium",
            "description": "Construct rainwater harvesting ponds to improve soil moisture.",
            "score": 65,
        },
        {
            "action_type": "crop_rotation",
            "priority": "medium",
            "description": "Adopt crop rotation with legumes to restore soil nitrogen.",
            "score": 60,
        },
    ],
    "degraded": [
        {
            "action_type": "urgent_restoration",
            "priority": "high",
            "description": "URGENT: Initiate large-scale reforestation with 500+ native trees per hectare.",
            "score": 100,
        },
        {
            "action_type": "soil_restoration",
            "priority": "high",
            "description": "Apply organic compost and bio-fertilizers to restore soil fertility.",
            "score": 95,
        },
        {
            "action_type": "grazing_control",
            "priority": "high",
            "description": "Implement rotational grazing restrictions for 12 months.",
            "score": 90,
        },
        {
            "action_type": "erosion_control",
            "priority": "high",
            "description": "Install check dams and vegetative barriers on slopes.",
            "score": 88,
        },
        {
            "action_type": "government_report",
            "priority": "high",
            "description": "Report to Punjab Forest Department for emergency intervention funding.",
            "score": 85,
        },
    ],
}


class RecommendationEngine:
    """
    Generate conservation action recommendations based on land status.

    Uses rule-based logic with priority scoring based on risk level,
    NDVI trend, and drought index.
    """

    def __init__(self):
        """Initialize RecommendationEngine with rule definitions."""
        self.rules = RECOMMENDATION_RULES

    def _compute_priority_score(
        self,
        base_score: int,
        land_status: str,
        risk_score: float,
        drought_index: float = 0.0,
        ndvi_trend: float = 0.0,
    ) -> int:
        """
        Adjust recommendation priority score based on risk factors.

        Args:
            base_score: Base score from rule definition.
            land_status: Current land status.
            risk_score: Risk score (0-1).
            drought_index: Drought index (0-1).
            ndvi_trend: NDVI trend slope.

        Returns:
            int: Adjusted priority score (0-100).
        """
        multiplier = 1.0
        if land_status == "degraded":
            multiplier = 1.3
        elif land_status == "at_risk":
            multiplier = 1.1

        adjustment = int(risk_score * 20 + drought_index * 15)
        if ndvi_trend < -0.01:
            adjustment += 10

        return min(100, int(base_score * multiplier + adjustment))

    def get_recommendations(
        self,
        land_status: str,
        risk_score: float = 0.5,
        drought_index: float = 0.0,
        ndvi_trend: float = 0.0,
        district: Optional[str] = None,
        max_actions: int = 5,
    ) -> List[Dict]:
        """
        Generate prioritized conservation recommendations.

        Args:
            land_status: 'healthy', 'at_risk', or 'degraded'.
            risk_score: Overall risk score (0-1).
            drought_index: Drought stress index (0-1).
            ndvi_trend: NDVI trend slope.
            district: Optional district name for localized advice.
            max_actions: Maximum number of recommendations to return.

        Returns:
            list: Sorted recommendations with priority scores.
        """
        status = land_status.lower().replace(" ", "_")
        if status not in self.rules:
            status = "at_risk"
            logger.warning("Unknown status '%s'; defaulting to at_risk", land_status)

        recommendations = []
        for rule in self.rules[status]:
            score = self._compute_priority_score(
                rule["score"],
                status,
                risk_score,
                drought_index,
                ndvi_trend,
            )
            rec = {
                "action_type": rule["action_type"],
                "priority": rule["priority"],
                "description": rule["description"],
                "priority_score": score,
                "land_status": status,
            }
            if district:
                rec["district"] = district
                rec["description"] = f"[{district}] {rec['description']}"

            recommendations.append(rec)

        recommendations.sort(key=lambda x: x["priority_score"], reverse=True)
        result = recommendations[:max_actions]

        logger.info(
            "Generated %d recommendations for status='%s' risk=%.2f",
            len(result), status, risk_score,
        )
        return result

    def get_summary(self, land_status: str, risk_score: float) -> Dict:
        """
        Get high-level conservation summary for a land parcel.

        Args:
            land_status: Land status label.
            risk_score: Risk score (0-1).

        Returns:
            dict: Summary with urgency level and primary action.
        """
        urgency_map = {
            "healthy": "low",
            "at_risk": "medium",
            "degraded": "high",
        }
        status = land_status.lower().replace(" ", "_")
        recs = self.get_recommendations(status, risk_score, max_actions=1)

        return {
            "land_status": status,
            "risk_score": risk_score,
            "urgency": urgency_map.get(status, "medium"),
            "primary_action": recs[0]["action_type"] if recs else "monitoring",
            "primary_description": recs[0]["description"] if recs else "Continue monitoring.",
            "total_actions": len(self.rules.get(status, [])),
        }
