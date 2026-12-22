import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from contextlib import closing
import unittest

from scripts.live_model_phase8 import reserve, today, CANDIDATE, LIMIT, run


class Limits(unittest.TestCase):
    @patch('scripts.live_model_phase8.CHECKPOINT')
    def test_no_quota(self, checkpoint):
        checkpoint.exists.return_value = False
        for requests, tokens in [(29, LIMIT), (30, LIMIT-1)]:
            with self.assertRaises(ValueError):
                run(today(), requests, tokens)

    def test_one_use(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"db"
            with closing(sqlite3.connect(path)) as db:
                db.execute("CREATE TABLE calls(day, ts, provider, model)")
                db.execute("INSERT INTO calls VALUES ('prior',0,'groq','old')")
                db.commit()
                saved = set()
                for n in range(30):
                    reserve(path, today(), str(n), 100*n+1, saved)
                    with self.assertRaises(ValueError):
                        reserve(path, today(), "other", 100*n+100, saved)
                    saved.add(str(n))
                    with self.assertRaises(ValueError):
                        reserve(path, today(), str(n), 100*n+100, saved)
                with self.assertRaises(ValueError):
                    reserve(path, today(), "extra", 4000, saved)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM calls").fetchone()[0], 31)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM calls WHERE model=?",
                                            (CANDIDATE,)).fetchone()[0], 30)
