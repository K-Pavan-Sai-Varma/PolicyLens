"""Offline control comparison. Only the 30 development records and reviewed annotations."""
import json
from scripts.control_phase8 import OUT, HISTORY, contexts, manifest, RUN_HASH
from scripts.live_phase8 import CACHE, valid_limits
from scripts.score_generation import score, ratio
from app.phase5.scoring import require
from scripts.chart_phase5 import render


def read(path):
    return json.loads(path.read_bytes())


def verify_response(response,plan,ident,hits):
    spec = plan["records"][ident]
    require(response["content_hash"]==spec["content_hash"] and
            response["prompt_sha256"]==plan["prompt"] and
            response["provider"]==plan["provider"] and response["model"]==plan["model"] and
            response["request_attempted"] and not response["cached"],"Control drift")
    require(valid_limits(response["quota"]),"Unexpected provider limits")
    ranks = []
    for c in response["citations"]:
        require(c["chunk_id"] in spec["chunks"],"Unknown citation")
        rank = spec["chunks"].index(c["chunk_id"])+1
        h = hits[rank-1]
        m = h["metadata"]
        require(c==dict(m,chunk_id=h["id"],excerpt=h["text"],
                        url=f"data/policies/{m['filename']}#page={m['page']}"),"Citation mismatch")
        ranks.append(rank)
    require(len(set(ranks))==len(ranks),"Duplicate citation")
    return ranks


def collect():
    plan = manifest()
    require(plan==read(OUT/"control-inputs.json"),"Manifest mismatch")
    raw = read(CACHE/"control.json")
    labels = read(OUT/"judgments.json")
    require(set(raw)==set(labels)==set(plan["records"]),"Missing request or review")
    records = {}
    for row,hits in contexts():
        ident = row["id"]
        r = raw[ident]
        ranks = verify_response(r,plan,ident,hits)
        fields = ("utc","provider","model","status","answer","input_tokens","output_tokens",
                  "generation_ms","retrieval_ms","total_ms","error","prompt_sha256")
        records[ident] = dict({k:r[k] for k in fields if k in r},cited_ranks=ranks,**labels[ident])
    return records


def compare(rows,records,historical):
    require(set(records)==set(historical)=={r["id"] for r in rows},"Unpaired results")
    changes = {}
    for r in rows:
        key = r["id"]
        old,new = historical[key],records[key]
        for claim in new["claims"]:
            require(all(type(i) is int and 1<=i<=4 for i in claim["supporting_ranks"]),"Invalid support")
        require(type(new["correct"]) is bool and
                (new["relevant"] is None if new["status"]=="unavailable"
                 else type(new["relevant"]) is bool),"Missing review")
        changes[key] = dict(category=r["category"],before=old["correct"],after=new["correct"],
                            previous=old["status"],current=new["status"],note=new["note"])
    def aggregate(group):
        ids = [r["id"] for r in group]
        old = score(group,{i:historical[i] for i in ids})
        new = score(group,{i:records[i] for i in ids})
        delivered = [records[i] for i in ids if records[i]["status"]!="unavailable"]
        new["relevancy"] = ratio(sum(r["relevant"] for r in delivered),len(delivered))
        return dict(before=old,after=new)
    categories = {c:aggregate([r for r in rows if r["category"]==c])
                  for c in sorted({r["category"] for r in rows})}
    return dict(aggregate(rows),categories=categories,changes=changes)


def charts(folder,report):
    names = {"answer_correctness":"Strict","faithfulness":"Faithful","citation_accuracy":"Cite accuracy",
             "citation_completeness":"Cite coverage","unsupported_abstention":"Abstention",
             "clarification":"Clarification"}
    stats = [(name,(report["before"][metric],report["after"][metric])) for metric,name in names.items()]
    render(folder,"generation","Development generation   /   Unchanged prompt",
           "Percentages use metric-specific denominators. Counts show successes. Inspect both denominators in the report.",
           stats,[("Phase 4 %",lambda x:x[0]["value"]*100,100,1),
                  ("Control %",lambda x:x[1]["value"]*100,100,1),
                  ("Phase 4 count",lambda x:x[0]["numerator"],None,0),
                  ("Control count",lambda x:x[1]["numerator"],None,0)])


if __name__=="__main__":
    from scripts.evaluate_baseline import development
    records = collect()
    historical = read(HISTORY)
    result = compare(development(),records,historical["responses"])
    require(result["before"]==historical["summary"],"Prior scoring drift")
    result.update(retrieval=RUN_HASH,control_commit="b5715f7",attempts=len(records),retries=0,
                  responses=records)
    charts(OUT,result)
    (OUT/"generation.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
