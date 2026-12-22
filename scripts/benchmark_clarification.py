"""EX-008D. Offline routing only. No model calls or provider state."""
import json
import math
import statistics
import time
from dataclasses import asdict
from app.phase8.clarification import route
from scripts.clarification_cases import CASES
from scripts.control_phase8 import OUT, contexts, catalog_from_snapshot, manifest, digest, require
from scripts.score_phase8 import read, ratio
from scripts.audit_phase8 import replay


def metrics(rows):
    pos = [r for r in rows if r["expected"]]
    neg = [r for r in rows if not r["expected"]]
    right = sum((bool(r["field"]) if r["expected"] is True else r["expected"] == r["field"]) for r in pos)
    false = sum(bool(r["field"]) for r in neg)
    triggered = sum(bool(r["field"]) for r in rows)
    return dict(positive=ratio(right, len(pos)), precision=ratio(right, triggered),
                false_clarification=ratio(false, len(neg)), unnecessary_blocks=ratio(false, len(rows)),
                decisions=ratio(right + len(neg) - false, len(rows)),
                skipped_first_turn=ratio(triggered, len(rows)))


def evaluate():
    for filename, sha in (
        ("generation.json", "e23d0db6a69615e1c58c36e1bb6336c9af00a63fc68492e58ac84687ee844c98"),
        ("prompt-b.json", "eef0ad9202d7047e991332ea5378f8cafa4f3365dd0a46e885fa96afa10ce8b9"),
        ("control-inputs.json", "082d3630013470b3f3435495396c193ba29a4f4488fa17deaafad29a15eb1826")):
        require(digest(OUT / filename) == sha, "Frozen report drift")
    plan = read(OUT / "control-inputs.json")
    require(plan == manifest(), "Unexpected inputs")
    control = read(OUT / "generation.json")["responses"]
    rejected = read(OUT / "prompt-b.json")["responses"]
    catalog = catalog_from_snapshot()
    dev, synthetic, errors, inputs = [], [], {}, []
    for row, hits in contexts():
        k = row["id"]
        original = control[k]
        args = (catalog, plan["records"][k]["chunks"], row["question"], {})
        result = route(*args)
        inputs.append((args, result))
        if rejected[k]["status"] == "unavailable":
            errors[k] = replay(rejected[k], hits)
        # Scoring annotations only. Never available to the router.
        expected = row["expected_behavior"] == "clarify"
        dev.append(dict(id=k, expected=expected, original=original["status"],
                        original_correct=original["correct"], expected_behavior=row["expected_behavior"],
                        **asdict(result)))
    data = read(OUT.parent / "phase6/search.json")
    sections = {m["section_id"]: [key] for key, m in zip(data["keys"], data["metadata"], strict=True)}
    for section, query, session, expected in CASES:
        result = route(catalog, sections[section], query, session)
        synthetic.append(dict(section=section, query=query, session=session, expected=expected, **asdict(result)))
    timings = []
    for _ in range(100):
        for args, expected in inputs:
            start = time.perf_counter_ns()
            actual = route(*args)
            timings.append((time.perf_counter_ns() - start) / 1e6)
            require(actual == expected, "Unstable route")
    total = len(dev)
    unsupported = [r for r in dev if r["expected_behavior"] == "abstain"]
    strict = [r for r in dev if r["expected_behavior"] == "answer"]
    def preserved(rows):
        return ratio(sum(r["original_correct"] and not r["field"] for r in rows), len(rows))
    return dict(experiment="EX-008D", router_commit="594665e", snapshot="de98927",
                development=metrics(dev), synthetic=metrics(synthetic),
                unchanged=ratio(sum(not r["field"] for r in dev), total),
                control_abstention_preserved=preserved(unsupported), strict_retained=preserved(strict),
                potential_tokens_deferred=sum(control[r["id"]]["input_tokens"] +
                                              control[r["id"]]["output_tokens"] for r in dev if r["field"]),
                warm_route_ms=dict(n=len(timings), mean=statistics.mean(timings),
                                   median=statistics.median(timings),
                                   p95=sorted(timings)[math.ceil(.95*len(timings))-1]),
                errors=errors, development_rows=dev, synthetic_rows=synthetic)


if __name__ == "__main__":
    report = evaluate()
    (OUT / "clarification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print({k:v for k,v in report.items() if not k.endswith("_rows")})
    for r in report["synthetic_rows"]:
        if r["expected"] != r["field"]:
            print(r)
