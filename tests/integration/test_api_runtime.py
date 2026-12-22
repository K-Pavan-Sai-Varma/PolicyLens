import unittest
from tempfile import TemporaryDirectory
from app.api.runtime import Runtime, QuestionTooLong
from scripts.control_phase8 import contexts


class FrozenRanking(unittest.TestCase):
    def test_real_cpu_search_and_token_limit(self):
        with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            engine = Runtime(folder)
            self.assertEqual(len(engine.documents), 10)
            for row, expected in contexts():
                self.assertEqual(engine.search(row["question"]), expected)
            with self.assertRaises(QuestionTooLong):
                engine.search("word " * 257)
