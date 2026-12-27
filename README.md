# Traffic Incident Routing Lab

<p align="center"><strong>Routing Through Changing Road Conditions</strong><br/><sub>Closures and delay incidents become explicit state, not hidden assumptions.</sub></p>

<p align="center"><img src="https://img.shields.io/badge/status-reproducible%20simulation-blue" alt="Simulation"/> <img src="https://img.shields.io/badge/focus-dynamic%20routing-orange" alt="Dynamic routing"/></p>

## Question

**When an incident changes the network, how should a route change—and can we explain why?**

```
Road graph
   +
Incident timeline
   ↓
Effective travel time / closure
   ↓
Shortest-path rerouting
   ↓
Path + travel-time explanation
```

## Try it

```bash
python traffic_incident_routing_lab.py
python -m unittest discover -s tests -v
```

`incident_timeline.py` supports time-bounded delays and closures and routes the network at a requested hour.

## Implemented

- directed road graph
- base travel times
- incident delay penalties
- time-bounded closures
- Dijkstra rerouting
- optional live OSRM route-query adapter (public demo endpoint, no API key)
- explicit unreachable handling
- deterministic CI

## Research boundary

A simulation laboratory, not a live traffic service or city-scale routing engine. The optional OSRM smoke test checks road-route API connectivity only; it does not supply live congestion or incident intelligence.

Related: [Logistics Optimization Lab](https://github.com/Hafiz-IIT/logistics-optimization-lab)


## Time-dependent oracle validation

A new exhaustive simple-path oracle (with waiting at incident event boundaries) matched the time-dependent Dijkstra route on all 50 seeded five-node synthetic networks; maximum objective gap was 7.1e-15 minutes. In the explicit waiting-vs-detour example, waiting 30 minutes for a closed 10-minute road yielded a 40-minute trip, beating the 50-minute detour. [CI run 52158946049](https://github.com/Hafiz-IIT/traffic-incident-routing-lab/actions/runs/52158946049).

This oracle is for tiny synthetic networks only. It does not establish real-time traffic forecast quality or production routing reliability.
