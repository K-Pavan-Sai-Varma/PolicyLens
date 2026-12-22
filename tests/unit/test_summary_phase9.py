import json
import unittest
from xml.etree import ElementTree

from scripts.summary_phase9 import DEST, artifacts


class Summary(unittest.TestCase):
    def test_development_only(self):
        files = artifacts()
        for name, body in files.items():
            self.assertEqual((DEST/name).read_text(encoding="utf8"), body)
            if name.endswith(".svg"):
                ElementTree.fromstring(body)
        data = json.loads(files["development.json"])
        self.assertIsNone(data["final_integrated_live"])
        self.assertEqual([s["complete"]["numerator"] for s in data["retrieval"].values()],
                         [22, 22, 27, 27, 27, 26])
        self.assertEqual([s["excerpts"]["numerator"] for s in data["retrieval"].values()],
                         [39, 40, 45, 45, 45, 44])
        selected = data["historical_live_generation"]["Selected"]
        self.assertEqual(selected["overall"]["value"], .7)
        self.assertEqual(selected["answer_correctness"]["denominator"], 25)
        self.assertEqual(selected["clarification"]["numerator"], 1)
        self.assertEqual(selected["total_tokens"], 42595)
