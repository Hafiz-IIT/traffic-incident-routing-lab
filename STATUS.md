# Status

## Implemented
- directed road graph
- base travel time
- incident delay penalties
- road closures
- Dijkstra rerouting
- optional live OSRM route-query adapter with a low-volume smoke test
- path reconstruction
- travel-time summary
- tests + CI
- examples + architecture/research docs

## Not claimed
- live traffic data or incident feeds
- Google/Mapbox routing
- emergency-service integration
- predictive ML
- real-city optimization

## Boundary
Synthetic incident graph only. A public OSRM road-route smoke test checks API reachability and route response shape; the first successful run is [CI run 52154872807](https://github.com/Hafiz-IIT/traffic-incident-routing-lab/actions/runs/52154872807). It does not provide live traffic or incident data. No GPS telemetry, emergency dispatch, or deployed city service is claimed.


## Time-dependent route oracle result

The new exhaustive simple-path oracle matched the time-dependent Dijkstra result on all 50 seeded five-node networks (maximum objective gap 7.1e-15 minutes). In the explicit waiting-vs-detour case, waiting 30 minutes for a closed 10-minute road produced a 40-minute arrival, beating the 50-minute two-road detour. [CI run 52158946049](https://github.com/Hafiz-IIT/traffic-incident-routing-lab/actions/runs/52158946049).

The oracle is limited to small synthetic networks and one incident window per selected road. It is not a production traffic forecast or real-time traffic validation.
