import unittest
from app.phase6.rank import BM25, fuse, scope, select


class Retrieval(unittest.TestCase):
    def test_sparse(self):
        idx = BM25({k:dict(text=v) for k,v in {"b":"pay","a":"pay","c":"pay holiday"}.items()})
        self.assertEqual([k for k,s in idx.search("PAY pay")], ["a","b","c"])
        self.assertEqual(idx.search("unknown"), [])
        with self.assertRaises(ValueError):
            idx.search("pay", b=2)

    def test_fusion(self):
        one = [("a",99),("b",1)]
        two = [("b",9),("c",8)]
        self.assertEqual(fuse([one,two],1,10), [("a",1/11),("b",1/11)])
        self.assertEqual(fuse([one,two],2,10)[0], ("b",1/12+1/11))
        self.assertEqual(fuse([one+one],4,10), fuse([one],2,10))
        self.assertEqual(fuse([one,two],1,10,2), [("a",2/11),("b",1/11)])
        with self.assertRaises(ValueError):
            select("", {}, {}, "dense",3,5)

    def test_explicit_scope(self):
        q = "Only in AGT-01 section 2 version 2.0 effective 2026-01-01: What applies?"
        items = {"a":{"metadata":{}}, "b":{"metadata":dict(document_id="AGT-01",
                 section_id="AGT-01.2",version="2.0",effective_date="2026-01-01")}}
        ranking = {"dense":[("a",1),("b",.5)]}
        self.assertEqual(select(q,items,ranking,"dense",1,1,metadata=True),[("b",.5)])
        self.assertFalse(select(q.replace("2.0","3.0"),items,ranking,"dense",1,1,metadata=True))
        for text in ["AGT-01 on 2026-01-01", q+" Compare AGT-02", q+" old version?"]:
            self.assertFalse(scope(text))
