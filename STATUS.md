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
Synthetic incident graph only. A public OSRM road-route smoke test checks API reachability and route response shape; it does not provide live traffic or incident data. No GPS telemetry, emergency dispatch, or deployed city service is claimed.
