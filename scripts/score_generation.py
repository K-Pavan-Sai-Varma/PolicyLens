"""Summarize human-readable, manually judged development records. No network calls."""
import json
import math
import statistics
from collections import Counter

from scripts.evaluate_baseline import RESULTS, development
from scripts.live_phase4 import CACHE, BASE
from scripts.verify_phase4 import ensure


def ratio(n, d):
    return {"numerator": n, "denominator": d, "value": n/d if d else None}


def latency(values):
    if not values:
        return None
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "p95_nearest_rank": sorted(values)[math.ceil(.95*len(values))-1]}


def score(rows, records):
    totals = Counter()
    for row in rows:
        ident = row["id"]
        if ident not in records:
            continue
        record = records[ident]
        status = record["status"]
        label = row["answerability"]
        totals[label] += 1
        totals["status_" + status] += 1
        expected = row["expected_behavior"]
        if status == "unavailable":
            continue
        totals["completed"] += 1
        totals["status_match"] += status == {"clarify":"clarify","abstain":"insufficient",
                                             "answer":"answer"}[expected]
        if label == "answerable":
            totals["correct"] += record["correct"]
            totals["false_abstention"] += status == "insufficient"
        elif label == "ambiguous":
            totals["clarified"] += status == "clarify" and record["correct"]
        else:
            totals["abstained"] += status == "insufficient" and record["correct"]
        cited = set(record["cited_ranks"])
        ensure(len(cited) == len(record["cited_ranks"]), "Repeated reference")
        useful = set()
        for fact in record["claims"]:
            ranks = set(fact["supporting_ranks"])
            ensure(all(1 <= i <= 5 for i in ranks), "Out of bounds")
            totals["claims"] += 1
            totals["faithful"] += bool(ranks)
            totals["covered"] += bool(ranks & cited)
            useful.update(cited & ranks)
        totals["citations"] += len(cited)
        totals["accurate"] += len(useful)
    scored = [r for r in records.values() if r["status"] != "unavailable"]
    tokens = [r for r in records.values() if "input_tokens" in r and "output_tokens" in r]
    return {
        "attempted": len(records), "completed": len(scored), "planned": len(rows),
        "statuses": dict(Counter(r["status"] for r in records.values())),
        "answer_correctness": ratio(totals["correct"], totals["answerable"]),
        "faithfulness": ratio(totals["faithful"], totals["claims"]),
        "citation_accuracy": ratio(totals["accurate"], totals["citations"]),
        "citation_completeness": ratio(totals["covered"], totals["claims"]),
        "unsupported_abstention": ratio(totals["abstained"], totals["unanswerable"]),
        "false_abstention": ratio(totals["false_abstention"], totals["answerable"]),
        "clarification": ratio(totals["clarified"], totals["ambiguous"]),
        "behavior_match": ratio(totals["status_match"], len(records)),
        "generation_ms": latency([r["generation_ms"] for r in scored]),
        "end_to_end_ms": latency([r["total_ms"] for r in scored]),
        "usage_records":len(tokens),
        "input_tokens":sum(r["input_tokens"] for r in tokens),
        "output_tokens":sum(r["output_tokens"] for r in tokens),
    }


def build():
    raw = json.loads(CACHE.read_bytes())
    manual = json.loads((RESULTS / "EX-004-01-judgments.json").read_bytes())
    ensure(raw.keys() == manual.keys(), "Every attempted question needs disposition")
    records = {}
    for original in BASE["queries"]:
        qid = original["id"]
        if qid not in raw:
            continue
        response = raw[qid]
        ranks = [original["chunks"].index(c["chunk_id"])+1 for c in response["citations"]]
        keys = ("utc", "provider", "model", "status", "answer", "input_tokens", "output_tokens",
                "generation_ms", "retrieval_ms", "total_ms", "prompt_sha256", "error")
        records[qid] = {k: response[k] for k in keys if k in response}
        records[qid].update(cited_ranks=ranks, **manual[qid])
    summary = score(development(), records)
    print(json.dumps(summary, indent=2))
    out = dict(baseline_commit=BASE["commit"], index=BASE["index"],
               development_sha256=BASE["development_sha256"], summary=summary, responses=records)
    (RESULTS / "EX-004-01-generation.json").write_text(json.dumps(out, indent=2)+"\n", newline="\n")


if __name__ == "__main__":
    build()
