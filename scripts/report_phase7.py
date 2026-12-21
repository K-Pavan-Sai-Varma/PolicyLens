"""Replay the saved development observations without loading either model."""
import json
from collections import defaultdict
from scripts.run_phase7 import OUT, PLAN, DEST, digest, development, pages, require
from scripts.run_phase6 import score, summarize, metrics, distribution
from scripts.chart_phase5 import render


def read(path):
    return json.loads(path.read_bytes())


def evaluate(raw):
    require(raw["plan"]==PLAN and raw["phase6"]==digest(DEST/"search.json"),"Input drift")
    metas = read(DEST/"search.json")["metadata"]
    rows = development()
    source = pages()
    def measure_case(depth,k,enabled):
        records = []
        groups = defaultdict(list)
        for r in rows:
            entry = raw["queries"][r["id"]]
            run = entry["depths"][str(depth)]
            ranked = run["order"] if enabled else entry["dense"][:depth]
            ids = [i for i,_ in ranked[:k]]
            hits = [metas[i] for i in ids]
            gold,ranking,flags,touched = score(r,hits,source)
            search = entry["retrieval"]
            stage = run["rerank" if enabled else "bypass"]
            q = dict(id=r["id"],category=r["category"],ranked=ids,flags=flags,touched=touched,
                     metrics=metrics(gold,ranking,k),tokens=sum(m["tokens"] for m in hits),
                     retrieval_ms=search["ms"],rerank_ms=stage["ms"] if enabled else 0,
                     ms=search["ms"]+stage["ms"],cpu_ms=search["cpu_ms"]+stage["cpu_ms"],
                     stage_cpu_ms=stage["cpu_ms"])
            records.append(q)
            groups[r["category"]].append(q)
        result = summarize(records,k)
        for key in ("retrieval_ms","rerank_ms","cpu_ms","stage_cpu_ms"):
            result[key] = distribution([q[key] for q in records])
        return dict(summary=result,depth=depth,k=k,rerank=enabled,queries=records,
                    categories={g:summarize(v,k) for g,v in groups.items()})

    pools = {}
    cases = {}
    for d in PLAN["depths"]:
        pools[str(d)] = measure_case(d,d,False)
        for k in PLAN["final"]:
            if k<=d:
                for flag in (False,True):
                    key = ("CE" if flag else "Dense")+f" {d}/{k}"
                    cases[key] = measure_case(d,k,flag)
    timings = {}
    for label in ("five","full"):
        samples = [[pair[label]["ms"] for pair in group.values()] for group in raw["paired"]]
        timings[label] = dict(rounds=list(map(distribution,samples)),pooled=distribution(sum(samples,[])))
    diffs = [pair["full"]["ms"]-pair["five"]["ms"]
             for group in raw["paired"] for pair in group.values()]
    timings["paired_difference"] = distribution(diffs)
    timings["full_slower"] = sum(x>0 for x in diffs)
    lengths = [n for entry in raw["queries"].values() for d in entry["depths"].values()
               for n in d["lengths"]]
    return dict(candidates=pools,cases=cases,timings=timings,pairs=len(lengths),
                pair_tokens=distribution(lengths))


def charts(folder,report):
    rows = [(key,v["summary"]) for key,v in report["cases"].items()]
    render(folder,"quality","Phase 7   /   Evidence after selection",
           "Depth / final K. CE scores the same dense prefix. 27 judged questions. First occurrences earn page credit.",
           rows,[("Complete / 27",lambda s:s["complete"],27,0),
                 ("Excerpts / 45",lambda s:s["excerpts"],45,0),
                 ("MRR",lambda s:s["rr"],1,3),("nDCG",lambda s:s["ndcg"],1,3)])
    render(folder,"cost","Phase 7   /   CPU and context trade-offs",
           "30 paired searches. Total includes search and ordering. Each scale runs from zero to its column maximum.",
           rows,[("Mean context",lambda s:s["context"]["mean"],None,0),
                 ("Median CE (ms)",lambda s:s["rerank_ms"]["median"],None,1),
                 ("Median total (ms)",lambda s:s["latency"]["median"],None,1),
                 ("Mean CPU (ms)",lambda s:s["cpu_ms"]["mean"],None,1)])


if __name__ == "__main__":
    result = evaluate(read(OUT/"run.json"))
    (OUT/"comparison.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n",
                                       encoding="utf8")
    charts(OUT,result)
