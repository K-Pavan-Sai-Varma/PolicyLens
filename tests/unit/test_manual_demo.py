import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import manual_demo as demo


class DemoTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name)/"test.db"
        self.enterContext(patch.object(demo, "LEDGER", path))
        self.enterContext(patch.object(demo, "today", return_value=demo.DAY))
        self.clock = self.enterContext(patch.object(demo.time, "time", return_value=100))
        self.db = sqlite3.connect(path)
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE calls(day,ts,provider,model)")
        self.db.executemany("INSERT INTO calls VALUES (?,?,?,?)",
                            [(demo.DAY, 1, "groq", demo.MODEL)] * 49)
        self.db.commit()

    def test_cap_and_cooldown(self):
        for n in range(10):
            self.assertEqual(demo.reserve("test"), 50+n)
            self.assertRaises(ValueError, demo.reserve, "test")
            self.clock.return_value += 62
        self.assertRaises(ValueError, demo.reserve, "test")
        self.assertEqual(self.db.execute("SELECT count(*) FROM calls").fetchone()[0], 59)

    def test_token_limit_and_expiry(self):
        for _ in range(3):
            demo.reserve("x"*4000)
            self.clock.return_value += 62
        self.assertRaises(ValueError, demo.reserve, "x"*4000)
        with patch.object(demo, "today", return_value="2026-12-23"):
            self.assertRaises(ValueError, demo.reserve, "test")

    def test_settlement_and_timeout(self):
        with patch.object(demo, "selected_generator") as factory:
            g = factory.return_value
            g.model, g.provider = demo.MODEL, "groq"
            original = g.request
            original.side_effect = [({}, 1200, 50), TimeoutError()]
            client = demo.demo_generator()
            client.request(None, "test")
            self.clock.return_value += 62
            self.assertRaises(TimeoutError, client.request, None, "test")
            self.assertEqual(original.call_count, 2)
            rows = self.db.execute("SELECT tokens FROM demo_20261222 ORDER BY slot").fetchall()
            self.assertEqual(rows[0][0], 1250)
            self.assertGreater(rows[1][0], 1250)
