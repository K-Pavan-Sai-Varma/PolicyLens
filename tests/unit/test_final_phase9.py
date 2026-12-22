import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.final_phase9 import DAY, reserve


class Reservations(unittest.TestCase):
    def test_once_and_cap(self):
        with TemporaryDirectory() as folder:
            db = Path(folder)/"test.db"
            with sqlite3.connect(db) as c:
                c.execute("CREATE TABLE calls(day, ts, provider, model)")
                c.executemany("INSERT INTO calls VALUES (?, ?, 'groq', 'previous')",
                              [(DAY,i) for i in range(30)])
            c.close()
            with self.assertRaises(ValueError):
                reserve(db, DAY, 40, 0, [], "fixture")
            for i in range(20):
                reserve(db, DAY, 100*(i+1), i, range(i), "fixture")
                with self.assertRaises(ValueError):
                    reserve(db, DAY, 100*(i+2), i, range(i+1), "fixture")
            with self.assertRaises(ValueError):
                reserve(db, DAY, 3000, 20, range(20), "fixture")
            with sqlite3.connect(db) as c:
                self.assertEqual(c.execute("SELECT COUNT(*) FROM calls").fetchone()[0], 50)
            c.close()
