"""Abstract base class for all railway data providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.schemas.train import TrainStatus, StationStop


class TrainProvider(ABC):
    """Provider abstraction for real-time train data sources."""

    name: str = "base"

    @abstractmethod
    async def get_live_status(self, train_number: str, date: str | None = None) -> TrainStatus:
        """Fetch real-time running status for a train."""
        ...

    @abstractmethod
    async def search_trains(self, from_station: str, to_station: str, date: str | None = None) -> list[dict[str, Any]]:
        """Search trains between two stations."""
        ...

    @abstractmethod
    async def get_station_board(self, station_code: str) -> list[dict[str, Any]]:
        """Get arrivals/departures at a station."""
        ...

    @abstractmethod
    async def get_route(self, train_number: str) -> list[StationStop]:
        """Get full route with scheduled and actual times."""
        ...

    async def health_check(self) -> bool:
        """Check if the provider is reachable."""
        return True
