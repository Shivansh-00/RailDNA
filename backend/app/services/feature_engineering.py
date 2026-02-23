from __future__ import annotations

import pandas as pd


CLASS_ORDER = {"SL": 0, "3A": 1, "2A": 2, "1A": 3}


def build_user_features(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    frame["booking_window_hours"] = (
        (frame["journey_time"] - frame["booking_time"]).dt.total_seconds() / 3600
    )
    frame["class_level"] = frame["travel_class"].map(CLASS_ORDER).fillna(0)
    frame["month"] = frame["journey_time"].dt.month
    frame["is_festival"] = frame["month"].isin([10, 11, 12]).astype(int)

    grouped = frame.groupby("user_id")
    features = grouped.agg(
        route_diversity=("destination_city", "nunique"),
        total_trips=("destination_city", "count"),
        avg_booking_window=("booking_window_hours", "mean"),
        emergency_ratio=("booking_window_hours", lambda x: (x < 12).mean()),
        waitlist_ratio=("waitlist", "mean"),
        class_upgrade_trend=("class_level", lambda x: x.iloc[-1] - x.iloc[0]),
        festival_spike=("is_festival", "mean"),
    )
    features["mobility_score"] = (
        0.2 * features["route_diversity"]
        + 0.3 * features["class_upgrade_trend"].clip(lower=0)
        + 0.2 * (1 - features["emergency_ratio"])
        + 0.3 * (1 - features["waitlist_ratio"])
    )
    return features.reset_index()
