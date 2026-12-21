import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from xml.etree.ElementTree import parse
from scripts.report_phase7 import OUT, PLAN, DEST, evaluate, read, charts
from scripts.run_phase7 import DEV_HASH, CONFIG, SHA


class PhaseSeven(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = read(OUT/"run.json")
        cls.report = read(OUT/"comparison.json")

    def test_unchanged_pool(self):
        raw = self.raw
        old = read(DEST/"search.json")
        self.assertEqual(raw["development"],DEV_HASH)
        self.assertEqual(raw["corpus"],CONFIG["snapshot_sha256"])
        self.assertEqual(raw["hashes"],SHA)
        self.assertEqual(raw["keys"],old["keys"])
        self.assertEqual(len(raw["queries"]),30)
        self.assertEqual(len(raw["paired"]),4)
        for group in raw["paired"]:
            self.assertEqual(set(group),set(raw["queries"]))
        for key,row in raw["queries"].items():
            ids = [i for i,_ in row["dense"]]
            self.assertEqual(ids,[i for i,_ in old["searches"][key]["dense"][0][:20]])
            for depth in PLAN["depths"]:
                result = row["depths"][str(depth)]
                self.assertEqual(len(result["lengths"]),depth)
                self.assertTrue(all(0<n<=raw["limit"] for n in result["lengths"]))
                self.assertCountEqual(ids[:depth],[i for i,_ in result["order"]])
                self.assertEqual(result["order"],sorted(result["order"],key=lambda x:(-x[1],x[0])))

    def test_paired_replay(self):
        self.assertEqual(self.report,evaluate(self.raw))
        self.assertEqual(self.report["pairs"],1050)
        cases = self.report["cases"]
        self.assertEqual(len(cases),22)
        old = read(DEST/"comparison.json")["cases"]
        for case in cases.values():
            k,d = case["k"],case["depth"]
            pool = self.report["candidates"][str(d)]
            self.assertLessEqual(k,d)
            self.assertEqual(case["summary"]["judged"],27)
            self.assertEqual(case["summary"]["total"],45)
            for q,p,control in zip(case["queries"],pool["queries"],old[f"dense-{k}"]["queries"],strict=True):
                self.assertTrue(set(q["ranked"])<=set(p["ranked"]))
                self.assertTrue(all(not a or b for a,b in zip(q["flags"],p["flags"],strict=True)))
                if not case["rerank"]:
                    for field in ("ranked","id","tokens","metrics","flags"):
                        self.assertEqual(q[field],control[field])

    def test_charts(self):
        with TemporaryDirectory() as folder:
            charts(Path(folder),self.report)
            for chart in ("cost.svg","quality.svg"):
                parse(Path(folder)/chart)
                self.assertEqual((Path(folder)/chart).read_text(),(OUT/chart).read_text())
