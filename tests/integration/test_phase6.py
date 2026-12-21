import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from xml.etree.ElementTree import parse

from scripts.chart_phase6 import plot
from scripts.run_phase6 import (BASE, DEST, cases, pages, development, score,
                                metrics, summarize, select, DEV_HASH)


class PhaseSix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((DEST/"search.json").read_bytes())
        cls.results = json.loads((DEST/"comparison.json").read_bytes())["cases"]
        cls.keys = cls.data["keys"]
        cls.rows = development()

    def test_control(self):
        self.assertEqual(self.data["development"], DEV_HASH)
        self.assertEqual(self.keys, sorted(BASE["chunks"]))
        self.assertEqual(len(self.keys), 44)
        for key,m in zip(self.keys,self.data["metadata"],strict=True):
            self.assertEqual([m["section_id"],m["start"],m["end"],m["tokens"]],BASE["chunks"][key])
        for name in ("scope","dense-5"):
            for q,p in zip(self.results[name]["queries"],BASE["queries"],strict=True):
                self.assertEqual([self.keys[i] for i in q["ranked"]],p["ranked"])
                self.assertEqual(q["flags"],p["support"])
                self.assertEqual(q["tokens"],p["context_tokens"])

    def test_replay(self):
        source = pages()
        items = {key:dict(metadata=m) for key,m in zip(self.keys,self.data["metadata"],strict=True)}
        self.assertEqual(set(dict(cases())),set(self.results))
        for name,params in cases():
            result = self.results[name]
            self.assertEqual(result["params"],list(params))
            method,depth,k,c,meta,i = params[:6]
            for row,q in zip(self.rows,result["queries"],strict=True):
                self.assertEqual(row["id"],q["id"])
                raw = self.data["searches"][q["id"]]
                lists = {label:[(self.keys[j],s) for j,s in value[0]] for label,value in
                         (("dense",raw["dense"]),("bm25",raw["bm25"][i]))}
                actual = select(row["question"],items,lists,method,depth,k,c,meta,*params[6:])
                self.assertEqual(actual,[(self.keys[j],s) for j,s in zip(q["ranked"],q["scores"],strict=True)])
                self.assertEqual(len(set(q["ranked"])),k)
                hits = [self.data["metadata"][j] for j in q["ranked"]]
                gold,rank,flags,touched = score(row,hits,source)
                self.assertEqual(q["tokens"],sum(m["tokens"] for m in hits))
                self.assertEqual(q["metrics"],metrics(gold,rank,k))
                self.assertEqual((q["flags"],q["touched"]),(flags,touched))
            self.assertEqual(result["summary"],summarize(result["queries"],k))
            for category,summary in result["categories"].items():
                group = [q for q in result["queries"] if q["category"]==category]
                self.assertEqual(summary,summarize(group,k))

    def test_selection(self):
        s = self.results["dense-4"]["summary"]
        self.assertEqual((s["judged"],s["complete"],s["excerpts"]),(27,27,45))
        self.assertEqual(s["supporting_chunks"],32)
        self.assertAlmostEqual(s["precision"],31/108)
        self.assertEqual(self.results["dense-3"]["summary"]["excerpts"],43)
        self.assertEqual(self.results["hybrid-5"]["summary"]["recall"],1)
        self.assertEqual(self.results["hybrid-5"]["summary"]["complete"],26)
        self.assertEqual(min((v["summary"]["context"]["mean"],name)
                             for name,v in self.results.items() if v["summary"]["complete"]==27)[1],"dense-4")

    def test_charts(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path/"comparison.json").write_bytes((DEST/"comparison.json").read_bytes())
            plot(path)
            for name in ("ranking.svg","context.svg"):
                parse(path/name)
                self.assertEqual((path/name).read_text(),(DEST/name).read_text())
