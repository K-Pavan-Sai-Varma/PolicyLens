import os
import tempfile
import unittest
from unittest.mock import patch

from app.baseline.dense import units
from app.baseline.generation import Generator, today, validate
from scripts.evaluate_baseline import metrics


class BaselineTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.gen = Generator("test", directory=directory.name)
        self.hits = [dict(id="c", text="Policy", metadata=dict(page=2, filename="AGT-02.pdf",
                                                             version="2.0", effective_date="2026-01-01"))]
        self.reply = dict(status="answer", answer="Example.", citations=[1])

    def test_repeat_page_no_gain(self):
        m = metrics({"a","b"}, ["z","a","a","b","q"])
        self.assertEqual((m["hit"], m["precision"], m["rr"], m["recall"]), (1,.4,.5,1))
        self.assertAlmostEqual(m["ndcg"], .65092, places=4)
        self.assertIsNone(metrics(set(), ["z"]))
        self.assertEqual(metrics({"z"}, ["a"])["rr"], 0)

    def test_table(self):
        page = {"blocks": [dict(type="table", headers=["Type","Rate"], rows=[["A","3"],["B","5"]])]}
        self.assertEqual([s for _,s,_ in units(page)], ["Type: A | Rate: 3","Type: B | Rate: 5"])

    def test_bad_citations(self):
        for ids in ([], [0], [True], [2], [1,1]):
            with self.assertRaises(ValueError):
                validate(dict(self.reply,citations=ids), self.hits)
        with self.assertRaises(ValueError):
            validate(dict(self.reply,answer="See AGT-99.pdf"), self.hits)

    def test_cache_and_links(self):
        with patch.object(self.gen, "authorize", return_value="mock"), patch.object(
                self.gen, "request", return_value=(self.reply, 42, 8)) as send:
            first = self.gen.answer("question", self.hits)
            self.assertTrue(first["citations"][0]["url"].endswith("AGT-02.pdf#page=2"))
            self.assertTrue(self.gen.answer("question", self.hits)["cached"])
            self.assertEqual(send.call_count, 1)
            self.gen.index_key = "changed"
            self.gen.answer("question", self.hits)
            self.assertEqual(send.call_count, 2)

    def test_quota(self):
        with patch.dict(os.environ, {"GROQ_API_KEY":"mock", "GROQ_FREE_CONFIRMED_UTC":today(),
                                     "GROQ_CALL_BUDGET":"1"}, clear=True), patch(
                "app.baseline.generation.dotenv_values", return_value={}):
            self.assertEqual(self.gen.authorize(), "mock")
            self.assertIsNone(self.gen.authorize())

    def test_abstain_and_failure(self):
        self.assertEqual(self.gen.answer("q", [])["status"], "insufficient")
        with patch.object(self.gen, "authorize", return_value=None), patch.object(
                self.gen, "request") as send:
            self.assertEqual(self.gen.answer("q", self.hits)["status"], "unavailable")
            send.assert_not_called()
        with patch.object(self.gen, "authorize", return_value="mock"), patch.object(
                self.gen, "request", side_effect=TimeoutError("private")):
            self.assertNotIn("private", str(self.gen.answer("q", self.hits)))
    def test_provider_shape_and_usage(self):
        import httpx
        import json
        request = httpx.Request("POST", "https://example.invalid")
        response = httpx.Response(200, request=request, json={
            "choices": [{"message": {"content": json.dumps(self.reply)}}],
            "usage": {"prompt_tokens": 95, "completion_tokens": 20}})
        with patch.object(self.gen, "authorize", return_value="mock"), patch(
                "app.baseline.generation.httpx.post", return_value=response) as send:
            result = self.gen.answer("question", self.hits)
            self.assertEqual((result["input_tokens"], result["output_tokens"]), (95,20))
            self.assertFalse(send.call_args.kwargs["follow_redirects"])
            self.assertNotIn("mock", str(send.call_args.kwargs["json"]))

    def test_rate_limit_no_fallback(self):
        import httpx
        response = httpx.Response(429, request=httpx.Request("POST", "https://example.invalid"))
        with patch.object(self.gen, "authorize", return_value="mock"), patch(
                "app.baseline.generation.httpx.post", return_value=response) as send:
            result = self.gen.answer("q", self.hits)
            self.assertEqual((send.call_count,result["error"],result["provider"]),(1,"rate_limit","groq"))

    def test_fallback_requires_authorization(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY":"mock", "GEMINI_FREE_CONFIRMED_UTC":today(),
                                     "GEMINI_CALL_BUDGET":"1"}, clear=True), patch(
                "app.baseline.generation.dotenv_values", return_value={}):
            self.assertIsNone(Generator("test","gemini",self.gen.directory).authorize())

    def test_model_abstention(self):
        result = validate(dict(status="insufficient",answer="unverified assertion",citations=[]),self.hits)
        self.assertNotIn("unverified", result["answer"])
        self.assertEqual(result["citations"], [])
