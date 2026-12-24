from __future__ import annotations

from dataclasses import dataclass
import heapq
from math import inf, isfinite


@dataclass(frozen=True)
class Incident:
    start_hour: float
    end_hour: float
    delay_minutes: float = 0.0
    closed: bool = False

    def __post_init__(self) -> None:
        for name, value in (("start_hour", self.start_hour), ("end_hour", self.end_hour),
                            ("delay_minutes", self.delay_minutes)):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
                raise ValueError(f"{name} must be finite")
        if self.start_hour < 0 or self.end_hour <= self.start_hour or self.delay_minutes < 0:
            raise ValueError("incident interval must be positive and delay non-negative")
        if not isinstance(self.closed, bool):
            raise ValueError("closed must be boolean")

    def active(self, hour: float) -> bool:
        return self.start_hour <= hour < self.end_hour


@dataclass(frozen=True)
class TimedRoad:
    start: str
    end: str
    base_minutes: float
    incidents: tuple[Incident, ...] = ()

    def __post_init__(self) -> None:
        if not self.start or not self.end:
            raise ValueError("road endpoints must be non-empty")
        if isinstance(self.base_minutes, bool) or not isinstance(self.base_minutes, (int, float)) or not isfinite(self.base_minutes) or self.base_minutes <= 0:
            raise ValueError("base_minutes must be finite and positive")

    def state_at(self, hour: float) -> tuple[bool, float]:
        closed = False
        delay = 0.0
        for incident in self.incidents:
            if incident.active(hour):
                closed = closed or incident.closed
                delay += incident.delay_minutes
        return closed, self.base_minutes + delay


class TimedRoadNetwork:
    def __init__(self, roads: list[TimedRoad]):
        self.roads = list(roads)

    def route_at(self, start: str, goal: str, *, hour: float) -> dict:
        if not isinstance(start, str) or not start or not isinstance(goal, str) or not goal:
            raise ValueError("start and goal must be non-empty node names")
        if isinstance(hour, bool) or not isinstance(hour, (int, float)) or not isfinite(hour) or hour < 0:
            raise ValueError("hour must be finite and non-negative")
        adj: dict[str, list[tuple[str, float]]] = {}
        for road in self.roads:
            adj.setdefault(road.start, []).append(road)

        dist = {start: 0.0}
        prev: dict[str, str] = {}
        queue = [(0.0, start)]

        while queue:
            cost, node = heapq.heappop(queue)
            if cost != dist.get(node):
                continue
            if node == goal:
                break
            for road in adj.get(node, []):
                # Incident state is evaluated when the traveler reaches the road,
                # not once globally at departure. This supports incidents that
                # begin or end while a multi-leg trip is in progress.
                arrival_hour = hour + cost / 60.0
                closed, minutes = road.state_at(arrival_hour)
                if closed:
                    continue
                candidate = cost + minutes
                if candidate < dist.get(road.end, inf):
                    dist[road.end] = candidate
                    prev[road.end] = node
                    heapq.heappush(queue, (candidate, road.end))

        if goal not in dist:
            raise ValueError("no route available")

        path = [goal]
        node = goal
        while node != start:
            node = prev[node]
            path.append(node)
        path.reverse()
        return {"path": path, "travel_minutes": dist[goal], "departure_hour": hour, "arrival_hour": hour + dist[goal] / 60.0}
