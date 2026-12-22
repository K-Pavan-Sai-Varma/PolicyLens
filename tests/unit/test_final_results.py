import unittest
from xml.etree import ElementTree
from scripts.chart_final_phase9 import DEST, chart, read


class FinalResults(unittest.TestCase):
    def test_report_consistency(self):
        data = read(DEST/"final.json")
        g = data["integrated"]
        self.assertEqual(g["attempted"], data["local_decisions"] + data["api_attempts"])
        self.assertEqual(g["generation_ms"]["n"], data["api_attempts"])
        self.assertEqual(g["end_to_end_ms"]["n"], g["attempted"])
        self.assertEqual(g["input_tokens"] + g["output_tokens"], g["total_tokens"])
        self.assertLessEqual(g["total_tokens"], 40000)
        self.assertEqual(data["retries"], 0)
        outcomes = [g[k] for k in ("answer_correctness", "clarification", "unsupported_abstention")]
        for k in ("numerator", "denominator"):
            self.assertEqual(sum(s[k] for s in outcomes), g["overall"][k])
        for group in (g, data["retrieval"], data):
            for s in group.values():
                if isinstance(s, dict) and "numerator" in s:
                    self.assertAlmostEqual(s["value"], s["numerator"]/s["denominator"])
        self.assertEqual(chart(), (DEST/"final.svg").read_text(encoding="utf8"))
        ElementTree.fromstring(chart())
