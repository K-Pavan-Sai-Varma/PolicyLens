"""No database or external model is contacted."""

import os
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from app.api.hosted import build
from app.api.postgres import LedgerUnavailable
from app.api.quota import api_generator, Limited, Exhausted, token_bound, check_window


class Hosted(unittest.TestCase):
    def setUp(self):
        self.enterContext(
            patch.dict(
                os.environ,
                POLICYLENS_LIVE="true",
                GROQ_API_KEY="fixture",
                GEMINI_API_KEY="fixture",
            )
        )

    def test_no_fallback(self):
        with patch("app.api.hosted.Ledger.ready", side_effect=LedgerUnavailable):
            self.assertRaises(RuntimeError, build)
        ledger = Mock()
        ledger.reserve.side_effect = LedgerUnavailable
        with (
            patch("app.api.quota.reserve") as local,
            patch("app.baseline.generation.Generator.request") as provider,
        ):
            g = api_generator(ledger=ledger, session=uuid4())
            self.assertRaises(LedgerUnavailable, g.request, g.authorize(), "text")
            provider.assert_not_called()
            local.assert_not_called()

    def test_settlement(self):
        ledger = Mock()
        session = uuid4()
        with patch(
            "app.baseline.generation.Generator.request", return_value=({}, 100, 22)
        ) as provider:
            g = api_generator(ledger=ledger, session=session)
            g.request(g.authorize(), "text")
            ledger.reserve.assert_called_once_with(token_bound("text"), session, "groq")
            ledger.settle.assert_called_once_with(
                ledger.reserve.return_value, tokens=122, wait=None
            )
            provider.assert_called_once()

    def test_rolling_limits_cross_midnight(self):
        now = 100000
        self.assertRaises(Limited, check_window, [(now - 1, 7900, None)], now, 200)
        check_window([(now - 60, 7900, None)], now, 200)
        for n, cost in ((100, 1), (29, 7000)):
            with self.assertRaises(Limited) as blocked:
                check_window([(now - 3600, cost, None)] * n, now, 100)
            self.assertIsInstance(blocked.exception, Exhausted if n == 100 else Limited)
