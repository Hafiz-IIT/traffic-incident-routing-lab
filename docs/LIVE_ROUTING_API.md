# Live road-network routing adapter (OSRM)

The `live_routing.py` module calls the OSRM Route API against OpenStreetMap road-network data. It accepts WGS84 coordinates and returns route distance, estimated duration, GeoJSON LineString geometry, legs, and the exact source URL.

## Run

```bash
python live_routing.py --start-lon 80.2707 --start-lat 13.0827 --end-lon 80.2425 --end-lat 13.0569
python -m unittest discover -s tests -v
```

## API contract

- Endpoint: `https://router.project-osrm.org/route/v1/driving/{lon,lat};{lon,lat}`
- Authentication: none for the public demo service.
- Output: route distance in metres, duration in seconds, and optional route geometry.
- The client validates coordinates, HTTPS, response code, route presence, geometry type and numeric distance/duration. It uses a bounded timeout and retries rate-limit/server/transient failures.
- Official API documentation: https://project-osrm.org/docs/v5.24.0/api/#route-service

## Operational boundary

This is a real road-network routing API integration, but it is **not a live-traffic API**. Returned duration is based on the underlying routing profile/data and does not automatically include current congestion, closures, customs delays, carrier tariffs, or fleet constraints. The repository's incident simulator remains a separate layer; a future integration must explicitly map validated incident feeds onto the returned road graph.

The public OSRM demo endpoint is shared infrastructure with no production SLA. Use it for low-volume experiments only. A deployed system needs a managed provider or self-hosted OSRM instance, provider-specific rate limits, monitoring, and a documented data refresh process.
