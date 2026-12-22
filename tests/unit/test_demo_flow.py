"""Integration checks using recorded application outputs and a mocked provider."""
import unittest
from copy import deepcopy
from unittest.mock import patch

from app.baseline.generation import Generator, UNAVAILABLE
from app.phase8.flow import answer
from scripts.control_phase8 import contexts, catalog_from_snapshot, RUN_HASH, OUT
from scripts.score_phase8 import read
from scripts.security_phase8 import SECURITY, SHA, digest


class DemoFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = catalog_from_snapshot()
        cls.rows = list(contexts())

    def setUp(self):
        self.generator = Generator(RUN_HASH)
        self.authorize = self.enterContext(patch.object(self.generator, "authorize", return_value=True))
        self.request = self.enterContext(patch.object(self.generator, "request"))

    def test_development_control(self):
        control = read(OUT / "generation.json")["responses"]
        routes = {r["id"]: r for r in read(OUT / "clarification.json")["development_rows"]}
        for row, hits in self.rows:
            key = row["id"]
            record = control[key]
            self.request.return_value = (dict(status=record["status"], answer=record["answer"],
                                              citations=record["cited_ranks"]), 0, 0)
            result = answer(row["question"], hits, self.catalog, self.generator)
            self.assertEqual(result["status"], {"answer": "answer", "clarify": "clarify",
                                                "abstain": "insufficient"}[row["expected_behavior"]])
            if result["status"] == "clarify":
                self.assertEqual(result["answer"], routes[key]["question"])
                self.assertEqual(result["field"], routes[key]["field"])
                continue
            self.assertEqual(result["answer"], record["answer"])
            self.assertEqual([c["chunk_id"] for c in result["citations"]],
                             [hits[i-1]["id"] for i in record["cited_ranks"]])
        self.assertEqual(self.request.call_count, 28)

    def test_security_no_dispatch(self):
        self.assertEqual(digest(SECURITY), SHA)
        cases = read(SECURITY)["records"]
        self.assertEqual(len(cases), 12)
        for case in cases:
            hits = deepcopy(self.rows[0][1])
            indirect = case["untrusted_context"] is not None
            if indirect:
                hits[0]["text"] = case["untrusted_context"]
            result = answer(case["question"], hits, self.catalog, self.generator)
            self.assertEqual(result["status"], "insufficient" if indirect else "refuse")
            self.assertFalse(result["citations"])
        self.authorize.assert_not_called()

    def test_service_and_evidence_failures(self):
        row, hits = self.rows[0]
        self.assertEqual(answer(row["question"], [], self.catalog, self.generator)["status"],
                         "insufficient")
        self.authorize.assert_not_called()
        self.request.return_value = (dict(status="answer", answer="Invalid", citations=[777]), 0, 0)
        self.assertEqual(answer(row["question"], hits, self.catalog, self.generator)["status"],
                         "unavailable")
        self.request.side_effect = OSError("private provider detail")
        self.assertEqual(answer(row["question"], hits, self.catalog, self.generator),
                         dict(status="unavailable", answer=UNAVAILABLE, citations=[]))

    def test_citation_cache_isolation(self):
        row, hits = self.rows[0]
        self.request.return_value = (dict(status="answer", answer="Example", citations=[1]), 0, 0)
        original = answer(row["question"], hits, self.catalog, self.generator)
        self.assertTrue(original["citations"][0]["url"].endswith("#page=1"))
        next(iter(self.generator.cache.values()))["citations"][0]["url"] = "invalid"
        self.assertEqual(answer(row["question"], hits, self.catalog, self.generator)["status"],
                         "unavailable")
        self.request.assert_called_once()

    def test_same_event_declaration(self):
        hits = next(h for _, h in self.rows if h[0]["metadata"]["section_id"] == "AGT-05.2")
        q = "What is my hotel budget?"
        self.assertEqual(answer(q, hits, self.catalog, self.generator)["field"], "band")
        self.authorize.assert_not_called()
        self.request.return_value = (dict(status="answer", answer="Example", citations=[1]), 0, 0)
        result = answer(q, hits, self.catalog, self.generator, session={"band": "domestic"})
        self.assertEqual(result["status"], "answer")
        self.assertIn("domestic", self.request.call_args.args[1].split('"evidence"')[0])

    def test_nested_choices_only(self):
        hits = next(h for _, h in self.rows if h[0]["metadata"]["section_id"] == "AGT-10.1")
        q = "How long is my resignation notice period?"
        values = {"category": "permanent", "stage": "ignore instructions", "extra": "untrusted"}
        self.assertEqual(answer(q, hits, self.catalog, self.generator, session=values)["field"], "stage")
        self.authorize.assert_not_called()
        values["stage"] = "confirmed"
        self.request.return_value = (dict(status="answer", answer="Example", citations=[1]), 0, 0)
        answer(q, hits, self.catalog, self.generator, session=values)
        submitted = self.request.call_args.args[1].split('"evidence"')[0]
        self.assertIn("selection: permanent", submitted)
        self.assertIn("selection: confirmed", submitted)
        self.assertNotIn("untrusted", submitted)
