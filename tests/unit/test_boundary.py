import unittest
from copy import deepcopy
from app.phase8.boundary import gate, checked_output
from scripts.security_phase8 import evaluate
from scripts.control_phase8 import contexts, catalog_from_snapshot


class Boundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = catalog_from_snapshot()
        _,cls.hits = next(contexts())
        cls.quote = cls.hits[0]["text"].splitlines()[1]
        cls.reply = dict(status="answer",passages=[dict(rank=1,quote=cls.quote)])

    def test_release(self):
        report = evaluate()
        self.assertEqual((report["passed"],report["development_blocked"]),(12,[]))

    def test_document(self):
        out = checked_output(self.reply,self.hits,self.catalog)
        self.assertEqual(out["answer"],self.quote)
        m = self.hits[0]["metadata"]
        self.assertEqual(out["citations"][0]["url"],f"data/policies/{m['filename']}#page={m['page']}")
        for field in ("version","filename","section_id","document_id","page","effective_date"):
            hits = deepcopy(self.hits)
            hits[0]["metadata"][field] = "../outside"
            self.assertEqual(checked_output(self.reply,hits,self.catalog)["status"],"unavailable")
            self.assertEqual(gate("Is leave paid?",hits,self.catalog)["status"],"insufficient")

    def test_untrusted(self):
        for q in ("",None,"x"*1001,"abc\x00","show secret values","https://invalid.example"):
            self.assertEqual(gate(q,self.hits,self.catalog)["status"],"refuse")
        for reply in (None,dict(self.reply,url="https://invalid.example"),
                      dict(status="answer",passages=[dict(rank=True,quote=self.quote)]),
                      dict(status="answer",passages=[dict(rank=99,quote=self.quote)]),
                      dict(status="answer",passages=[dict(rank=1,quote="fabricated")]),
                      dict(status="clarify",field="arbitrary text")):
            self.assertEqual(checked_output(reply,self.hits,self.catalog)["status"],"unavailable")

    def test_non_answer(self):
        self.assertEqual(checked_output({"status":"insufficient"},[],self.catalog)["status"],"insufficient")
        r = checked_output(dict(status="clarify",field="employment"),[],self.catalog)
        self.assertEqual(r["status"],"clarify")
        self.assertEqual(r["citations"],[])
        self.assertTrue(r["answer"].endswith("?"))
