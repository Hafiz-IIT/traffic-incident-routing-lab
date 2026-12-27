"""Exhaustive simple-path oracle for time-dependent earliest-arrival routing."""
from __future__ import annotations

import math

from incident_timeline import Incident, TimedRoad, TimedRoadNetwork


def _oracle_edge_arrival(road: TimedRoad, available_hour: float):
    candidates = {available_hour}
    for incident in road.incidents:
        if incident.start_hour >= available_hour:
            candidates.add(incident.start_hour)
        if incident.end_hour >= available_hour:
            candidates.add(incident.end_hour)
    best = None
    for entry in sorted(candidates):
        active = [incident for incident in road.incidents if incident.start_hour <= entry < incident.end_hour]
        if any(incident.closed for incident in active):
            continue
        driving_minutes = road.base_minutes + sum(incident.delay_minutes for incident in active)
        arrival = entry + driving_minutes / 60.0
        if not math.isfinite(arrival):
            raise OverflowError("oracle edge arrival is not finite")
        candidate = (entry, arrival, driving_minutes)
        if best is None or arrival < best[1]:
            best = candidate
    return best


def exhaustive_earliest_arrival(
    network: TimedRoadNetwork, start: str, goal: str, *, departure_hour: float
) -> dict:
    """Enumerate every simple path; waiting is allowed at each node."""
    if not isinstance(network, TimedRoadNetwork):
        raise TypeError("network must be a TimedRoadNetwork")
    if not isinstance(start, str) or not start or not isinstance(goal, str) or not goal:
        raise ValueError("start and goal must be non-empty strings")
    if isinstance(departure_hour, bool) or not isinstance(departure_hour, (int, float)) or not math.isfinite(departure_hour):
        raise ValueError("departure_hour must be finite")
    if start == goal:
        return {"path": [start], "arrival_hour": float(departure_hour),
                "travel_minutes": 0.0, "driving_minutes": 0.0, "waiting_minutes": 0.0}

    best = None

    def visit(node, current_hour, path, driving_total, waiting_total):
        nonlocal best
        if node == goal:
            total = driving_total + waiting_total
            candidate = {
                "path": list(path),
                "arrival_hour": current_hour,
                "travel_minutes": total,
                "driving_minutes": driving_total,
                "waiting_minutes": waiting_total,
            }
            if best is None or (candidate["arrival_hour"], tuple(candidate["path"])) < (
                best["arrival_hour"], tuple(best["path"])
            ):
                best = candidate
            return
        for road in network.adj.get(node, []):
            if road.end in path:
                continue
            edge = _oracle_edge_arrival(road, current_hour)
            if edge is None:
                continue
            entry, arrival, driving = edge
            wait = max(0.0, (entry - current_hour) * 60.0)
            visit(
                road.end, arrival, path + [road.end],
                driving_total + driving, waiting_total + wait,
            )

    visit(start, float(departure_hour), [start], 0.0, 0.0)
    if best is None:
        raise ValueError("no route available")
    return best


def waiting_beats_detour_example() -> dict:
    network = TimedRoadNetwork([
        TimedRoad("A", "B", 10, (Incident(0, 0.5, closed=True),)),
        TimedRoad("A", "C", 25),
        TimedRoad("C", "B", 25),
    ])
    result = network.route_at("A", "B", hour=0)
    oracle = exhaustive_earliest_arrival(network, "A", "B", departure_hour=0)
    return {
        "route_at": result,
        "oracle": oracle,
        "waiting_beats_detour": result["path"] == ["A", "B"] and result["waiting_minutes"] == 30,
        "objective_match": abs(result["travel_minutes"] - oracle["travel_minutes"]) <= 1e-9,
    }
