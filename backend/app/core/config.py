from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = Field(default="development", alias="APP_ENV")
    api_prefix_v1: str = "/api/v1"
    api_prefix_v2: str = "/api/v2"

    postgres_url: str = Field(default="postgresql+asyncpg://raildna:raildna@localhost:5432/raildna", alias="POSTGRES_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    model_dir: str = Field(default="./models_registry", alias="MODEL_DIR")
    jwt_secret: str = Field(default="change-me", alias="JWT_SECRET")
    jwt_algorithm: str = "HS256"
    access_token_exp_minutes: int = 30
    refresh_token_exp_minutes: int = 60 * 24 * 7

    cache_ttl_seconds: int = 300

    # IRCTC RapidAPI key (optional – enables real-time live data from Indian Railways)
    # Get a free key at: https://rapidapi.com/IRCTCAPI/api/irctc1
    rapidapi_key: str = Field(default="", alias="RAPIDAPI_KEY")

    # NTES / Indian Railway API key (alternative provider)
    ntes_api_key: str = Field(default="", alias="NTES_API_KEY")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
