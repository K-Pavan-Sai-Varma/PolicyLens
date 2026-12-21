import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

from app.ingestion import pipeline
from app.ingestion.layout import ExtractionError
from scripts.check_extraction import verify


class IngestionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pipeline.extract()

    def test_all_sources(self):
        self.assertEqual(len(verify(self.data)), 40)

    def test_repeatable(self):
        self.assertEqual(pipeline.encode(self.data), pipeline.encode(pipeline.extract()))

    def test_wrapped_headers_and_values(self):
        page = self.data["documents"][1]["pages"][1]
        t = page["blocks"][2]
        self.assertEqual(dict(zip(t["headers"], t["rows"][1], strict=True)), {
            "Scheduled time away": "More than two to five days",
            "Submit at least": "Five business days ahead", "Approval route": "Supervisor"})
        self.assertEqual(page["blocks"][4]["number"], 1)
        self.assertIn("HR may waive notice", page["blocks"][-1]["text"])

    def test_reject_wrong_page_and_order(self):
        bad = deepcopy(self.data)
        page = bad["documents"][0]["pages"][0]
        page["physical_page"] = 7
        with self.assertRaises(ExtractionError):
            verify(bad)
        page["physical_page"] = 1
        page["blocks"].reverse()
        with self.assertRaises(ExtractionError):
            verify(bad)

    def test_unapproved_pdf(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            for code in list(pipeline.APPROVED) + ["extra"]:
                (root / (code + ".pdf")).touch()
            with patch.object(pipeline, "POLICIES", root), self.assertRaises(ExtractionError):
                pipeline.discover()

    def test_atomic_failure(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / "snapshot.json"
            output.write_bytes(b"prior")
            with patch.object(pipeline, "OUTPUT", output), patch.object(
                    pipeline.os, "replace", side_effect=PermissionError), self.assertRaises(PermissionError):
                pipeline.publish(self.data)
            self.assertEqual(output.read_bytes(), b"prior")
            self.assertEqual(list(output.parent.iterdir()), [output])
