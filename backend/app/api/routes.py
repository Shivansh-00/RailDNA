from __future__ import annotations

from fastapi import APIRouter
import pandas as pd

from app.schemas.intelligence import GenomeResponse, GraphInsightResponse
from app.services.feature_engineering import build_user_features
from app.services.genome_engine import train_genome_model
from app.services.graph_intelligence import build_flow_graph, graph_insights

router = APIRouter(prefix="/api/v1/intelligence", tags=["intelligence"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "RailDNA Intelligence API"}


@router.post("/genome/sample", response_model=list[GenomeResponse])
def sample_genome_inference() -> list[GenomeResponse]:
    sample = pd.DataFrame(
        [
            {
                "user_id": "u1",
                "source_city": "Patna",
                "destination_city": "Delhi",
                "travel_class": "SL",
                "booking_time": pd.Timestamp("2024-01-10"),
                "journey_time": pd.Timestamp("2024-01-11"),
                "waitlist": True,
            },
            {
                "user_id": "u1",
                "source_city": "Patna",
                "destination_city": "Delhi",
                "travel_class": "3A",
                "booking_time": pd.Timestamp("2024-06-10"),
                "journey_time": pd.Timestamp("2024-06-12"),
                "waitlist": False,
            },
        ]
    )
    features = build_user_features(sample)
    trained, _, importance = train_genome_model(features, n_clusters=1)
    return [
        GenomeResponse(
            user_id=row.user_id,
            archetype=row.archetype,
            mobility_score=float(row.mobility_score),
            top_features=importance,
        )
        for row in trained.itertuples(index=False)
    ]


@router.post("/graph/sample", response_model=GraphInsightResponse)
def sample_graph_insights() -> GraphInsightResponse:
    sample = pd.DataFrame(
        [
            {"source_city": "Mumbai", "destination_city": "Delhi"},
            {"source_city": "Mumbai", "destination_city": "Delhi"},
            {"source_city": "Patna", "destination_city": "Delhi"},
            {"source_city": "Lucknow", "destination_city": "Mumbai"},
        ]
    )
    g = build_flow_graph(sample)
    insights = graph_insights(g)
    return GraphInsightResponse(
        migration_hubs=insights["migration_hubs"],
        seasonal_corridors=insights["seasonal_corridors"],
        flow_shift_alerts=[],
    )
