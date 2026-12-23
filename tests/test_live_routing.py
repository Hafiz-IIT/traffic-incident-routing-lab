import json
import unittest
from urllib.error import HTTPError

from live_routing import route


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


class LiveRoutingTests(unittest.TestCase):
    def test_parses_osrm_route_and_geojson(self):
        payload = {
            "code": "Ok",
            "routes": [{
                "distance": 1234.5,
                "duration": 345.6,
                "geometry": {"type": "LineString", "coordinates": [[80.1, 13.0], [80.2, 13.1]]},
                "legs": [{"distance": 1234.5, "duration": 345.6}],
            }],
        }
        def opener(request, timeout):
            self.assertIn("/route/v1/driving/80.1,13.0;80.2,13.1", request.full_url)
            return FakeResponse(payload)
        result = route(start_lon=80.1, start_lat=13.0, end_lon=80.2, end_lat=13.1, opener=opener)
        self.assertEqual(result.distance_m, 1234.5)
        self.assertEqual(result.duration_s, 345.6)
        self.assertEqual(result.geometry["type"], "LineString")

    def test_rejects_invalid_coordinates_and_http_scheme(self):
        with self.assertRaisesRegex(ValueError, "start_lat"):
            route(start_lon=0, start_lat=91, end_lon=1, end_lat=1)
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            route(start_lon=0, start_lat=0, end_lon=1, end_lat=1, base_url="http://example.test")

    def test_rejects_no_route_and_malformed_geometry(self):
        with self.assertRaisesRegex(ValueError, "non-Ok"):
            route(start_lon=0, start_lat=0, end_lon=1, end_lat=1, opener=lambda *a, **k: FakeResponse({"code": "NoRoute"}))
        payload = {"code": "Ok", "routes": [{"distance": 1, "duration": 1, "geometry": {"type": "Point"}}]}
        with self.assertRaisesRegex(ValueError, "LineString"):
            route(start_lon=0, start_lat=0, end_lon=1, end_lat=1, opener=lambda *a, **k: FakeResponse(payload))

    def test_retries_rate_limit(self):
        calls = {"n": 0}
        def opener(*args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 1:
                raise HTTPError("https://example.test", 429, "rate limited", {}, None)
            return FakeResponse({"code": "Ok", "routes": [{
                "distance": 10, "duration": 5,
                "geometry": {"type": "LineString", "coordinates": [[0, 0], [1, 1]]},
                "legs": [],
            }]})
        result = route(start_lon=0, start_lat=0, end_lon=1, end_lat=1, opener=opener, sleeper=lambda _: None)
        self.assertEqual(calls["n"], 2)
        self.assertEqual(result.distance_m, 10)


if __name__ == "__main__":
    unittest.main()
