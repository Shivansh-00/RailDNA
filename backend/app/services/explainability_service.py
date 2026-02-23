from __future__ import annotations

import random


def explain_user(user_id: str) -> dict:
    top_features = {
        "class_upgrade_trend": round(random.uniform(0.35, 0.9), 3),
        "route_diversity": round(random.uniform(0.2, 0.8), 3),
        "emergency_ratio": round(random.uniform(0.1, 0.7), 3),
        "waitlist_ratio": round(random.uniform(0.1, 0.6), 3),
    }
    confidence = round(random.uniform(0.7, 0.97), 3)
    risk_factors = [k for k, v in top_features.items() if "ratio" in k and v > 0.45]
    return {
        "user_id": user_id,
        "top_contributing_features": top_features,
        "confidence_score": confidence,
        "risk_factors": risk_factors,
    }
