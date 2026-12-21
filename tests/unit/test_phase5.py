import unittest

from app.phase5.scoring import covered, evidence_flags, pages
from app.phase5.splitting import windows
from scripts.evaluate_baseline import development
from scripts.run_phase5 import distribution, PLAN


class Coverage(unittest.TestCase):
    def test_gaps(self):
        body = "one two three"
        for intervals in [[(4, 13), (0, 3)], [(0, 7), (4, 13)]]:
            self.assertTrue(covered(body, (0, 13), intervals))
        self.assertFalse(covered(body, (0, 13), [(0, 3), (8, 13)]))

    def test_all_quotes_unique_including_table_and_steps(self):
        source = pages()
        count = 0
        for row in development():
            hits = [dict(document_id=e["document_id"], page=e["page"], start=0, end=100000)
                    for e in row["evidence"]]
            flags = evidence_flags(row, hits, source)
            self.assertTrue(all(flags))
            self.assertFalse(any(evidence_flags(row, [], source)))
            count += len(flags)
        self.assertEqual(count, 45)

    def test_limit(self):
        enc = type("Short", (), {"limit": 128})()
        with self.assertRaisesRegex(ValueError, "budget"):
            list(windows(next(iter(pages().values())), enc, 192, 0, "fixed"))

    def test_distribution(self):
        self.assertEqual(distribution(range(1, 21))["p95"], 19)
        self.assertEqual(PLAN["control"], ["fixed", 192, 0, "L6", False])

    def test_repeated_tail(self):
        from unittest.mock import patch
        page = {"section_heading": "Rule", "blocks": [{"type":"paragraph","text":"days. five days."}]}
        enc = type("Short", (), {"limit":224})()
        pieces = [("Rule\ndays. five", []), ("Rule\ndays.", [])]
        with patch("app.phase5.splitting.split_page", return_value=pieces):
            self.assertEqual(list(windows(page, enc, 224, 0, "fixed")), [(0,10), (11,16)])
