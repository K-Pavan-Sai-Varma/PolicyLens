"""Regression checks for the offline artifact. Timings vary by machine."""
import unittest
from scripts.benchmark_clarification import evaluate, metrics, read, OUT


class RoutingReplay(unittest.TestCase):
    def test_measurements(self):
        actual = evaluate()
        recorded = read(OUT / "clarification.json")
        for report in (actual, recorded):
            times = report.pop("warm_route_ms")
            self.assertEqual(times["n"], 3000)
            self.assertGreaterEqual(times["p95"], times["median"])
        self.assertEqual(actual, recorded)
        self.assertEqual(len(actual["development_rows"]), 30)
        self.assertTrue(all(not row["field"] for row in actual["development_rows"]
                            if row["expected_behavior"] != "clarify"))
        self.assertEqual(actual["control_abstention_preserved"]["value"], 1)

    def test_wrong_selector_and_unnecessary_block(self):
        result = metrics([dict(expected="stage", field="category"),
                          dict(expected="", field="band"), dict(expected="", field="")])
        self.assertEqual(result["positive"]["value"], 0)
        self.assertEqual(result["decisions"]["value"], 1/3)
        self.assertEqual(result["false_clarification"]["value"], 1/2)
        self.assertEqual(result["unnecessary_blocks"]["value"], 1/3)
