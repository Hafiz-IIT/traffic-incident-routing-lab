"""Read-only OpenStreetMap OSRM routing adapter.

The public OSRM demo server provides baseline road-network routes. It is not a
live-traffic feed, has no production SLA, and must not be treated as a
high-volume production routing dependency.
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict, dataclass
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


DEFAULT_BASE_URL = "https://router.project-osrm.org"


@dataclass(frozen=True)
class RouteResult:
    distance_m: float
    duration_s: float
    geometry: dict[str, Any]
    legs: list[dict[str, Any]]
    source_url: str


def _coordinate(value: float, *, minimum: float, maximum: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return float(value)


def route(
    *,
    start_lon: float,
    start_lat: float,
    end_lon: float,
    end_lat: float,
    base_url: str = DEFAULT_BASE_URL,
    timeout: float = 20.0,
    retries: int = 2,
    opener: Callable[..., Any] = urlopen,
    sleeper: Callable[[float], None] = time.sleep,
) -> RouteResult:
    """Request a driving route between WGS84 coordinates."""
    start_lon = _coordinate(start_lon, minimum=-180, maximum=180, name="start_lon")
    end_lon = _coordinate(end_lon, minimum=-180, maximum=180, name="end_lon")
    start_lat = _coordinate(start_lat, minimum=-90, maximum=90, name="start_lat")
    end_lat = _coordinate(end_lat, minimum=-90, maximum=90, name="end_lat")
    if timeout <= 0 or retries < 0:
        raise ValueError("timeout must be positive and retries non-negative")
    if not base_url.startswith("https://"):
        raise ValueError("base_url must use HTTPS")
    coordinates = f"{start_lon},{start_lat};{end_lon},{end_lat}"
    query = urlencode({"overview": "simplified", "geometries": "geojson", "steps": "false"})
    url = f"{base_url.rstrip('/')}/route/v1/driving/{coordinates}?{query}"
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "traffic-incident-routing-lab/0.2"})
    payload = None
    for attempt in range(retries + 1):
        try:
            with opener(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            break
        except HTTPError as exc:
            retryable = exc.code == 429 or 500 <= exc.code < 600
            if not retryable or attempt >= retries:
                raise
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            delay = float(retry_after) if retry_after and retry_after.isdigit() else min(2 ** attempt, 8)
            sleeper(delay)
        except (URLError, TimeoutError, json.JSONDecodeError):
            if attempt >= retries:
                raise
            sleeper(min(2 ** attempt, 8))
    if not isinstance(payload, dict) or payload.get("code") != "Ok":
        raise ValueError(f"OSRM returned a non-Ok response: {payload!r}")
    routes = payload.get("routes")
    if not isinstance(routes, list) or not routes or not isinstance(routes[0], dict):
        raise ValueError("OSRM response did not contain a route")
    selected = routes[0]
    geometry = selected.get("geometry")
    if not isinstance(geometry, dict) or geometry.get("type") != "LineString":
        raise ValueError("OSRM response did not contain GeoJSON LineString geometry")
    distance = selected.get("distance")
    duration = selected.get("duration")
    if not isinstance(distance, (int, float)) or not isinstance(duration, (int, float)):
        raise ValueError("OSRM route is missing numeric distance or duration")
    legs = selected.get("legs", [])
    if not isinstance(legs, list):
        raise ValueError("OSRM legs field must be a list")
    return RouteResult(float(distance), float(duration), geometry, legs, url)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-lon", type=float, required=True)
    parser.add_argument("--start-lat", type=float, required=True)
    parser.add_argument("--end-lon", type=float, required=True)
    parser.add_argument("--end-lat", type=float, required=True)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()
    result = route(
        start_lon=args.start_lon,
        start_lat=args.start_lat,
        end_lon=args.end_lon,
        end_lat=args.end_lat,
        base_url=args.base_url,
    )
    print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    main()
