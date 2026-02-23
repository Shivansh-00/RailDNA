from datetime import datetime
from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    email: str
    role: str


class ModelMetadataOut(BaseModel):
    model_name: str
    version: str
    accuracy: float
    created_at: datetime
    is_active: bool


class ExplainabilityOut(BaseModel):
    user_id: str
    top_contributing_features: dict[str, float]
    confidence_score: float
    risk_factors: list[str]
