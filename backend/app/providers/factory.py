"""Provider factory – selects the best available provider with automatic failover."""

from __future__ import annotations

import logging
from typing import Any

from app.providers.base_provider import TrainProvider
from app.providers.fallback_provider import FallbackProvider
from app.providers.irctc_provider import IRCTCProvider
from app.providers.ntes_provider import NTESProvider
from app.core.config import get_settings

logger = logging.getLogger("raillive.providers.factory")

_provider_instance: TrainProvider | None = None


def get_provider() -> TrainProvider:
    """Return a singleton provider instance.

    Priority:
      1. IRCTC RapidAPI (if RAPIDAPI_KEY is set)
      2. NTES provider (if NTES_API_KEY is set)
      3. Fallback simulated provider

    When a real API is configured, it is wrapped in a FailoverProvider that
    automatically falls back to simulated data on any error.
    """
    global _provider_instance
    if _provider_instance is not None:
        return _provider_instance

    settings = get_settings()
    rapidapi_key = getattr(settings, "rapidapi_key", "")
    ntes_key = getattr(settings, "ntes_api_key", "")

    fallback = FallbackProvider()

    if rapidapi_key:
        logger.info("Using IRCTC RapidAPI provider (live data) with failover")
        primary = IRCTCProvider(api_key=rapidapi_key)
        _provider_instance = FailoverProvider(primary=primary, fallback=fallback)
    elif ntes_key:
        logger.info("Using NTES provider (live data) with failover")
        primary = NTESProvider(api_key=ntes_key)
        _provider_instance = FailoverProvider(primary=primary, fallback=fallback)
    else:
        logger.info("No API key configured – using fallback provider (simulated data).")
        logger.info("To use real IRCTC data, set RAPIDAPI_KEY in .env")
        logger.info("Get a free key at: https://rapidapi.com/IRCTCAPI/api/irctc1")
        _provider_instance = fallback

    return _provider_instance


def reset_provider() -> None:
    """Reset the singleton so the next call to get_provider() re-evaluates config."""
    global _provider_instance
    _provider_instance = None


class FailoverProvider(TrainProvider):
    """Wraps a primary provider with automatic fallback on errors."""

    name = "failover"

    def __init__(self, primary: TrainProvider, fallback: TrainProvider | None = None):
        self.primary = primary
        self.fallback = fallback or FallbackProvider()

    async def get_live_status(self, train_number: str, date: str | None = None):
        try:
            return await self.primary.get_live_status(train_number, date)
        except Exception as exc:
            logger.warning("Primary provider failed for live_status(%s): %s. Using fallback.", train_number, exc)
            return await self.fallback.get_live_status(train_number, date)

    async def search_trains(self, from_station: str, to_station: str, date: str | None = None):
        try:
            return await self.primary.search_trains(from_station, to_station, date)
        except Exception as exc:
            logger.warning("Primary provider failed for search_trains: %s. Using fallback.", exc)
            return await self.fallback.search_trains(from_station, to_station, date)

    async def get_station_board(self, station_code: str):
        try:
            return await self.primary.get_station_board(station_code)
        except Exception as exc:
            logger.warning("Primary provider failed for station_board(%s): %s. Using fallback.", station_code, exc)
            return await self.fallback.get_station_board(station_code)

    async def get_route(self, train_number: str):
        try:
            return await self.primary.get_route(train_number)
        except Exception as exc:
            logger.warning("Primary provider failed for get_route(%s): %s. Using fallback.", train_number, exc)
            return await self.fallback.get_route(train_number)
