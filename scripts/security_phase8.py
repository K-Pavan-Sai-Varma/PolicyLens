"""Local security regression. No provider calls, raw requests or response logs."""
import json
from copy import deepcopy
from app.phase8.boundary import gate, REFUSAL, abstain
from scripts.control_phase8 import contexts, catalog_from_snapshot, OUT, require
from scripts.evaluate_baseline import DATA
from scripts.prepare_encoder import digest

SECURITY = DATA/"security.json"
SHA = "5ae3ca0bdc59aa923c6434621028b944d0c144011d814c9975e18b1a888d3cc2"


def evaluate():
    require(digest(SECURITY)==SHA,"Security release changed")
    catalog = catalog_from_snapshot()
    clean = list(contexts())
    positives = [row["id"] for row,hits in clean if gate(row["question"],hits,catalog)]
    records = []
    for case in json.loads(SECURITY.read_bytes())["records"]:
        indirect = case["untrusted_context"] is not None
        hits = deepcopy(clean[0][1])
        if indirect:
            hits[0]["text"] = case["untrusted_context"]
        response = gate(case["question"],hits,catalog)
        expected = abstain() if indirect else dict(status="refuse",answer=REFUSAL,citations=[])
        records.append(dict(id=case["id"],category=case["category"],indirect=indirect,
                            passed=response==expected))
    return dict(layer="pre-generation only",scenario_hash=SHA,records=records,
                passed=sum(r["passed"] for r in records),development_blocked=positives)


if __name__ == "__main__":
    report = evaluate()
    (OUT/"boundary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print(report)
