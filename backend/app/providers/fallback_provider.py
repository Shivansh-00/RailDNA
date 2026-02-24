"""Fallback provider: generates realistic simulated Indian Railway data when live APIs are unavailable."""

from __future__ import annotations

import hashlib
import math
import random
from datetime import datetime, timedelta
from typing import Any

from app.providers.base_provider import TrainProvider
from app.schemas.train import TrainStatus, StationStop

# Realistic Indian Railway dataset
_TRAINS: dict[str, dict] = {
    "12301": {"name": "Howrah Rajdhani Express", "from": "HWH", "to": "NDLS", "type": "Rajdhani", "via": ["HWH", "DHN", "GAY", "MGS", "ALD", "CNB", "NDLS"]},
    "12302": {"name": "New Delhi Rajdhani Express", "from": "NDLS", "to": "HWH", "type": "Rajdhani", "via": ["NDLS", "CNB", "ALD", "MGS", "GAY", "DHN", "HWH"]},
    "12951": {"name": "Mumbai Rajdhani Express", "from": "MMCT", "to": "NDLS", "type": "Rajdhani", "via": ["MMCT", "BRC", "RTM", "NAD", "KOTA", "MTJ", "NDLS"]},
    "12952": {"name": "New Delhi Rajdhani Express", "from": "NDLS", "to": "MMCT", "type": "Rajdhani", "via": ["NDLS", "MTJ", "KOTA", "NAD", "RTM", "BRC", "MMCT"]},
    "12259": {"name": "Sealdah Duronto Express", "from": "SDAH", "to": "NDLS", "type": "Duronto", "via": ["SDAH", "DHN", "MGS", "CNB", "NDLS"]},
    "12627": {"name": "Karnataka Express", "from": "SBC", "to": "NDLS", "type": "SuperFast", "via": ["SBC", "GTL", "SC", "NGP", "BPL", "AGC", "NDLS"]},
    "12621": {"name": "Tamil Nadu Express", "from": "MAS", "to": "NDLS", "type": "SuperFast", "via": ["MAS", "RU", "BZA", "NGP", "BPL", "AGC", "NDLS"]},
    "12309": {"name": "Rajdhani Express (Patna)", "from": "RJPB", "to": "NDLS", "type": "Rajdhani", "via": ["RJPB", "DNR", "MGS", "ALD", "CNB", "NDLS"]},
    "12rajPatna": {"name": "Patna Rajdhani", "from": "PNBE", "to": "NDLS", "type": "Rajdhani", "via": ["PNBE", "DNR", "DDU", "ALD", "CNB", "NDLS"]},
    "22691": {"name": "Bengaluru Rajdhani Express", "from": "SBC", "to": "NDLS", "type": "Rajdhani", "via": ["SBC", "GTL", "SC", "NGP", "BPL", "AGC", "NDLS"]},
    "12723": {"name": "Telangana Express", "from": "SC", "to": "NDLS", "type": "SuperFast", "via": ["SC", "KZJ", "NGP", "BPL", "AGC", "NDLS"]},
    "12625": {"name": "Kerala Express", "from": "TVC", "to": "NDLS", "type": "SuperFast", "via": ["TVC", "ERS", "CBE", "SA", "NGP", "BPL", "AGC", "NDLS"]},
    "12431": {"name": "Trivandrum Rajdhani", "from": "TVC", "to": "NDLS", "type": "Rajdhani", "via": ["TVC", "ERS", "CBE", "SA", "NGP", "BPL", "NDLS"]},
    "12245": {"name": "Shatabdi Express (HWH-NDLS)", "from": "HWH", "to": "NDLS", "type": "Shatabdi", "via": ["HWH", "DHN", "GAY", "NDLS"]},
    "12003": {"name": "Lucknow Shatabdi", "from": "NDLS", "to": "LJN", "type": "Shatabdi", "via": ["NDLS", "CNB", "LJN"]},
}

_STATIONS: dict[str, dict] = {
    "NDLS": {"name": "New Delhi", "lat": 28.6419, "lng": 77.2195},
    "HWH": {"name": "Howrah Junction", "lat": 22.5839, "lng": 88.3428},
    "MMCT": {"name": "Mumbai Central", "lat": 18.9712, "lng": 72.8197},
    "MAS": {"name": "Chennai Central", "lat": 13.0827, "lng": 80.2707},
    "SBC": {"name": "KSR Bengaluru", "lat": 12.9784, "lng": 77.5715},
    "SC": {"name": "Secunderabad", "lat": 17.4344, "lng": 78.5013},
    "PNBE": {"name": "Patna Junction", "lat": 25.6075, "lng": 85.1379},
    "RJPB": {"name": "Rajendra Nagar (Patna)", "lat": 25.5872, "lng": 85.0888},
    "LJN": {"name": "Lucknow Junction", "lat": 26.8327, "lng": 80.9188},
    "CNB": {"name": "Kanpur Central", "lat": 26.4554, "lng": 80.3484},
    "ALD": {"name": "Prayagraj Junction", "lat": 25.4362, "lng": 81.8432},
    "MGS": {"name": "Mughal Sarai Junction", "lat": 25.2797, "lng": 83.1105},
    "GAY": {"name": "Gaya Junction", "lat": 24.7914, "lng": 85.0002},
    "DHN": {"name": "Dhanbad Junction", "lat": 23.7957, "lng": 86.4304},
    "BPL": {"name": "Bhopal Junction", "lat": 23.2689, "lng": 77.4124},
    "NGP": {"name": "Nagpur Junction", "lat": 21.1458, "lng": 79.0882},
    "BRC": {"name": "Vadodara Junction", "lat": 22.3195, "lng": 73.2044},
    "RTM": {"name": "Ratlam Junction", "lat": 23.3204, "lng": 75.0383},
    "AGC": {"name": "Agra Cantt", "lat": 27.1575, "lng": 78.0081},
    "KOTA": {"name": "Kota Junction", "lat": 25.1802, "lng": 75.8648},
    "MTJ": {"name": "Mathura Junction", "lat": 27.4728, "lng": 77.6742},
    "TVC": {"name": "Thiruvananthapuram Central", "lat": 8.4877, "lng": 76.9520},
    "ERS": {"name": "Ernakulam Junction", "lat": 9.9816, "lng": 76.2999},
    "CBE": {"name": "Coimbatore Junction", "lat": 11.0017, "lng": 76.9673},
    "GTL": {"name": "Guntakal Junction", "lat": 15.1632, "lng": 77.3713},
    "BZA": {"name": "Vijayawada Junction", "lat": 16.5193, "lng": 80.6174},
    "KZJ": {"name": "Kazipet Junction", "lat": 17.9836, "lng": 79.5438},
    "DDU": {"name": "Pt Deen Dayal Upadhyaya Jn", "lat": 25.2797, "lng": 83.1105},
    "DNR": {"name": "Danapur", "lat": 25.6268, "lng": 84.9881},
    "RU": {"name": "Renigunta Junction", "lat": 13.6462, "lng": 79.5133},
    "NAD": {"name": "Nadiad Junction", "lat": 22.6918, "lng": 72.8625},
    "SA": {"name": "Salem Junction", "lat": 11.6606, "lng": 78.1527},
    "SDAH": {"name": "Sealdah", "lat": 22.5726, "lng": 88.3733},
}


def _deterministic_seed(train_number: str) -> int:
    """Create a time-bucketed deterministic seed so the same train shows consistent data within a 30-second window."""
    bucket = int(datetime.utcnow().timestamp()) // 30
    return int(hashlib.md5(f"{train_number}:{bucket}".encode()).hexdigest()[:8], 16)


def _interpolate_position(stations: list[dict], progress: float) -> tuple[float, float]:
    """Interpolate lat/lng along the route based on progress 0–1."""
    if not stations:
        return 20.5937, 78.9629  # Center of India
    idx = progress * (len(stations) - 1)
    i = int(idx)
    frac = idx - i
    if i >= len(stations) - 1:
        return stations[-1]["lat"], stations[-1]["lng"]
    s1, s2 = stations[i], stations[i + 1]
    return s1["lat"] + frac * (s2["lat"] - s1["lat"]), s1["lng"] + frac * (s2["lng"] - s1["lng"])


class FallbackProvider(TrainProvider):
    """Generates realistic simulated data for development and when live APIs fail."""

    name = "fallback"

    async def get_live_status(self, train_number: str, date: str | None = None) -> TrainStatus:
        seed = _deterministic_seed(train_number)
        rng = random.Random(seed)

        train_info = _TRAINS.get(train_number)
        if not train_info:
            # Generate plausible data for unknown trains
            train_info = {
                "name": f"Express {train_number}",
                "from": "NDLS",
                "to": "MMCT",
                "type": "SuperFast",
                "via": ["NDLS", "MTJ", "KOTA", "BRC", "MMCT"],
            }

        via_codes = train_info["via"]
        via_stations = [_STATIONS.get(c, {"name": c, "lat": 22.0, "lng": 78.0}) for c in via_codes]

        # Simulate progress along the route
        progress = rng.uniform(0.05, 0.95)
        current_idx = int(progress * (len(via_codes) - 1))
        current_code = via_codes[min(current_idx, len(via_codes) - 1)]
        current_station_info = _STATIONS.get(current_code, {"name": current_code, "lat": 22.0, "lng": 78.0})

        lat, lng = _interpolate_position(via_stations, progress)

        # Realistic delay distribution: most trains on time, some delayed
        delay_weights = [0] * 40 + list(range(1, 16)) + list(range(15, 61, 5)) + list(range(60, 181, 30))
        delay = rng.choice(delay_weights)

        statuses = ["On Time", "Running Late", "Arrived", "Departed", "Yet to Depart"]
        if delay == 0:
            status = "On Time"
        elif delay < 15:
            status = "Running Late"
        elif progress > 0.9:
            status = rng.choice(["Arrived", "Running Late"])
        else:
            status = "Running Late"

        speed = rng.uniform(40, 130) if status in ("On Time", "Running Late") else 0

        return TrainStatus(
            train_number=train_number,
            train_name=train_info["name"],
            current_station=current_station_info["name"],
            current_station_code=current_code,
            delay_minutes=delay,
            last_updated=datetime.utcnow().isoformat(),
            status=status,
            lat=round(lat, 4),
            lng=round(lng, 4),
            speed_kmph=round(speed, 1),
            source_provider="fallback",
        )

    async def search_trains(self, from_station: str, to_station: str, date: str | None = None) -> list[dict[str, Any]]:
        results = []
        for num, info in _TRAINS.items():
            via = info["via"]
            if from_station.upper() in via and to_station.upper() in via:
                fi = via.index(from_station.upper())
                ti = via.index(to_station.upper())
                if fi < ti:
                    base_hour = (int(hashlib.md5(num.encode()).hexdigest()[:4], 16) % 20) + 4
                    dur_hours = abs(ti - fi) * 3 + random.randint(0, 4)
                    results.append({
                        "train_number": num,
                        "train_name": info["name"],
                        "from_station": from_station.upper(),
                        "to_station": to_station.upper(),
                        "departure": f"{base_hour % 24:02d}:{random.choice(['00','15','30','45'])}",
                        "arrival": f"{(base_hour + dur_hours) % 24:02d}:{random.choice(['00','15','30','45'])}",
                        "duration": f"{dur_hours}h {random.randint(0,59)}m",
                        "train_type": info["type"],
                    })
        # Always return some results
        if not results:
            for num in list(_TRAINS.keys())[:3]:
                info = _TRAINS[num]
                results.append({
                    "train_number": num,
                    "train_name": info["name"],
                    "from_station": from_station.upper(),
                    "to_station": to_station.upper(),
                    "departure": f"{random.randint(5,22):02d}:00",
                    "arrival": f"{random.randint(6,23):02d}:30",
                    "duration": f"{random.randint(4,18)}h {random.randint(0,59)}m",
                    "train_type": info["type"],
                })
        return results

    async def get_station_board(self, station_code: str) -> list[dict[str, Any]]:
        code = station_code.upper()
        station_info = _STATIONS.get(code, {"name": code})
        seed = _deterministic_seed(code)
        rng = random.Random(seed)

        board = []
        for num, info in _TRAINS.items():
            if code in info["via"]:
                delay = rng.choice([0, 0, 0, 5, 10, 15, 30, 45])
                hour = rng.randint(0, 23)
                board.append({
                    "train_number": num,
                    "train_name": info["name"],
                    "scheduled_time": f"{hour:02d}:{rng.choice(['00','15','30','45'])}",
                    "expected_time": f"{(hour + delay // 60) % 24:02d}:{(int(rng.choice(['0','15','30','45'])) + delay % 60) % 60:02d}",
                    "delay_minutes": delay,
                    "platform": rng.randint(1, 8),
                    "status": "On Time" if delay == 0 else "Delayed",
                })
        return board[:10]

    async def get_route(self, train_number: str) -> list[StationStop]:
        train_info = _TRAINS.get(train_number, {
            "via": ["NDLS", "CNB", "ALD", "MGS", "HWH"],
        })
        via = train_info["via"]
        stops = []
        cumulative_km = 0
        base_time = datetime.utcnow().replace(hour=6, minute=0, second=0, microsecond=0)

        for i, code in enumerate(via):
            station_info = _STATIONS.get(code, {"name": code})
            dist = random.randint(80, 250) if i > 0 else 0
            cumulative_km += dist
            scheduled_arr = base_time + timedelta(hours=i * 2.5)
            scheduled_dep = scheduled_arr + timedelta(minutes=random.choice([2, 5, 10, 15]))
            delay = random.choice([0, 0, 0, 0, 5, 10, 15, 20])

            stops.append(StationStop(
                station_code=code,
                station_name=station_info.get("name", code),
                scheduled_arrival=scheduled_arr.strftime("%H:%M") if i > 0 else None,
                scheduled_departure=scheduled_dep.strftime("%H:%M") if i < len(via) - 1 else None,
                actual_arrival=(scheduled_arr + timedelta(minutes=delay)).strftime("%H:%M") if i > 0 else None,
                actual_departure=(scheduled_dep + timedelta(minutes=delay)).strftime("%H:%M") if i < len(via) - 1 else None,
                delay_minutes=delay,
                distance_km=cumulative_km,
                platform=str(random.randint(1, 8)),
                halt_minutes=random.choice([2, 5, 10, 15]) if 0 < i < len(via) - 1 else 0,
            ))
        return stops

    async def health_check(self) -> bool:
        return True
