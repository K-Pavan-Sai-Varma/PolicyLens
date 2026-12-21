"""Offline failure audit. Manual labels are evaluation-only and never enter prompts."""
import json
from scripts.control_phase8 import RESULTS, HISTORY, OUT, manifest
from scripts.score_generation import score
from scripts.evaluate_baseline import development
from scripts.chart_phase5 import render
from app.phase5.scoring import require

# Assignments based on frozen answers, annotations and passage ranks.
OBSERVED = {
    "DEV-008":["condition substituted","unsupported procedure"],
    "DEV-010":["validation rejection"],
    "DEV-012":["exception contradicted"],
    "DEV-013":["missing calculation"],
    "DEV-014":["missing eligibility threshold"],
    "DEV-016":["missing approval qualification"],
    "DEV-017":["contradictory notice answer"],
    "DEV-018":["multi-policy omission","submission versus approval timing"],
    "DEV-019":["unsupported production condition"],
    "DEV-020":["correct despite incomplete literal evidence"],
    "DEV-021":["missing urgency","uncited preservation instruction"],
    "DEV-024":["unsupported extra advice"],
    "DEV-025":["validation rejection","no abstention"],
    "DEV-028":["missing duration clarification"],
    "DEV-029":["missing travel scope clarification"],
    "DEV-030":["applied effective date correctly"],
}


def audit():
    rows = development()
    original = json.loads(HISTORY.read_bytes())
    control = manifest()
    old = original["responses"]
    require(score(rows,old)==original["summary"],"Historical score drift")
    prior = json.loads((RESULTS/"phase5/integrity.json").read_bytes())["corrected_baseline"]
    results = {}
    for row,prior_q in zip(rows,prior["queries"],strict=True):
        key = row["id"]
        record = old[key]
        require(prior_q["id"]==key,"Order")
        results[key] = dict(category=row["category"],correct=record["correct"],status=record["status"],
                            historical_support=prior_q["support"],
                            control_input_support=control["records"][key]["support"],
                            observations=OBSERVED.get(key,[]),note=record["note"],
                            unsupported=sum(not c["supporting_ranks"] for c in record["claims"]),
                            uncited=sum(bool(c["supporting_ranks"]) and
                                        not set(c["supporting_ranks"]).intersection(record["cited_ranks"])
                                        for c in record["claims"]))
    by_category = {}
    for category in sorted({row["category"] for row in rows}):
        subset = [row for row in rows if row["category"]==category]
        by_category[category] = score(subset,{row["id"]:old[row["id"]] for row in subset})
    return dict(historical=original["summary"],categories=by_category,questions=results,
                live_control=None)


def charts(folder,data):
    groups = []
    for category,summary in data["categories"].items():
        if not summary["answer_correctness"]["denominator"]:
            continue
        rows = [r for r in data["questions"].values() if r["category"]==category]
        groups.append((category.replace("multi_document","Multi-policy"),dict(
            old=sum(all(r["historical_support"]) for r in rows)/len(rows),
            new=sum(all(r["control_input_support"]) for r in rows)/len(rows),
            correct=summary["answer_correctness"]["value"],n=len(rows))))
    render(folder,"evidence","Answerable development questions by category",
           "Phase 4 support uses corrected scoring. Top-4 measures input only. No new generation score.",
           groups,[("Questions",lambda r:r["n"],6,0),
                   ("Old support %",lambda r:r["old"]*100,100,1),
                   ("Top-4 support %",lambda r:r["new"]*100,100,1),
                   ("Phase 4 strict %",lambda r:r["correct"]*100,100,1)])


if __name__ == "__main__":
    report = audit()
    charts(OUT,report)
    (OUT/"history.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
