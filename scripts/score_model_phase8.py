"""Reconstruct EX-008E from reviewed development claims and local checkpoints."""
import json
from scripts.live_model_phase8 import CHECKPOINT, check, CANDIDATE, LIMIT
from scripts.compare_model_phase8 import prepare
from scripts.control_phase8 import OUT, contexts
from scripts.score_phase8 import read, verify_response, compare, require, render, ratio
from scripts.evaluate_baseline import development


def collect():
    hashes = prepare()["candidate_request_hashes"]
    plan = dict(read(OUT/"control-inputs.json"), model=CANDIDATE)
    data = read(CHECKPOINT)
    reviews = read(OUT/"model-120b-judgments.json")
    require(set(data) == set(hashes) == set(reviews), "Missing request or review")
    records = {}
    for row, hits in contexts():
        key = row["id"]
        r = data[key]
        check(r, hashes[key])
        ranks = verify_response(r, plan, key, hits)
        fields = ("utc", "provider", "model", "status", "answer", "input_tokens", "output_tokens",
                  "generation_ms", "retrieval_ms", "total_ms", "error", "prompt_sha256", "request_hash")
        require(set(reviews[key]) == {"correct", "relevant", "claims", "note"}, "Review schema")
        records[key] = dict({k: r[k] for k in fields if k in r}, cited_ranks=ranks, **reviews[key])
    return records


def paired(records):
    rows = development()
    control = read(OUT/"generation.json")
    report = compare(rows, records, control["responses"])
    report["before"]["relevancy"] = control["after"]["relevancy"]
    require(report["before"] == control["after"], "Historical score drift")
    for k, category in report["categories"].items():
        category["before"]["relevancy"] = control["categories"][k]["after"]["relevancy"]
    for arm, data in [("before", control["responses"]), ("after", records)]:
        stats = report[arm]
        stats["overall"] = ratio(sum(r["correct"] for r in data.values()), len(data))
        stats["validation"] = ratio(stats["completed"], len(data))
        stats["total_tokens"] = stats["input_tokens"] + stats["output_tokens"]
    require(report["after"]["total_tokens"] <= LIMIT, "Review usage")
    report.update(control_commit="dfbd8d5", runner_commit="b26f12e", retrieval=control["retrieval"],
                  attempts=len(records), retries=0, responses=records)
    return report


def save():
    result = paired(collect())
    names = {"answer_correctness":"Strict", "overall":"Overall", "faithfulness":"Faithful",
             "citation_accuracy":"Cite accuracy", "citation_completeness":"Cite coverage",
             "unsupported_abstention":"Abstention", "clarification":"Clarification",
             "validation":"Validation"}
    stats = [(name, (result["before"][m], result["after"][m])) for m, name in names.items()]
    render(OUT, "model-120b", "Development generation   /   Model only",
           "Original prompt and identical retrieved evidence. Denominators vary by metric and model.",
           stats, [("20B %", lambda x:x[0]["value"]*100, 100, 1),
                   ("120B %", lambda x:x[1]["value"]*100, 100, 1),
                   ("20B denominator", lambda x:x[0]["denominator"], None, 0),
                   ("120B denominator", lambda x:x[1]["denominator"], None, 0)])
    (OUT/"model-120b.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    save()
