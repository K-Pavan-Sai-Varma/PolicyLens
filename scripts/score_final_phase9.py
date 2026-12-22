"""EX-009 scoring only. Keep answer text, ranks, queries and reviews local."""
import json
from statistics import mean
from scripts.final_phase9 import CHECKPOINT, PRIVATE, LIMIT, rows, catalog_from_snapshot, read
from scripts.summary_phase9 import selected, DEST
from scripts.evaluate_baseline import metrics
from scripts.score_generation import score, latency, ratio
from scripts.security_phase8 import evaluate
from app.phase5.scoring import require, pages, evidence_flags


def aggregate():
    lock = selected()
    queries = rows()
    records = read(CHECKPOINT)
    reviews = read(PRIVATE/"review.json")
    require(len(records) == len(queries) == len(reviews) == 20, "Incomplete final review")
    catalog = catalog_from_snapshot()
    source = pages()
    reviewed, ranked, flags, tokens = {}, [], [], []
    failures = []
    for i, (row, record) in enumerate(zip(queries, records, strict=True), 1):
        label = reviews[str(i)]
        require(set(label) == {"correct","relevant","note","claims"}, "Review schema")
        require(all(1 <= v <= 4 for c in label["claims"] for v in c["supporting_ranks"]), "Rank")
        reviewed[row["id"]] = dict(record, **label)
        hits = [h["metadata"] for h in catalog.hits(record["keys"])]
        tokens.append(sum(h["tokens"] for h in hits))
        gold = {(e["document_id"], e["page"]) for e in row["evidence"]}
        if gold:
            ranked.append(metrics(gold, [(m["document_id"],m["page"]) for m in hits], 4))
            flags.append(evidence_flags(row, hits, source))
            if not all(flags[-1]):
                failures.append(i)
    # The historical scorer assumes a model call for every delivered response.
    # Only its latency field needs a different population for local dispositions.
    stats = score(queries, {k: {"generation_ms": 0, **v} for k,v in reviewed.items()})
    stats["generation_ms"] = latency([r["generation_ms"] for r in records if r.get("attempt")])
    valid = [r for r in reviewed.values() if r["status"] != "unavailable"]
    stats.update(overall=ratio(sum(r["correct"] for r in reviewed.values()),len(records)),
                 validation=ratio(len(valid),len(records)),
                 relevancy=ratio(sum(r["relevant"] for r in valid),len(valid)),
                 total_tokens=stats["input_tokens"]+stats["output_tokens"])
    attempts = sum(bool(r.get("attempt")) for r in records)
    require(attempts == stats["usage_records"] <= 20 and stats["total_tokens"] <= LIMIT, "Budget")
    flat = [f for group in flags for f in group]
    retrieval = {name:mean(r[name] for r in ranked) for name in ranked[0]}
    retrieval.update(complete=ratio(sum(map(all,flags)),len(flags)), excerpts=ratio(sum(flat),len(flat)),
                     k=4, mean_tokens=mean(tokens), latency_ms=latency([r["retrieval_ms"] for r in records]))
    security = evaluate()
    print("Incomplete evidence positions (local only)", failures)
    return dict(experiment="EX-009", split="held_out", runner="803f4ba", lock=lock,
                retrieval=retrieval, integrated=stats, api_attempts=attempts, retries=0,
                local_decisions=len(records)-attempts, cost_inr=0,
                security_offline=ratio(security["passed"],len(security["records"])))


if __name__ == "__main__":
    result = aggregate()
    (DEST/"final.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
