"""Guard the paired review against denominator and alignment drift."""
from copy import deepcopy
import unittest

from scripts.score_prompt_phase8 import FROZEN, development, paired, read


class PairedReview(unittest.TestCase):
    def test_identity_and_denominators(self):
        control = read(FROZEN)
        report = paired(development(), control["responses"])
        self.assertEqual(report["before"], report["after"])
        self.assertEqual(report["phase4_strict"], dict(numerator=15, denominator=25, value=.6))
        self.assertEqual(report["after"]["answer_correctness"],
                         dict(numerator=14, denominator=25, value=.56))
        self.assertEqual(report["after"]["clarification"]["denominator"], 2)
        self.assertEqual(report["after"]["unsupported_abstention"]["denominator"], 3)

    def test_reject_missing_or_invalid_support(self):
        records = deepcopy(read(FROZEN)["responses"])
        records["DEV-001"]["claims"][0]["supporting_ranks"] = [5]
        with self.assertRaises(ValueError):
            paired(development(), records)
        records.pop("DEV-001")
        with self.assertRaises(ValueError):
            paired(development(), records)
