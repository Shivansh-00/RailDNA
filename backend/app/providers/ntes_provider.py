"""NTES (National Train Enquiry System) provider – scrapes/proxies real Indian Railway data."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

import httpx

from app.providers.base_provider import TrainProvider
from app.schemas.train import TrainStatus, StationStop

logger = logging.getLogger("raildna.providers.ntes")

# Publicly documented NTES/RailwayAPI-compatible endpoint
_BASE_URL = "https://indianrailapi.com/api/v2"


class NTESProvider(TrainProvider):
    """Real NTES-backed provider (uses proxy API when available)."""

    name = "ntes"

    def __init__(self, api_key: str | None = None, timeout: float = 10.0):
        self.api_key = api_key or ""
        self.timeout = timeout

    async def _get(self, path: str, params: dict | None = None) -> dict:
        headers = {"User-Agent": "RailLive/1.0"}
        if self.api_key:
            params = {**(params or {}), "apikey": self.api_key}
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.get(f"{_BASE_URL}{path}", params=params, headers=headers)
                resp.raise_for_status()
                return resp.json()
        except Exception as exc:
            logger.warning("NTES request failed for %s: %s", path, exc)
            raise

    async def get_live_status(self, train_number: str, date: str | None = None) -> TrainStatus:
        try:
            data = await self._get(f"/livetrainstatus/apikey/{self.api_key}/trainnumber/{train_number}")
            return self._parse_status(data, train_number)
        except Exception:
            raise

    async def search_trains(self, from_station: str, to_station: str, date: str | None = None) -> list[dict[str, Any]]:
        try:
            data = await self._get(
                f"/TrainBetweenStation/apikey/{self.api_key}/From/{from_station}/To/{to_station}"
            )
            trains = data.get("Trains", [])
            return [
                {
                    "train_number": t.get("TrainNo", ""),
                    "train_name": t.get("TrainName", ""),
                    "from_station": from_station,
                    "to_station": to_station,
                    "departure": t.get("DepartTime", ""),
                    "arrival": t.get("ArriveTime", ""),
                    "duration": t.get("Duration", ""),
                    "train_type": t.get("TrainType", ""),
                }
                for t in trains
            ]
        except Exception:
            return []

    async def get_station_board(self, station_code: str) -> list[dict[str, Any]]:
        try:
            data = await self._get(
                f"/StationBoard/apikey/{self.api_key}/StationCode/{station_code}"
            )
            return data.get("Trains", [])
        except Exception:
            return []

    async def get_route(self, train_number: str) -> list[StationStop]:
        try:
            data = await self._get(f"/TrainSchedule/apikey/{self.api_key}/TrainNumber/{train_number}")
            route = data.get("Route", [])
            return [
                StationStop(
                    station_code=s.get("StationCode", ""),
                    station_name=s.get("StationName", ""),
                    scheduled_arrival=s.get("ArrivalTime"),
                    scheduled_departure=s.get("DepartureTime"),
                    actual_arrival=None,
                    actual_departure=None,
                    delay_minutes=0,
                    distance_km=int(s.get("Distance", 0)),
                    platform=s.get("Platform"),
                    halt_minutes=int(s.get("HaltTime", 0)) if s.get("HaltTime") else 0,
                )
                for s in route
            ]
        except Exception:
            return []

    async def health_check(self) -> bool:
        try:
            await self._get("/")
            return True
        except Exception:
            return False

    @staticmethod
    def _parse_status(data: dict, train_number: str) -> TrainStatus:
        current = data.get("CurrentStation", {})
        return TrainStatus(
            train_number=train_number,
            train_name=data.get("TrainName", f"Train {train_number}"),
            current_station=current.get("StationName", "Unknown"),
            current_station_code=current.get("StationCode", ""),
            delay_minutes=int(data.get("Delay", 0)),
            last_updated=datetime.utcnow().isoformat(),
            status=data.get("TrainStatus", "Unknown"),
            lat=float(current.get("Latitude", 0)) or None,
            lng=float(current.get("Longitude", 0)) or None,
            speed_kmph=None,
            source_provider="ntes",
        )
