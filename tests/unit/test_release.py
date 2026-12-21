"""Offline controls for the audit. No held-out questions or answers used."""
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import verify_evaluation as release


class ReleaseTests(unittest.TestCase):
    def test_development_never_reads_other_splits(self):
        original = Path.open

        def restricted(path, *args, **kwargs):
            self.assertNotIn(path.name, {"held_out.json", "security.json", "security.schema.json"})
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", restricted):
            release.audit()

    def test_checksum(self):
        with patch.object(Path, "read_bytes", return_value=b"changed"):
            with self.assertRaisesRegex(ValueError, "Checksum"):
                release.audit()

    def test_schema(self):
        schema = release.load(release.DATA / "evaluation.schema.json")
        sample = release.load(release.DATA / "development.json")
        sample["records"][0]["evidence"][0]["page"] = True
        with self.assertRaisesRegex(ValueError, "page"):
            release.validate(sample, schema, "fixture")

    def test_misattributed_quote(self):
        pages = {("DEMO", 1): ["DEMO v2.0", "", "", "Section", "Original", "Footer"]}
        item = dict(document_id="DEMO", page=1, version="2.0", section="Section",
                    kind="text", quote="Changed", header=None)
        with self.assertRaisesRegex(ValueError, "quote"):
            release.verify_evidence(item, pages, "fixture")

    def test_repeated_intent(self):
        original = release.load

        def duplicate(path):
            data = original(path)
            if path.name == "development.json":
                data["records"][1]["intent"] = data["records"][0]["intent"]
            return data

        with patch.object(release, "load", duplicate):
            with self.assertRaisesRegex(ValueError, "Repeated decision"):
                release.audit()


if __name__ == "__main__":
    unittest.main()
