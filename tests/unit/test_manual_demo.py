"""Offline coverage of the local journal and shared generation adapter."""

from contextlib import closing
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from app.api import quota


def failure(status):
    return httpx.HTTPStatusError(
        "test",
        request=httpx.Request("POST", "https://example.invalid"),
        response=httpx.Response(status, headers={"Retry-After": "90"}),
    )


class Providers(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(quota, "LEDGER", Path(root) / "usage.db"))
        self.enterContext(
            patch.dict(os.environ, GROQ_API_KEY="primary", GEMINI_API_KEY="secondary")
        )
        self.send = self.enterContext(
            patch.object(quota.Generator, "request", autospec=True)
        )

    def ask(self):
        g = quota.api_generator()
        return g.request(g.authorize(), "same evidence")

    def test_primary_and_no_switch_on_other_errors(self):
        self.send.side_effect = [
            ({}, 100, 4),
            failure(401),
            failure(503),
            TimeoutError(),
            ValueError(),
        ]
        self.ask()
        for error in (
            httpx.HTTPStatusError,
            httpx.HTTPStatusError,
            TimeoutError,
            ValueError,
        ):
            self.assertRaises(error, self.ask)
        self.assertEqual(
            [c.args[0].provider for c in self.send.call_args_list], ["groq"] * 5
        )

    def test_quota_and_persistent_cooldown(self):
        self.send.side_effect = [
            failure(429),
            ({"status": "insufficient"}, 15, 2),
            failure(429),
        ]
        self.ask()
        self.assertEqual(
            self.send.call_args_list[1].args[0].model, "gemini-3.1-flash-lite"
        )
        for _ in range(2):
            with self.assertRaises(quota.Limited) as blocked:
                self.ask()
            self.assertEqual(blocked.exception.code, "quota_exhausted")
        self.assertEqual(
            [c.args[1:] for c in self.send.call_args_list],
            [(key, "same evidence") for key in ("primary", "secondary", "secondary")],
        )
        with closing(sqlite3.connect(quota.LEDGER)) as db:
            self.assertEqual(
                db.execute("SELECT provider FROM calls ORDER BY rowid").fetchall(),
                [("groq",), ("gemini",), ("gemini",)],
            )

    def test_no_switch_on_local_size_limit(self):
        with self.assertRaises(quota.Limited):
            quota.api_generator().request("fixture", "x" * 9000)
        self.send.assert_not_called()

    def test_fallback_does_not_bypass_citations(self):
        self.send.side_effect = [
            failure(429),
            ({"status": "answer", "answer": "Invalid", "citations": [9]}, 12, 5),
        ]
        result = quota.api_generator().answer(
            "example",
            [
                dict(
                    id="a",
                    metadata={"version": "1", "effective_date": "2026-01-01"},
                    text="Example",
                )
            ],
        )
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["citations"], [])

    def test_no_artificial_daily_limit(self):
        quota.check_window([(100, 100, None)] * 59, 1000, 100)
