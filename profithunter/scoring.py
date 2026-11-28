"""Explainable, evidence-gated opportunity scoring."""

from __future__ import annotations

from collections.abc import Mapping


WEIGHTS = {
    "demand_score": 25,
    "margin": 25,
    "competition": 15,
    "trend_score": 15,
    "sourcing_score": 10,
    "accessibility_score": 10,
}


def score_opportunity(product: Mapping[str, object], net_margin_pct: float | None) -> tuple[float | None, str]:
    """Score complete, user-supplied evidence on a 0–100 scale.

    Competition is entered as crowdedness (100 = very competitive) and inverted.
    Margin is normalized linearly from 0% to 50% and clamped to 0–100.
    Incomplete evidence returns no total score rather than a misleading partial rank.
    """
    keys = ("demand_score", "competition_score", "trend_score", "sourcing_score", "accessibility_score")
    if net_margin_pct is None or any(product.get(key) is None for key in keys):
        return None, "Not scored: enter evidence-backed demand, competition, trend, sourcing, and accessibility ratings and a valid selling price."

    ratings = {key: float(product[key]) for key in keys}
    if any(not 0 <= rating <= 100 for rating in ratings.values()):
        raise ValueError("Opportunity ratings must be between 0 and 100.")

    margin_rating = min(100.0, max(0.0, float(net_margin_pct) / 50 * 100))
    points = {
        "Demand": ratings["demand_score"] * 0.25,
        "Margin": margin_rating * 0.25,
        "Competition": (100 - ratings["competition_score"]) * 0.15,
        "Trend": ratings["trend_score"] * 0.15,
        "Sourcing": ratings["sourcing_score"] * 0.10,
        "Access": ratings["accessibility_score"] * 0.10,
    }
    total = sum(points.values())
    explanation = (
        f"Demand {points['Demand']:.1f}/25; margin {points['Margin']:.1f}/25 "
        f"(50% net margin maps to 100 rating); competition {points['Competition']:.1f}/15 "
        f"(crowdedness inverted); trend {points['Trend']:.1f}/15; sourcing {points['Sourcing']:.1f}/10; "
        f"access {points['Access']:.1f}/10. Inputs are user-provided; score is not a sales forecast."
    )
    return round(total, 2), explanation