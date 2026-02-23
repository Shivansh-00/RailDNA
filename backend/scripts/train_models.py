from __future__ import annotations

import argparse
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.metrics import silhouette_score

from app.services.feature_engineering import build_user_features
from app.services.genome_engine import train_genome_model
from app.services.economic_mobility import build_class_timeseries, forecast_mobility, mobility_score_index, detect_shift_alerts
from app.services.graph_intelligence import build_flow_graph, graph_insights


def main() -> None:
    parser = argparse.ArgumentParser(description="Train RailDNA models")
    parser.add_argument("--input", required=True)
    parser.add_argument("--model-dir", default="models")
    args = parser.parse_args()

    model_dir = Path(args.model_dir)
    model_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(args.input) if args.input.endswith(".parquet") else pd.read_csv(args.input, parse_dates=["booking_time", "journey_time"])
    features = build_user_features(df)

    trained, artifacts, importance = train_genome_model(features)
    x = features.drop(columns=["user_id"])
    sil = silhouette_score(artifacts.scaler.transform(x), trained["cluster"])

    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    fold_sizes = [len(test) for _, test in cv.split(x)]

    class_series = build_class_timeseries(df)
    forecast = forecast_mobility(class_series)
    mobility_index = mobility_score_index(class_series)
    mobility_alerts = detect_shift_alerts(class_series)

    g = build_flow_graph(df[["source_city", "destination_city"]])
    graph_data = graph_insights(g)

    joblib.dump(artifacts, model_dir / "genome_artifacts.joblib")
    trained.to_parquet(model_dir / "user_genome.parquet", index=False)
    forecast.to_parquet(model_dir / "mobility_forecast.parquet", index=False)

    report = {
        "silhouette_score": float(sil),
        "fold_sizes": fold_sizes,
        "top_features": dict(sorted(importance.items(), key=lambda x: x[1], reverse=True)[:10]),
        "mobility_index": mobility_index,
        "mobility_alerts": mobility_alerts[:20],
        "graph_hubs": graph_data["migration_hubs"][:10],
        "sample_corridors": graph_data["seasonal_corridors"][:10],
    }
    (model_dir / "training_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
