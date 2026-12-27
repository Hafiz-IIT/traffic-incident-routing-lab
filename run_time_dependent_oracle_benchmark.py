"""Compare time-dependent Dijkstra with exhaustive simple-path oracle."""
from __future__ import annotations

import json
import random
import statistics
from pathlib import Path

from incident_timeline import Incident, TimedRoad, TimedRoadNetwork
from time_dependent_oracle import exhaustive_earliest_arrival, waiting_beats_detour_example


def _network(seed: int, node_count: int = 5, extra_edge_factor: int = 2) -> TimedRoadNetwork:
    rng = random.Random(seed * 2029 + node_count)
    nodes = [f"N{i}" for i in range(node_count)]
    roads = []
    pairs = [(a, b) for a, b in zip(nodes, nodes[1:])]
    for _ in range(node_count * extra_edge_factor):
        a, b = rng.sample(nodes, 2)
        if (a, b) not in pairs:
            pairs.append((a, b))
    for a, b in pairs:
        incidents = ()
        if rng.random() < 0.55:
            start = rng.uniform(0.0, 1.0)
            end = start + rng.uniform(0.1, 0.5)
            incidents = (Incident(
                start, end,
                delay_minutes=rng.uniform(0.0, 20.0),
                closed=rng.random() < 0.2,
            ),)
        roads.append(TimedRoad(a, b, rng.uniform(5.0, 30.0), incidents))
    return TimedRoadNetwork(roads)


def run_time_dependent_oracle_benchmark(seeds=range(50), node_count=5, extra_edge_factor=2):
    seed_list = list(seeds)
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seed_list):
        raise ValueError("seeds must be integers")
    if isinstance(node_count, bool) or not isinstance(node_count, int) or not 3 <= node_count <= 8:
        raise ValueError("node_count must be an integer from 3 to 8")
    if isinstance(extra_edge_factor, bool) or not isinstance(extra_edge_factor, int) or extra_edge_factor < 0:
        raise ValueError("extra_edge_factor must be non-negative")

    rows = []
    for seed in seed_list:
        network = _network(seed, node_count, extra_edge_factor)
        result = network.route_at("N0", f"N{node_count - 1}", hour=0.0)
        oracle = exhaustive_earliest_arrival(
            network, "N0", f"N{node_count - 1}", departure_hour=0.0
        )
        gap = result["travel_minutes"] - oracle["travel_minutes"]
        rows.append({
            "seed": seed,
            "path": result["path"],
            "oracle_path": oracle["path"],
            "travel_minutes": result["travel_minutes"],
            "oracle_travel_minutes": oracle["travel_minutes"],
            "driving_minutes": result["driving_minutes"],
            "waiting_minutes": result["waiting_minutes"],
            "oracle_waiting_minutes": oracle["waiting_minutes"],
            "objective_gap_minutes": gap,
            "matches_oracle": abs(gap) <= 1e-9,
        })
    example = waiting_beats_detour_example()
    return {
        "protocol": {
            "seeds": seed_list,
            "node_count": node_count,
            "extra_edge_factor": extra_edge_factor,
            "departure_hour": 0.0,
            "graph": "directed chain plus random directed roads with one finite incident window per selected road",
            "oracle": "exhaustive simple-path enumeration with event-boundary waiting at each road",
        },
        "summary": {
            "instances": len(rows),
            "oracle_match_rate": statistics.mean(float(row["matches_oracle"]) for row in rows),
            "mean_travel_minutes": statistics.mean(row["travel_minutes"] for row in rows),
            "mean_waiting_minutes": statistics.mean(row["waiting_minutes"] for row in rows),
            "max_absolute_objective_gap_minutes": max(abs(row["objective_gap_minutes"]) for row in rows),
        },
        "waiting_beats_detour_example": example,
        "per_instance": rows,
        "limitations": [
            "small synthetic directed networks only",
            "one incident window per selected road",
            "the oracle enumerates simple paths and is not intended for large road networks",
            "travel time is piecewise constant by incident state; within-edge incident onset is not modelled",
        ],
    }


if __name__ == "__main__":
    result = run_time_dependent_oracle_benchmark()
    output = Path("results/time_dependent_oracle_benchmark.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"summary": result["summary"],
                      "waiting_beats_detour_example": result["waiting_beats_detour_example"]},
                     indent=2, sort_keys=True))
