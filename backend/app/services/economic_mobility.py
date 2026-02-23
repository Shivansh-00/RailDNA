from __future__ import annotations

import pandas as pd
from prophet import Prophet


def build_class_timeseries(df: pd.DataFrame) -> pd.DataFrame:
    class_weight = {"SL": 1, "3A": 2, "2A": 3, "1A": 4}
    ts = df.copy()
    ts["y"] = ts["travel_class"].map(class_weight).fillna(1)
    ts["ds"] = ts["journey_time"].dt.date
    series = ts.groupby("ds", as_index=False)["y"].mean()
    return series


def forecast_mobility(series: pd.DataFrame, periods: int = 60) -> pd.DataFrame:
    model = Prophet(interval_width=0.9, changepoint_prior_scale=0.08)
    model.fit(series)
    future = model.make_future_dataframe(periods=periods)
    return model.predict(future)[["ds", "yhat", "trend", "trend_lower", "trend_upper"]]


def mobility_score_index(series: pd.DataFrame) -> float:
    return float(series["y"].tail(30).mean() - series["y"].head(30).mean())


def detect_shift_alerts(series: pd.DataFrame, threshold: float = 0.4) -> list[str]:
    rolling = series["y"].rolling(14).mean().dropna()
    diffs = rolling.diff().fillna(0)
    alerts = [f"Significant class shift at index {i}" for i, val in enumerate(diffs) if abs(val) > threshold]
    return alerts
