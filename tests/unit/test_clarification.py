import unittest
from scripts.control_phase8 import catalog_from_snapshot, OUT
from scripts.clarification_cases import CASES
from scripts.score_phase8 import read
from app.phase8.clarification import route


class Routing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = catalog_from_snapshot()
        data = read(OUT.parent / "phase6/search.json")
        cls.sections = {m["section_id"]: [k] for k, m in zip(data["keys"], data["metadata"])}

    def test_trusted_source_only(self):
        with self.assertRaises(ValueError):
            route(self.catalog, ["invented"], "How much can I spend on meals?")
        for hits in ([], self.sections["AGT-02.3"]):
            self.assertFalse(route(self.catalog, hits, "How much can I spend on meals?").field)

    def test_optional_attributes_and_ephemeral_context(self):
        keys = self.sections["AGT-05.2"]
        query = "What is my room limit?"
        self.assertEqual(route(self.catalog, keys, query, {"stage": "confirmed"}).field, "band")
        details = {"band": "international"}
        self.assertFalse(route(self.catalog, keys, query, details).field)
        self.assertEqual(details, {"band": "international"})
        self.assertEqual(route(self.catalog, keys, query).field, "band")

    def test_minimum_disclosure(self):
        for section, query, attributes, _ in CASES:
            result = route(self.catalog, self.sections[section], query, attributes)
            if result.field:
                self.assertIn(result.source, self.sections[section])
                self.assertEqual(result.question.count("?"), 1)
                self.assertNotRegex(result.question.lower(), "diagnosis|passport|address|name|symptoms")
                self.assertIn(result.field, {"band", "category", "stage", "absence", "period"})

    def test_nested_condition(self):
        keys = self.sections["AGT-10.1"]
        query = "How long is my notice period?"
        self.assertEqual(route(self.catalog, keys, query).field, "category")
        self.assertEqual(route(self.catalog, keys, query, {"category": "permanent"}).field, "stage")
        self.assertFalse(route(self.catalog, keys, query, {"category": "intern"}).field)

    def test_different_policy_versions(self):
        keys = self.sections["AGT-05.3"]
        self.assertEqual(route(self.catalog, keys, "When is my expense claim due?").field, "period")
        for stamp in ("2025-12-31", "2026-01-01"):
            q = f"I returned {stamp}. When is my expense claim due?"
            self.assertFalse(route(self.catalog, keys, q).field)
