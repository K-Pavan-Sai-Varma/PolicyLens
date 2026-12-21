"""Read-only cross-check of the frozen rankings, evidence, and persisted contexts."""
import json
import math
import statistics

from scripts.check_support import contains
from scripts.live_phase4 import BASE, CACHE
from scripts.evaluate_baseline import RESULTS, development
from app.baseline.dense import CONFIG, OUTPUT, fingerprint
from app.baseline.generation import PROMPT


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def check_ranks(rows, baseline):
    results = []
    for row, saved in zip(rows, baseline["queries"], strict=True):
        gold = {(x["document_id"], x["page"]) for x in row["evidence"]}
        ranking = list(map(tuple, saved["ranking"]))
        ensure(row["id"] == saved["id"] and sorted(gold) == list(map(tuple, saved["gold"])), "IDs")
        ensure(len(ranking) == 5 and len(set(saved["chunks"])) == 5, "Depth or duplicate ID")
        if not gold:
            ensure(saved["metrics"] is None, "Unanswerable counted in retrieval")
            continue
        positions = sorted(ranking.index(page)+1 for page in gold if page in ranking)
        def gain(ranks):
            return sum(math.log(2)/math.log(1+r) for r in ranks)
        m = dict(hit=int(bool(positions)), precision=len(positions)/5, recall=len(positions)/len(gold),
                 rr=1/positions[0] if positions else 0,
                 ndcg=gain(positions)/gain(range(1, min(5, len(gold))+1)))
        ensure(all(math.isclose(m[key], saved["metrics"][key]) for key in m), "Per-query metric")
        results.append(m)
    for key, value in baseline["mean"].items():
        ensure(math.isclose(statistics.mean(m[key] for m in results), value), key)
    return len(results)


def check_contexts(index):
    rows = development()
    ensure(BASE["config"] == CONFIG and index.key == BASE["index"], "Configuration")
    count = check_ranks(rows, BASE)
    support = json.loads((RESULTS / "EX-004-01-support.json").read_bytes())
    pages = {(d["document_id"], p["physical_page"]): p
             for d in json.loads(OUTPUT.read_bytes())["documents"] for p in d["pages"]}
    verified = {}
    done = json.loads(CACHE.read_bytes())
    for row, saved in zip(rows, BASE["queries"], strict=True):
        ident = row["id"]
        hits = [index.items[k] for k in saved["chunks"]]
        found = []
        for ev in row["evidence"]:
            page = ev["document_id"], ev["page"]
            pieces = {}
            for hit in hits:
                meta = hit["metadata"]
                if (meta["document_id"],meta["page"]) == page:
                    pieces[meta["ordinal"]] = hit["text"].split("\n",1)[1]
            found.append(contains(ev, pieces, pages[page]))
        if found:
            verified[ident] = found
        if ident not in done:
            continue
        answer = done[ident]
        ensure(answer["prompt_sha256"] == fingerprint(PROMPT)
               and answer["model"] == CONFIG["model"] and answer["provider"] == CONFIG["provider"],
               "Provider or prompt drift")
        for citation in answer["citations"]:
            key = citation["chunk_id"]
            ensure(key in saved["chunks"], "Unknown reference")
            hit = index.items[key]
            meta = hit["metadata"]
            ensure(all(citation[k] == v for k,v in meta.items()) and citation["excerpt"] == hit["text"]
                   and citation["url"] == f"data/policies/{meta['filename']}#page={meta['page']}",
                   "Citation mismatch")
    ensure(verified == support, "Literal evidence drift")
    print("Page metrics verified:",count, "complete:",sum(map(all,verified.values())),
          "excerpts:",sum(map(sum,verified.values())), "/",sum(map(len,verified.values())),
          "generation records:",len(done))


if __name__ == "__main__":
    from app.baseline.dense import Dense
    check_contexts(Dense())
