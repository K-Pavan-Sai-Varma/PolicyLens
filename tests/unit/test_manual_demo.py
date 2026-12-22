import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.api import quota as demo
import httpx


class DemoTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name)/"test.db"
        self.enterContext(patch.object(demo, "LEDGER", path))
        self.enterContext(patch.object(demo, "today", return_value=demo.DEMO_DAY))
        self.clock = self.enterContext(patch.object(demo.time, "time", return_value=100))
        self.db = sqlite3.connect(path)
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE calls(day,ts,provider,model)")
        self.db.executemany("INSERT INTO calls VALUES (?,?,?,?)",
                            [(demo.DEMO_DAY, 1, "groq", demo.MODEL)] * 49)
        self.db.commit()

    def test_cap_and_cooldown_removal(self):
        for n in range(10):
            self.assertEqual(demo.reserve("test", 30, True)[1], 50+n)
            if n % 2:
                self.clock.return_value += 60
        with self.assertRaises(demo.Limited) as blocked:
            demo.reserve("test", 30, True)
        self.assertEqual(blocked.exception.code, "quota_demo")
        self.assertEqual(self.db.execute("SELECT count(*) FROM calls").fetchone()[0], 59)

    def test_token_limit_and_expiry(self):
        for _ in range(3):
            demo.reserve("x"*4000, 30, True)
            self.clock.return_value += 62
        self.assertRaises(demo.Limited, demo.reserve, "x"*4000, 30, True)
        with patch.object(demo, "today", return_value="2026-12-23"):
            self.assertRaises(demo.Limited, demo.reserve, "test", 30, True)

    def test_wait_for_tokens_without_spending_a_slot(self):
        demo.reserve("x"*4000, 30, True)
        self.clock.return_value += 17.3
        with self.assertRaises(demo.Limited) as blocked:
            demo.reserve("x"*4000, 30, True)
        self.assertEqual(blocked.exception.seconds, 43)
        self.clock.return_value = 160
        self.assertEqual(demo.reserve("x"*4000, 30, True)[1], 51)

    def test_normal_rpm_and_daily_cap(self):
        self.db.execute("DELETE FROM calls")
        self.db.commit()
        for i in range(10):
            demo.reserve("q", 11)
            self.db.execute("UPDATE api_usage SET tokens=100")
            self.db.commit()
        with self.assertRaises(demo.Limited) as blocked:
            demo.reserve("q", 11)
        self.assertEqual(blocked.exception.seconds, 60)
        self.clock.return_value += 60
        demo.reserve("q", 11)
        with self.assertRaises(demo.Limited) as blocked:
            demo.reserve("q", 11)
        self.assertIsNone(blocked.exception.seconds)
        self.assertEqual(blocked.exception.code, "quota_daily")

    def test_provider_wait_survives_restart(self):
        with patch.object(demo, "selected_generator") as factory:
            g = factory.return_value
            g.model, g.provider = demo.MODEL, "groq"
            original = g.request
            original.side_effect = httpx.HTTPStatusError(
                "limited", request=httpx.Request("POST", "https://example.test"),
                response=httpx.Response(429, headers={"Retry-After":"90"}))
            with self.assertRaises(demo.Limited) as blocked:
                demo.api_generator(demo=True).request(None, "q")
            self.assertEqual(blocked.exception.seconds, 90)
            original.assert_called_once()
            self.clock.return_value += 66
            with self.assertRaises(demo.Limited) as blocked:
                demo.reserve("q", 30, True)
            self.assertEqual(blocked.exception.seconds, 24)

    def test_settlement_and_timeout(self):
        with patch.object(demo, "selected_generator") as factory:
            g = factory.return_value
            g.model, g.provider = demo.MODEL, "groq"
            original = g.request
            original.side_effect = [({}, 1200, 50), TimeoutError()]
            client = demo.api_generator(demo=True)
            client.request(None, "test")
            self.clock.return_value += 62
            self.assertRaises(TimeoutError, client.request, None, "test")
            self.assertEqual(original.call_count, 2)
            rows = self.db.execute("SELECT tokens FROM demo_20261222 ORDER BY slot").fetchall()
            self.assertEqual(rows[0][0], 1250)
            self.assertGreater(rows[1][0], 1250)
