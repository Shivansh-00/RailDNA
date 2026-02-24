"""Live train service – orchestrates provider calls, caching, and delay prediction."""

from __future__ import annotations

import json
import logging
from typing import Any

import redis.asyncio as aioredis

from app.core.config import get_settings
from app.providers.factory import get_provider
from app.schemas.train import TrainStatus, StationStop

logger = logging.getLogger("raillive.services.live_train")
settings = get_settings()

# Use async Redis to avoid blocking the event loop (critical for WebSocket handlers)
_redis: aioredis.Redis = aioredis.from_url(settings.redis_url, decode_responses=True)

CACHE_TTL_LIVE = 30  # 30 seconds for live status
CACHE_TTL_SEARCH = 300  # 5 minutes for search results
CACHE_TTL_ROUTE = 600  # 10 minutes for route info


class LiveTrainService:
    """High-level service for live train operations with async Redis caching."""

    def __init__(self):
        self.provider = get_provider()

    async def get_live_status(self, train_number: str, date: str | None = None) -> TrainStatus:
        cache_key = f"raillive:status:{train_number}:{date or 'today'}"
        try:
            cached = await _redis.get(cache_key)
            if cached:
                return TrainStatus.model_validate_json(cached)
        except Exception as exc:
            logger.debug("Cache read failed: %s", exc)

        status = await self.provider.get_live_status(train_number, date)
        try:
            await _redis.setex(cache_key, CACHE_TTL_LIVE, status.model_dump_json())
        except Exception as exc:
            logger.debug("Cache write failed: %s", exc)
        return status

    async def search_trains(self, from_station: str, to_station: str, date: str | None = None) -> list[dict[str, Any]]:
        cache_key = f"raillive:search:{from_station}:{to_station}:{date or 'today'}"
        try:
            cached = await _redis.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as exc:
            logger.debug("Cache read failed: %s", exc)

        results = await self.provider.search_trains(from_station, to_station, date)
        try:
            await _redis.setex(cache_key, CACHE_TTL_SEARCH, json.dumps(results))
        except Exception as exc:
            logger.debug("Cache write failed: %s", exc)
        return results

    async def get_station_board(self, station_code: str) -> list[dict[str, Any]]:
        cache_key = f"raillive:board:{station_code}"
        try:
            cached = await _redis.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as exc:
            logger.debug("Cache read failed: %s", exc)

        board = await self.provider.get_station_board(station_code)
        try:
            await _redis.setex(cache_key, CACHE_TTL_LIVE, json.dumps(board))
        except Exception as exc:
            logger.debug("Cache write failed: %s", exc)
        return board

    async def get_route(self, train_number: str) -> list[StationStop]:
        cache_key = f"raillive:route:{train_number}"
        try:
            cached = await _redis.get(cache_key)
            if cached:
                return [StationStop.model_validate(s) for s in json.loads(cached)]
        except Exception as exc:
            logger.debug("Cache read failed: %s", exc)

        route = await self.provider.get_route(train_number)
        try:
            await _redis.setex(cache_key, CACHE_TTL_ROUTE, json.dumps([s.model_dump() for s in route]))
        except Exception as exc:
            logger.debug("Cache write failed: %s", exc)
        return route

    async def get_popular_trains(self) -> list[TrainStatus]:
        """Return live status for a curated set of popular Indian trains."""
        popular = ["12301", "12951", "12627", "12621", "12309", "22691", "12723", "12625", "12003", "12259"]
        statuses = []
        for tn in popular:
            try:
                status = await self.get_live_status(tn)
                statuses.append(status)
            except Exception as exc:
                logger.warning("Failed to get status for %s: %s", tn, exc)
        return statuses

    async def provider_health(self) -> dict[str, Any]:
        healthy = await self.provider.health_check()
        return {
            "provider": self.provider.name,
            "healthy": healthy,
        }
