import unittest

from run_time_dependent_oracle_benchmark import run_time_dependent_oracle_benchmark
from time_dependent_oracle import exhaustive_earliest_arrival, waiting_beats_detour_example
from incident_timeline import Incident, TimedRoad, TimedRoadNetwork


class TimeDependentOracleTests(unittest.TestCase):
    def test_waiting_for_road_reopening_beats_detour(self):
        result = waiting_beats_detour_example()
        self.assertTrue(result["waiting_beats_detour"])
        self.assertTrue(result["objective_match"])
        self.assertEqual(result["route_at"]["path"], ["A", "B"])
        self.assertEqual(result["route_at"]["waiting_minutes"], 30.0)
        self.assertEqual(result["route_at"]["travel_minutes"], 40.0)

    def test_exhaustive_oracle_matches_route_at_on_small_network(self):
        network = TimedRoadNetwork([
            TimedRoad("A", "B", 10, (Incident(0, 0.5, closed=True),)),
            TimedRoad("A", "C", 25),
            TimedRoad("C", "B", 25),
        ])
        result = network.route_at("A", "B", hour=0)
        oracle = exhaustive_earliest_arrival(network, "A", "B", departure_hour=0)
        self.assertAlmostEqual(result["travel_minutes"], oracle["travel_minutes"])
        self.assertEqual(result["path"], oracle["path"])

    def test_seeded_oracle_benchmark_matches_all_cases(self):
        result = run_time_dependent_oracle_benchmark(seeds=range(5), node_count=5)
        self.assertEqual(result["summary"]["oracle_match_rate"], 1.0)
        self.assertLessEqual(result["summary"]["max_absolute_objective_gap_minutes"], 1e-9)
        self.assertTrue(result["waiting_beats_detour_example"]["waiting_beats_detour"])

    def test_invalid_node_count_is_rejected(self):
        with self.assertRaises(ValueError):
            run_time_dependent_oracle_benchmark(seeds=[1, 2], node_count=2)


if __name__ == "__main__":
    unittest.main()
