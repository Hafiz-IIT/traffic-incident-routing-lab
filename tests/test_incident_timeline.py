import unittest

from incident_timeline import Incident, TimedRoad, TimedRoadNetwork


class IncidentTimelineTests(unittest.TestCase):
    def test_active_incident_changes_route(self):
        network = TimedRoadNetwork([
            TimedRoad("A", "B", 5, (Incident(8, 10, delay_minutes=10),)),
            TimedRoad("A", "C", 7),
            TimedRoad("C", "B", 2),
        ])
        self.assertEqual(network.route_at("A", "B", hour=9)["path"], ["A", "C", "B"])
        self.assertEqual(network.route_at("A", "B", hour=11)["path"], ["A", "B"])

    def test_invalid_incident_intervals_and_road_costs_are_rejected(self):
        with self.assertRaises(ValueError):
            Incident(10, 8)
        with self.assertRaises(ValueError):
            Incident(8, 10, delay_minutes=float("nan"))
        with self.assertRaises(ValueError):
            TimedRoad("A", "B", 0)

    def test_invalid_query_hour_is_rejected(self):
        network = TimedRoadNetwork([TimedRoad("A", "B", 1)])
        with self.assertRaises(ValueError):
            network.route_at("A", "B", hour=float("inf"))

    def test_active_closure_removes_road(self):
        network = TimedRoadNetwork([
            TimedRoad("A", "B", 1, (Incident(8, 10, closed=True),)),
            TimedRoad("A", "C", 2),
            TimedRoad("C", "B", 2),
        ])
        self.assertEqual(network.route_at("A", "B", hour=9)["travel_minutes"], 4)


    def test_later_leg_uses_its_own_arrival_time(self):
        network = TimedRoadNetwork([
            TimedRoad("A", "B", 40),
            TimedRoad("B", "D", 5, (Incident(9.5, 10.5, delay_minutes=30),)),
            TimedRoad("B", "C", 10),
            TimedRoad("C", "D", 5),
        ])
        result = network.route_at("A", "D", hour=9)
        self.assertEqual(result["path"], ["A", "B", "C", "D"])
        self.assertAlmostEqual(result["arrival_hour"], 9 + 55 / 60)


if __name__ == "__main__":
    unittest.main()
