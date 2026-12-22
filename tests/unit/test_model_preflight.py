import unittest
from scripts.compare_model_phase8 import prepare


class ModelPreflight(unittest.TestCase):
    def test_original_prompt_and_model_only_pairing(self):
        report = prepare()
        self.assertEqual(len(report["candidate_request_hashes"]), 30)
        self.assertEqual(report["control_strict"]["value"], .56)
        self.assertEqual(report["control_overall"], 17)
        self.assertEqual(report["total_estimate"], 54806)
        self.assertEqual(report["proposed_ceiling"], 58751)
