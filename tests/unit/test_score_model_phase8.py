import unittest

from scripts.score_model_phase8 import OUT, paired, read


class PairedModels(unittest.TestCase):
    def test_identity(self):
        data = read(OUT / "generation.json")["responses"]
        report = paired(data)
        self.assertEqual(report["before"], report["after"])
        self.assertEqual(report["before"]["overall"]["numerator"], 17)
        self.assertEqual(report["before"]["overall"]["denominator"], 30)
        self.assertEqual(report["before"]["answer_correctness"]["denominator"], 25)
        self.assertEqual(report["before"]["validation"]["value"], 1)
        self.assertEqual(report["before"]["total_tokens"], 42080)

    def test_missing_pair_rejected(self):
        data = read(OUT / "generation.json")["responses"]
        data.popitem()
        with self.assertRaises(ValueError):
            paired(data)
