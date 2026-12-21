import unittest
from types import SimpleNamespace

from app.ingestion.layout import ExtractionError, normalize, reconstruct
from app.ingestion.pipeline import check_duplicates, parse_pdf


class LayoutTests(unittest.TestCase):
    def test_whitespace(self):
        self.assertEqual(normalize("  $25\t per \n night "), "$25 per night")

    def test_invalid_input(self):
        for data in [b"", b"%PDF-broken"]:
            with self.subTest(data=data), self.assertRaises(ExtractionError):
                parse_pdf(data, "AGT-01")

    def test_duplicates_ignore_section_number(self):
        pages = [dict(section_id=str(i), section_heading=str(i),
                      blocks=[dict(type="paragraph", text="Same body")]) for i in (1, 2)]
        with self.assertRaisesRegex(ExtractionError, "Duplicate"):
            check_duplicates([{"pages": pages}])

    def test_missing_cell(self):
        bands = [dict(fill=(1, 1, 1), rect=SimpleNamespace(width=100, y0=i, y1=i+10))
                 for i in range(0, 40, 10)]
        page = SimpleNamespace(rect=SimpleNamespace(width=100), get_drawings=lambda: bands)
        spans = [dict(bbox=(x, y, x+1, y+2), text=str(x+y), origin=(x, y+1))
                 for x in [0, 30, 60] for y in range(1, 40, 10)]
        self.assertEqual(reconstruct(page, spans)[1], ["11", "41", "71"])
        with self.assertRaisesRegex(ExtractionError, "Empty table cell"):
            reconstruct(page, spans[:-1])
