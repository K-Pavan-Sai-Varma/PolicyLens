import unittest
from unittest.mock import patch

from app.phase8.selected import LOCK, selected_generator
from app.phase8.flow import answer
from scripts.verify_phase9 import verify, read, snapshot, sha, OUT
from scripts.control_phase8 import contexts, catalog_from_snapshot
from scripts.compare_model_phase8 import CANDIDATE


class Selected(unittest.TestCase):
    def test_only_model_differs(self):
        spec = read(LOCK)
        self.assertEqual(spec.pop("parent_lock_sha256"), verify())
        self.assertEqual(spec.pop("comparison_sha256_lf"),
                         sha((OUT/"model-120b.json").read_bytes().replace(b"\r\n", b"\n")))
        self.assertEqual(spec.pop("selection"), "EX-008E")
        self.assertEqual(spec.pop("comparison_commit"), "f2ff657")
        expected = snapshot()
        expected["generation"]["model"] = CANDIDATE
        self.assertEqual(spec, expected)
        self.assertEqual(selected_generator().model, CANDIDATE)

    def test_selected_flow_offline(self):
        catalog = catalog_from_snapshot()
        gen = selected_generator()
        records = read(OUT/"model-120b.json")["responses"]
        routes = {r["id"]: r for r in read(OUT/"clarification.json")["development_rows"]}
        with patch.object(gen, "authorize", return_value=True), patch.object(gen, "request") as mock:
            for row, hits in contexts():
                key = row["id"]
                record = records[key]
                mock.return_value = (dict(status=record["status"], answer=record["answer"],
                                          citations=record["cited_ranks"]), 0, 0)
                result = answer(row["question"], hits, catalog, gen)
                self.assertEqual(result["status"], record["status"])
                self.assertEqual(result["answer"], routes[key]["question"] or record["answer"])
            self.assertEqual(mock.call_count, 28)
