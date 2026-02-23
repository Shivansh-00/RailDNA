from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

CITIES = [
    "Delhi", "Mumbai", "Kolkata", "Chennai", "Patna", "Lucknow", "Bhopal", "Jaipur", "Pune", "Ahmedabad",
    "Varanasi", "Nagpur", "Guwahati", "Bhubaneswar", "Hyderabad", "Bengaluru", "Kanpur", "Surat", "Ranchi", "Indore",
]
CLASSES = ["SL", "3A", "2A", "1A"]
CLASS_PROBS = [0.58, 0.24, 0.13, 0.05]


def seasonal_multiplier(month: int) -> float:
    if month in {4, 5, 10, 11, 12}:
        return 1.4
    if month in {1, 2, 7}:
        return 1.1
    return 0.9


def generate(records: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    user_ids = [f"U{idx:07d}" for idx in rng.integers(1, records // 3 + 5, size=records)]

    journey_dates = []
    start_date = datetime(2020, 1, 1)
    for _ in range(records):
        offset = int(rng.integers(0, 365 * 5))
        d = start_date + timedelta(days=offset)
        if rng.random() < 0.2 * seasonal_multiplier(d.month):
            d += timedelta(days=int(rng.integers(-2, 3)))
        journey_dates.append(d)

    src = rng.choice(CITIES, size=records)
    dst = rng.choice(CITIES, size=records)
    same = src == dst
    while same.any():
        dst[same] = rng.choice(CITIES, size=int(same.sum()))
        same = src == dst

    travel_class = rng.choice(CLASSES, p=CLASS_PROBS, size=records)
    booking_window_hours = np.clip(rng.normal(96, 120, records), 1, 1440)
    waitlist_prob = np.where(np.isin(travel_class, ["SL", "3A"]), 0.22, 0.08)
    waitlist = rng.random(records) < waitlist_prob
    ticket_price = (
        np.where(travel_class == "SL", 450, np.where(travel_class == "3A", 1450, np.where(travel_class == "2A", 2450, 4200)))
        * rng.uniform(0.85, 1.35, records)
    ).round(2)

    df = pd.DataFrame(
        {
            "booking_id": [f"B{idx:09d}" for idx in range(records)],
            "user_id": user_ids,
            "source_city": src,
            "destination_city": dst,
            "travel_class": travel_class,
            "journey_time": pd.to_datetime(journey_dates),
            "booking_time": pd.to_datetime(journey_dates) - pd.to_timedelta(booking_window_hours, unit="h"),
            "booking_window_hours": booking_window_hours.round(2),
            "waitlist": waitlist,
            "ticket_price": ticket_price,
        }
    ).sort_values("journey_time")

    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic railway booking data")
    parser.add_argument("--records", type=int, default=1_000_000)
    parser.add_argument("--output", type=str, default="data/bookings_1m.parquet")
    args = parser.parse_args()

    df = generate(args.records)
    if args.output.endswith(".parquet"):
        df.to_parquet(args.output, index=False)
    else:
        df.to_csv(args.output, index=False)
    print(f"Generated {len(df)} records -> {args.output}")


if __name__ == "__main__":
    main()
