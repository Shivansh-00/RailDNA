"""Pydantic schemas for live train tracking."""

from __future__ import annotations

from pydantic import BaseModel, Field


class StationStop(BaseModel):
    """A single station stop along a train's route."""
    station_code: str
    station_name: str
    scheduled_arrival: str | None = None
    scheduled_departure: str | None = None
    actual_arrival: str | None = None
    actual_departure: str | None = None
    delay_minutes: int = 0
    distance_km: int = 0
    platform: str | None = None
    halt_minutes: int = 0


class TrainStatus(BaseModel):
    """Real-time status of a running train."""
    train_number: str
    train_name: str
    current_station: str
    current_station_code: str = ""
    delay_minutes: int = 0
    last_updated: str
    status: str = "Unknown"
    lat: float | None = None
    lng: float | None = None
    speed_kmph: float | None = None
    source_provider: str = "fallback"


class TrainSearchResult(BaseModel):
    """A single result from a train search query."""
    train_number: str
    train_name: str
    from_station: str
    to_station: str
    departure: str
    arrival: str
    duration: str
    train_type: str = ""


class StationBoardEntry(BaseModel):
    """A single entry on a station's arrivals/departures board."""
    train_number: str
    train_name: str
    scheduled_time: str
    expected_time: str
    delay_minutes: int = 0
    platform: int | None = None
    status: str = "On Time"


class DelayPrediction(BaseModel):
    """Delay prediction result from the ML model."""
    train_number: str
    predicted_delay_minutes: int = 0
    confidence: float = 0.0
    risk_level: str = "low"  # low, medium, high
    factors: list[str] = Field(default_factory=list)
    historical_avg_delay: float = 0.0


class TrainDetailResponse(BaseModel):
    """Full detail response for a single train including route and prediction."""
    status: TrainStatus
    route: list[StationStop] = Field(default_factory=list)
    delay_prediction: DelayPrediction | None = None
