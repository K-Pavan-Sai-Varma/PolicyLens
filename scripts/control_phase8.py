"""Build the Phase 8 control manifest using the frozen generator's own serialization."""
import json
from unittest.mock import patch
from app.baseline.generation import Generator, PROMPT, CONFIG, fingerprint
from app.phase8.sources import Catalog, digest
from app.phase5.scoring import pages, evidence_flags, require
from scripts.evaluate_baseline import development, RESULTS, DEV_HASH

OUT = RESULTS/"phase8"
RUN = RESULTS/"phase7/run.json"
RUN_HASH = "c4ccb122c94c1f0b6925062bdbb22b83f1d02200706dedbed287e7157c8577e7"
HISTORY = RESULTS/"EX-004-01-generation.json"


def catalog_from_snapshot():
    data = json.loads((RESULTS/"phase6/search.json").read_bytes())
    return Catalog(data["keys"],data["metadata"])


def contexts():
    require(digest(RUN)==RUN_HASH,"Selected retrieval changed")
    data = json.loads(RUN.read_bytes())
    catalog = catalog_from_snapshot()
    require(data["development"]==DEV_HASH and data["plan"]["control"]==[20,4],"Control drift")
    for row in development():
        pool = data["queries"][row["id"]]["dense"]
        require(len(pool)==20,"Candidate pool drift")
        yield row,catalog.hits([data["keys"][i] for i,_ in pool[:4]])


def capture(row,hits):
    gen = Generator(RUN_HASH)
    with patch.object(gen,"authorize",return_value=True), patch.object(
            gen,"request",return_value=(dict(status="insufficient",answer="",citations=[]),0,0)) as mock:
        gen.answer(row["question"],hits)
        mock.assert_called_once()
        return mock.call_args.args[1]


def manifest():
    old = json.loads(HISTORY.read_bytes())["responses"]
    source = pages()
    records = {}
    for row,hits in contexts():
        key = row["id"]
        content = capture(row,hits)
        require(old[key]["prompt_sha256"]==fingerprint(PROMPT) and old[key]["model"]==CONFIG["model"],
                "Historical configuration drift")
        body = json.loads(content)
        require(body["question"]==row["question"] and len(body["evidence"])==4,"Serialization")
        for i,(part,h) in enumerate(zip(body["evidence"],hits,strict=True),1):
            m = h["metadata"]
            require(part==dict(index=i,text=h["text"],version=m["version"],effective=m["effective_date"]),
                    "Changed evidence")
        flags = evidence_flags(row,[h["metadata"] for h in hits],source)
        records[key] = dict(chunks=[h["id"] for h in hits],support=flags,
                            content_hash=fingerprint(content),characters=len(PROMPT)+len(content),
                            context_tokens=sum(h["metadata"]["tokens"] for h in hits))
    require(len(records)==30 and sum(len(r["support"]) for r in records.values())==45
            and all(all(r["support"]) for r in records.values()),"Evidence regression")
    # Rough planning estimate only. Scale prior actual input by the ratio of context token totals.
    estimate = round(sum(v["input_tokens"] for v in old.values())*
                     sum(v["context_tokens"] for v in records.values())/21606)
    return dict(retrieval=RUN_HASH,development=DEV_HASH,provider=CONFIG["provider"],model=CONFIG["model"],
                prompt=fingerprint(PROMPT),temperature=CONFIG["temperature"],reasoning="low",
                max_output=CONFIG["max_output"],planned_calls=len(records),estimated_input=estimate,
                max_completion_total=len(records)*CONFIG["max_output"],records=records)


if __name__ == "__main__":
    result = manifest()
    OUT.mkdir(exist_ok=True)
    (OUT/"control-inputs.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result["estimated_input"],result["max_completion_total"])
