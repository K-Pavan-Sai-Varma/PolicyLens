"""Offline paired prompt review. No API requests or changes to previous reports."""
import json
from scripts.evaluate_baseline import development
from scripts.prompt_phase8 import BASE, CHECKPOINT, FROZEN, LIMIT, OUT, contexts, verify_inputs
from scripts.score_phase8 import HISTORY, compare, read, render, require, score, verify_response


def collect():
    plan = verify_inputs()
    raw = read(CHECKPOINT)
    labels = read(OUT / "prompt-b-judgments.json")
    require(set(raw) == set(labels) == set(plan["records"]), "Incomplete experiment")
    records = {}
    for row, hits in contexts():
        key = row["id"]
        r = raw[key]
        ranks = verify_response(r, plan, key, hits)
        fields = ("utc", "provider", "model", "status", "answer", "input_tokens", "output_tokens",
                  "generation_ms", "retrieval_ms", "total_ms", "error", "prompt_sha256")
        require(set(labels[key]) == {"correct", "relevant", "claims", "note"}, "Unexpected annotation")
        records[key] = dict({k: r[k] for k in fields if k in r}, cited_ranks=ranks, **labels[key])
    return records


def paired(rows, records):
    control = read(FROZEN)
    original = read(HISTORY)
    require(score(rows, original["responses"]) == original["summary"], "Phase 4 scoring drift")
    report = compare(rows, records, control["responses"])
    for group, prior in [(report, control)] + [
            (g, control["categories"][k]) for k, g in report["categories"].items()]:
        group["before"]["relevancy"] = prior["after"]["relevancy"]
        require(group["before"] == prior["after"], "Control scoring drift")
    new = report["after"]
    require(new["attempted"] == new["usage_records"] == 30 and
            new["input_tokens"] + new["output_tokens"] <= LIMIT, "Check usage")
    report.update(control_commit=BASE, runner_commit="2bcdfcc", retrieval=control["retrieval"],
                  phase4_strict=original["summary"]["answer_correctness"],
                  attempts=len(records), retries=0, responses=records)
    return report


def chart(report):
    metrics = {"answer_correctness": "Strict", "faithfulness": "Faithful",
               "citation_accuracy": "Cite accuracy", "citation_completeness": "Cite coverage",
               "unsupported_abstention": "Abstention", "clarification": "Clarification",
               "relevancy": "Relevancy", "behavior_match": "Status"}
    stats = [(name, (report["before"][m], report["after"][m])) for m, name in metrics.items()]
    render(OUT, "prompt-b", "Development generation   /   Prompt only",
           "Each percentage uses its own denominator. See paired JSON for counts and question-level decisions.",
           stats, [("Control %", lambda x: x[0]["value"] * 100, 100, 1),
                   ("Prompt B %", lambda x: x[1]["value"] * 100, 100, 1),
                   ("Control count", lambda x: x[0]["numerator"], None, 0),
                   ("Prompt B count", lambda x: x[1]["numerator"], None, 0)])


if __name__ == "__main__":
    result = paired(development(), collect())
    chart(result)
    (OUT / "prompt-b.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
