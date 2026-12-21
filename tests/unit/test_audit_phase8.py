"""Offline simulations. Trusted policy metadata is assumed, not predicted."""
import json
from unittest import TestCase
from unittest.mock import patch

from app.baseline.generation import Generator, validate
from scripts.control_phase8 import RUN_HASH, contexts
from scripts.audit_phase8 import build, CASEBOOK


def disposition(*, applicability, required, supplied, conflict=False):
    """Illustrative pre-generation gate using trusted metadata only."""
    if conflict or applicability == "unknown":
        return "review"
    if applicability == "absent":
        return "insufficient"
    if applicability != "verified":
        return "review"
    if required - supplied:
        return "clarify"
    return "continue"


class OfflineAudit(TestCase):
    def test_replay(self):
        body, counts = build()
        self.assertEqual(body, CASEBOOK.read_text(encoding="utf8"))
        self.assertEqual(counts, {"Both pass": 15, "Both fail": 11,
                                  "Improvement": 2, "Regression": 2})

    def test_distinguish_decode_from_post_decode(self):
        _, hits = next(contexts())
        gen = Generator(RUN_HASH)
        with patch.object(gen, "authorize", return_value=True), patch.object(gen, "request") as call:
            call.side_effect = json.JSONDecodeError("fixture", "", 0)
            result = gen.answer("synthetic", hits)
            self.assertEqual(result["error"], "invalid_response")
            self.assertNotIn("generation_ms", result)
            call.side_effect = None
            for reply in ({}, dict(status="clarify", answer="Missing", citations=[]),
                          dict(status="answer", answer="Statement", citations=[999])):
                call.return_value = (reply, 12, 4)
                result = gen.answer("synthetic", hits)
                self.assertEqual(result["error"], "invalid_response")
                self.assertIn("generation_ms", result)
                self.assertEqual(result["status"], "unavailable")

    def test_structure_does_not_establish_meaning(self):
        _, hits = next(contexts())
        value = dict(status="clarify", answer="Anything?", citations=[])
        self.assertEqual(validate(value, hits)["status"], "clarify")
        value.update(status="answer", answer="Allow and prohibit the same operation.", citations=[1])
        self.assertEqual(validate(value, hits)["status"], "answer")

    def test_gate_requires_authoritative_scope(self):
        inputs = dict(required={"region", "term"}, supplied={"region"})
        self.assertEqual(disposition(applicability="unknown", **inputs), "review")
        self.assertEqual(disposition(applicability="absent", **inputs), "insufficient")
        self.assertEqual(disposition(applicability="verified", **inputs), "clarify")
        inputs["supplied"].add("term")
        self.assertEqual(disposition(applicability="verified", **inputs), "continue")
        self.assertEqual(disposition(applicability="verified", conflict=True, **inputs), "review")
