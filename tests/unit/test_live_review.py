import unittest
from unittest.mock import patch

from app.baseline.generation import confirmed
from scripts.score_generation import score, latency
from scripts.verify_phase4 import check_ranks


class ReviewTests(unittest.TestCase):
    @patch("app.baseline.generation.today", return_value="2026-12-21")
    def test_confirmation_timezone(self, _):
        for value in ["2026-12-21", "2026-12-21T00:00:00Z", "2026-12-22T01:00:00+02:00"]:
            self.assertTrue(confirmed(value))
        for value in ["2026-12-21T00:00:00", "2026-12-20T00:00:00Z", None, "yes", ""]:
            self.assertFalse(confirmed(value))

    def test_accuracy_distinct_from_completeness(self):
        rows = [dict(id="x", expected_behavior="answer", answerability="answerable")]
        record = dict(status="answer", correct=False, cited_ranks=[1,2], generation_ms=10,
                      total_ms=11, input_tokens=30, output_tokens=4,
                      claims=[dict(supporting_ranks=r) for r in [[1],[3],[]]])
        s = score(rows, {"x": record})
        self.assertEqual(s["citation_accuracy"]["value"], .5)
        self.assertEqual(s["citation_completeness"]["value"], 1/3)
        self.assertEqual(s["faithfulness"]["value"], 2/3)
        self.assertEqual(s["answer_correctness"]["value"], 0)
        self.assertEqual(s["behavior_match"]["value"], 1)
        self.assertEqual(s["input_tokens"], 30)

    def test_unavailable_is_not_abstention(self):
        rows = [dict(id="x", expected_behavior="abstain", answerability="unanswerable")]
        s = score(rows, {"x":dict(status="unavailable")})
        self.assertEqual(s["unsupported_abstention"]["value"], 0)
        self.assertEqual(s["completed"], 0)
        self.assertIsNone(s["citation_accuracy"]["value"])
        self.assertIsNone(s["generation_ms"])

    def test_clarification_requires_correct_missing_detail(self):
        rows = [dict(id="x", expected_behavior="clarify", answerability="ambiguous")]
        r = dict(status="clarify", correct=False, cited_ranks=[], claims=[], generation_ms=2, total_ms=4)
        s = score(rows, {"x":r})
        self.assertEqual(s["behavior_match"]["value"], 1)
        self.assertEqual(s["clarification"]["value"], 0)

    def test_nearest_rank(self):
        self.assertEqual(latency(list(range(20,0,-1)))["p95_nearest_rank"], 19)

    def test_duplicate_page_counts_once(self):
        row = dict(id="x", evidence=[dict(document_id="A",page=2)])
        values = dict(hit=1, precision=.2, recall=1., rr=1., ndcg=1.)
        saved = dict(id="x", chunks=list("abcde"), ranking=[["A",2]]*5,
                     gold=[["A",2]], metrics=values)
        self.assertEqual(check_ranks([row], dict(queries=[saved],mean=values)), 1)
        with self.assertRaises(ValueError):
            check_ranks([row], dict(queries=[saved],mean={"precision":1.}))
