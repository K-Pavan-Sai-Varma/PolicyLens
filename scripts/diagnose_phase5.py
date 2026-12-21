"""Independent recheck using Phase 4 chunk IDs. Re-encode locally, never touch its index."""
import json
from app.baseline.dense import chunks, Encoder
from scripts.verify_phase4 import check_ranks
from scripts.evaluate_baseline import development, RESULTS
from app.phase5.scoring import (pages, page_text, evidence_flags, require, OUT, locate)


def run():
    rows = development()
    saved = json.loads((RESULTS / "EX-004-01.json").read_bytes())
    flags = json.loads((RESULTS / "EX-004-01-support.json").read_bytes())
    require(check_ranks(rows, saved) == 27, "Wrong denominator")
    source = pages()
    encoder = Encoder()
    items = list(chunks(encoder))
    by_id = {}
    for c in items:
        m = c["metadata"].copy()
        body = page_text(source[m["document_id"], m["page"]])
        piece = c["text"].split("\n",1)[1]
        start = body.index(piece)
        by_id[c["id"]] = dict(m, start=start, end=start+len(piece))
    vectors = encoder.encode([c["text"] for c in items])
    details = {}
    for row, rec in zip(rows, saved["queries"], strict=True):
        if not row["evidence"]:
            continue
        hits = [by_id[k] for k in rec["chunks"]]
        found = evidence_flags(row, hits, source)
        legacy = flags[row["id"]]
        if legacy != found:
            print("Scoring difference", row["id"], legacy, found)
        if all(found) and all(legacy):
            continue
        scores = vectors @ encoder.encode([row["question"]])[0]
        order = scores.argsort()[::-1]
        require([items[i]["id"] for i in order[:5]] == rec["chunks"], "Cosine mismatch")
        misses = []
        for n, (ev, ok) in enumerate(zip(row["evidence"], found, strict=True)):
            if ok and legacy[n]:
                continue
            key = (ev["document_id"], ev["page"])
            body = page_text(source[key])
            a,b = locate(source[key],ev)
            candidates = []
            for rank, i in enumerate(order, 1):
                m = by_id[items[i]["id"]]
                if (m["document_id"],m["page"]) == key:
                    candidates.append(dict(rank=rank, ordinal=m["ordinal"], cosine=float(scores[i]),
                                           tokens=m["tokens"], start=m["start"], end=m["end"],
                                           intersects=a<m["end"] and b>m["start"]))
            misses.append(dict(evidence_number=n+1, section=source[key]["section_id"],
                               canonical_found=ok, legacy_found=legacy[n], kind=ev["kind"], span=[a,b], chunks=candidates,
                               boundary=body[candidates[0]["end"]-30:candidates[0]["end"]+30]
                               if candidates[0]["ordinal"]==0 else body[candidates[0]["start"]-30:candidates[0]["start"]+30]))
        details[row["id"]] = dict(fifth_score=rec["scores"][-1], missing=misses)
    print(json.dumps(details))
    (OUT / "diagnosis.json").write_text(json.dumps(details, indent=2)+"\n",encoding="utf8")


if __name__ == "__main__":
    run()
