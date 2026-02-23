from datetime import datetime
from pydantic import BaseModel


class BookingEvent(BaseModel):
    user_id: str
    source_city: str
    destination_city: str
    travel_class: str
    booking_time: datetime
    journey_time: datetime
    waitlist: bool
    ticket_price: float


class GenomeResponse(BaseModel):
    user_id: str
    archetype: str
    mobility_score: float
    top_features: dict[str, float]


class GraphInsightResponse(BaseModel):
    migration_hubs: list[str]
    seasonal_corridors: list[tuple[str, str]]
    flow_shift_alerts: list[str]
