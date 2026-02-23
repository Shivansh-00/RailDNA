import pandas as pd

from backend.app.services.feature_engineering import build_user_features


def test_build_user_features_outputs_mobility_score():
    df = pd.DataFrame(
        {
            "user_id": ["u1", "u1", "u2"],
            "source_city": ["A", "A", "B"],
            "destination_city": ["C", "D", "E"],
            "travel_class": ["SL", "3A", "2A"],
            "booking_time": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"]),
            "journey_time": pd.to_datetime(["2024-01-02", "2024-01-05", "2024-01-04"]),
            "waitlist": [True, False, False],
        }
    )
    features = build_user_features(df)
    assert "mobility_score" in features.columns
    assert len(features) == 2
