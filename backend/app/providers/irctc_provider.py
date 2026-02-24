"""IRCTC RapidAPI provider – fetches real-time Indian Railway data.

Uses the endpoints available in the user's subscription:
  - /api/v3/getLiveStation   – trains arriving/departing at a station
  - /api/v1/getTrainSchedule – full route with lat/lng per station
  - /api/v1/searchTrain      – search trains by name/number
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone, timedelta
from typing import Any

import httpx

from app.providers.base_provider import TrainProvider
from app.schemas.train import TrainStatus, StationStop

logger = logging.getLogger("raillive.providers.irctc")

_RAPIDAPI_HOST = "irctc1.p.rapidapi.com"
_BASE_URL = f"https://{_RAPIDAPI_HOST}"

# IST offset (UTC+5:30)
_IST = timezone(timedelta(hours=5, minutes=30))


def _mins_to_hhmm(total_minutes: int) -> str:
    """Convert minutes-from-midnight to HH:MM string."""
    h = (total_minutes // 60) % 24
    m = total_minutes % 60
    return f"{h:02d}:{m:02d}"


class IRCTCProvider(TrainProvider):
    """Real-time Indian Railway data via IRCTC RapidAPI.

    Available endpoints in this subscription:
      GET /api/v3/getLiveStation  – live station board
      GET /api/v1/getTrainSchedule – full route/schedule
      GET /api/v1/searchTrain – search train by name/number
    """

    name = "irctc"

    def __init__(self, api_key: str, timeout: float = 15.0):
        self.api_key = api_key
        self.timeout = timeout
        self._headers = {
            "x-rapidapi-key": api_key,
            "x-rapidapi-host": _RAPIDAPI_HOST,
        }

    async def _get(self, path: str, params: dict | None = None) -> dict:
        """Make an authenticated GET request to the IRCTC RapidAPI."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.get(
                    f"{_BASE_URL}{path}",
                    params=params or {},
                    headers=self._headers,
                )
                resp.raise_for_status()
                data = resp.json()
                if not data.get("status", False):
                    msg = data.get("message", "Unknown IRCTC API error")
                    logger.warning("IRCTC API returned error: %s", msg)
                    raise RuntimeError(f"IRCTC API: {msg}")
                return data
        except httpx.HTTPStatusError as exc:
            logger.error("IRCTC HTTP error %s for %s", exc.response.status_code, path)
            raise
        except httpx.RequestError as exc:
            logger.error("IRCTC request error for %s: %s", path, exc)
            raise

    # ── Live Train Status ────────────────────────────────────────────

    async def get_live_status(self, train_number: str, date_str: str | None = None) -> TrainStatus:
        """Build live status by combining schedule data with current time.

        Since the subscription doesn't include a direct liveTrainStatus endpoint,
        we fetch the full schedule (which includes lat/lng per station) and estimate
        the train's current position based on the timetable.
        """
        # Step 1: Get train info via searchTrain
        search_data = await self._get(
            "/api/v1/searchTrain",
            params={"query": train_number},
        )
        trains = search_data.get("data") or []
        train_info = None
        for t in trains:
            if t.get("train_number") == train_number:
                train_info = t
                break
        if not train_info and trains:
            train_info = trains[0]

        train_name = (train_info or {}).get("train_name", f"Train {train_number}")
        src_code = (train_info or {}).get("src_stn_code", "")
        src_name = (train_info or {}).get("src_stn_name", "")
        dst_code = (train_info or {}).get("dstn_stn_code", "")
        dst_name = (train_info or {}).get("dstn_stn_name", "")

        # Step 2: Try to get full schedule with lat/lng per station
        route: list[dict] = []
        try:
            schedule_data = await self._get(
                "/api/v1/getTrainSchedule",
                params={"trainNo": train_number},
            )
            route = (schedule_data.get("data") or {}).get("route") or []
        except Exception as exc:
            logger.warning("Schedule fetch failed (quota?), using search-only mode: %s", exc)

        if not route:
            # No schedule available – return status from searchTrain data
            return TrainStatus(
                train_number=train_number,
                train_name=train_name,
                current_station=src_name or "Unknown",
                current_station_code=src_code or "",
                delay_minutes=0,
                last_updated=datetime.now(_IST).isoformat(),
                status="Running",
                source_provider="irctc",
            )

        # Step 3: Determine current position by matching current IST time to schedule
        now_ist = datetime.now(_IST)
        current_minutes = now_ist.hour * 60 + now_ist.minute

        # Build list of stopping stations with their schedule minutes
        stops_only = [s for s in route if s.get("stop", False)]
        if not stops_only:
            stops_only = route  # if no stops marked, use all stations

        # Find the station the train is at or just passed
        current_stn = stops_only[0]  # default: source
        next_stn = stops_only[1] if len(stops_only) > 1 else None
        status_text = "Running"
        delay = 0

        # today_sta = minutes offset for today
        for i, stn in enumerate(stops_only):
            stn_time = stn.get("today_sta") or stn.get("sta_min") or 0
            # Handle multi-day: today_sta can be > 1440 for day 2+
            adjusted = stn_time % 1440
            if adjusted <= current_minutes:
                current_stn = stn
                if i + 1 < len(stops_only):
                    next_stn = stops_only[i + 1]
                else:
                    next_stn = None
            else:
                break

        station_name = current_stn.get("station_name", "Unknown")
        station_code = current_stn.get("station_code", "")

        # Check if train hasn't started yet or has completed journey
        first_dep = stops_only[0].get("std_min", 0) % 1440
        last_arr = stops_only[-1].get("sta_min", 0) % 1440 if stops_only[-1].get("sta_min") else 1440

        if current_minutes < first_dep:
            status_text = "Yet to Depart"
            station_name = stops_only[0].get("station_name", "Unknown")
            station_code = stops_only[0].get("station_code", "")
            current_stn = stops_only[0]
        elif next_stn is None:
            status_text = "Arrived at Destination"
        else:
            status_text = "Running"

        # Get coordinates
        lat = None
        lng = None
        try:
            lat = float(current_stn.get("lat", 0))
            lng = float(current_stn.get("lng", 0))
        except (ValueError, TypeError):
            pass

        # Estimate speed from distance between stations
        speed = None
        if next_stn:
            try:
                d1 = float(current_stn.get("distance_from_source", 0))
                d2 = float(next_stn.get("distance_from_source", 0))
                t1 = (current_stn.get("std_min") or current_stn.get("sta_min") or 0) % 1440
                t2 = (next_stn.get("sta_min") or next_stn.get("std_min") or 0) % 1440
                time_diff_h = max((t2 - t1) / 60, 0.1)
                speed = round((d2 - d1) / time_diff_h, 1)
            except (ValueError, TypeError, ZeroDivisionError):
                pass

        return TrainStatus(
            train_number=train_number,
            train_name=train_name,
            current_station=station_name,
            current_station_code=station_code,
            delay_minutes=delay,
            last_updated=datetime.now(_IST).isoformat(),
            status=status_text,
            lat=lat,
            lng=lng,
            speed_kmph=speed,
            source_provider="irctc",
        )

    # ── Train Search ─────────────────────────────────────────────────

    async def search_trains(self, from_station: str, to_station: str, date_str: str | None = None) -> list[dict[str, Any]]:
        """Search trains between two stations using getLiveStation."""
        data = await self._get(
            "/api/v3/getLiveStation",
            params={
                "fromStationCode": from_station.upper(),
                "toStationCode": to_station.upper(),
                "hours": "4",
            },
        )

        trains = data.get("data") or []
        results = []
        for t in trains:
            results.append({
                "train_number": t.get("trainNumber") or "",
                "train_name": t.get("trainName") or "",
                "from_station": from_station.upper(),
                "to_station": to_station.upper(),
                "departure": t.get("departureTime") or "",
                "arrival": t.get("arrivalTime") or "",
                "duration": "",
                "train_type": t.get("trainType") or "",
            })
        return results

    # ── Station Board ────────────────────────────────────────────────

    async def get_station_board(self, station_code: str) -> list[dict[str, Any]]:
        """Get arrivals/departures at a station using getLiveStation."""
        data = await self._get(
            "/api/v3/getLiveStation",
            params={
                "fromStationCode": station_code.upper(),
                "hours": "4",
            },
        )

        trains = data.get("data") or []
        board: list[dict[str, Any]] = []
        for t in trains:
            board.append({
                "train_number": t.get("trainNumber") or "",
                "train_name": t.get("trainName") or "",
                "scheduled_time": t.get("arrivalTime") or t.get("departureTime") or "",
                "expected_time": t.get("arrivalTime") or t.get("departureTime") or "",
                "delay_minutes": 0,
                "platform": None,
                "status": "On Time",
            })
        return board

    # ── Train Route / Schedule ───────────────────────────────────────

    async def get_route(self, train_number: str) -> list[StationStop]:
        """Get the full schedule/route of a train with real station coordinates."""
        data = await self._get(
            "/api/v1/getTrainSchedule",
            params={"trainNo": train_number},
        )

        body = data.get("data") or {}
        route_list = body.get("route") or []

        stops: list[StationStop] = []
        for s in route_list:
            # Only include stops where the train actually stops
            if not s.get("stop", True):
                continue

            sta_min = s.get("sta_min", 0)
            std_min = s.get("std_min", 0)
            halt = s.get("halt", 0)

            distance_raw = s.get("distance_from_source") or 0
            try:
                distance_km = int(float(distance_raw))
            except (ValueError, TypeError):
                distance_km = 0

            platform = s.get("platform_number")
            platform_str = str(platform) if platform and platform > 0 else None

            stops.append(StationStop(
                station_code=s.get("station_code") or "",
                station_name=s.get("station_name") or "",
                scheduled_arrival=_mins_to_hhmm(sta_min) if sta_min else None,
                scheduled_departure=_mins_to_hhmm(std_min) if std_min else None,
                actual_arrival=None,
                actual_departure=None,
                delay_minutes=0,
                distance_km=distance_km,
                platform=platform_str,
                halt_minutes=halt,
            ))
        return stops

    # ── Health Check ─────────────────────────────────────────────────

    async def health_check(self) -> bool:
        """Check if the IRCTC API is reachable by searching for a known train."""
        try:
            await self._get(
                "/api/v1/searchTrain",
                params={"query": "rajdhani"},
            )
            return True
        except Exception:
            return False
