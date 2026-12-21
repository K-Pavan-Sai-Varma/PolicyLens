"""Audit the saved development runs without loading models or live services."""
import json
import unittest
from collections import defaultdict
from app.phase5.scoring import pages, page_text, evidence_flags
from app.phase5.splitting import spans
from scripts.run_phase5 import PLAN, OUT, CONFIG, DEV_HASH, distribution, MODELS
from scripts.evaluate_baseline import RESULTS, development
from scripts.verify_phase4 import check_ranks


def read(name):
    return json.loads((OUT/(name+".json")).read_bytes())


class DevelopmentRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = development()
        cls.source = pages()
        cls.sections = {v["section_id"]: k for k, v in cls.source.items()}

    def test_spans(self):
        self.assertEqual(len(self.sections), 40)
        for name, settings in PLAN.items():
            data = read(name)
            self.assertEqual(data["parameters"], settings)
            self.assertEqual(data["encoder"], list(MODELS[settings[3]]))
            self.assertEqual(data["corpus"], CONFIG["snapshot_sha256"])
            self.assertEqual(data["development"], DEV_HASH)
            self.assertLessEqual(settings[1], data["limit"])
            ranges = defaultdict(list)
            tokens = []
            for section, a, b, count in data["chunks"].values():
                ranges[section].append((a, b))
                self.assertLessEqual(count, settings[1])
                tokens.append(count)
            self.assertEqual(distribution(tokens), data["summary"]["tokens"])
            self.assertEqual(set(ranges), set(self.sections))
            for section, pairs in ranges.items():
                page = self.source[self.sections[section]]
                body = page_text(page)
                end = 0
                for a,b in sorted(pairs):
                    self.assertFalse(body[end:a].strip())
                    self.assertGreater(b, end)
                    if not settings[2]:
                        self.assertGreaterEqual(a, end)
                    for left, right, _, atomic in spans(page):
                        if atomic:
                            self.assertFalse(left < a < right or left < b < right)
                    end = b
                self.assertEqual(end, len(body))

    def test_rank_and_passage_denominators(self):
        for case in PLAN:
            data = read(case)
            s = data["summary"]
            records = data["queries"]
            for q,row in zip(records, self.rows, strict=True):
                q["gold"] = sorted({(e["document_id"],e["page"]) for e in row["evidence"]})
                q["chunks"] = q["ranked"]
                hits = []
                for key,pair in zip(q["ranked"],q["ranking"],strict=True):
                    section,a,b,_ = data["chunks"][key]
                    self.assertEqual(self.sections[section], tuple(pair))
                    hits.append(dict(document_id=pair[0],page=pair[1],start=a,end=b))
                self.assertEqual(q["raw_support"], evidence_flags(row, hits, self.source))
                if PLAN[case][-1]:
                    for h in hits:
                        h.update(start=0,end=len(page_text(self.source[h["document_id"],h["page"]])))
                self.assertEqual(q["support"], evidence_flags(row,hits,self.source))
            mean = {k:s[k] for k in ("hit","precision","recall","rr","ndcg")}
            self.assertEqual(check_ranks(self.rows,dict(queries=records,mean=mean)),27)
            judged = [q for q in records if q["gold"]]
            self.assertEqual(sum(len(q["support"]) for q in judged),45)
            self.assertEqual(s["excerpts"],sum(sum(q["support"]) for q in judged))
            self.assertEqual(s["complete"],sum(all(q["support"]) for q in judged))
            self.assertEqual(s["raw_complete"],sum(all(q["raw_support"]) for q in judged))
            self.assertEqual(s["latency_ms"],distribution([q["latency_ms"] for q in records]))

    def test_controls(self):
        original = json.loads((RESULTS/"EX-004-01.json").read_bytes())
        control = read("control")
        for q,old,parent in zip(control["queries"],original["queries"],read("parent")["queries"],strict=True):
            self.assertEqual(q["ranking"],old["ranking"])
            self.assertEqual(q["ranked"],parent["ranked"])
        self.assertEqual(control["summary"]["complete"],22)
        for model in ("l12","bge"):
            self.assertEqual(read(model)["chunks"],read("smaller")["chunks"])
        self.assertEqual(read("bge256")["chunks"], read("larger")["chunks"])

    def test_charts(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from xml.etree.ElementTree import parse
        from scripts.chart_phase5 import charts
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            for case in PLAN:
                path = case+".json"
                (folder/path).write_bytes((OUT/path).read_bytes())
            charts(folder)
            for chart in ("quality.svg","cost.svg"):
                self.assertEqual((folder/chart).read_text(),(OUT/chart).read_text())
                self.assertEqual(len(parse(folder/chart).findall(".//{*}rect")), 1+8*len(PLAN))
