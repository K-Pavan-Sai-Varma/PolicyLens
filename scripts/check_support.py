"""Supplement the page metrics with literal support coverage, never used for ranking."""
import json
import re

from app.baseline.dense import CONFIG, OUTPUT, ROOT, chunks
from app.baseline.encoder import Encoder
from scripts.evaluate_baseline import development


def clean(text):
    return " ".join(re.sub(r"\b0([123])\b", r"\1", text).split()).replace(" | ", " ")


def contains(e, passages, source):
    if e["kind"] == "text":
        # A quote may span the fixed boundary. Only concatenate adjacent ordinals.
        for i in sorted(passages):
            combined = passages[i]
            while i+1 in passages:
                i += 1
                combined += " " + passages[i]
            # PDF uses 01, 02, 03. Chunk numbering uses 1., 2., 3.
            target = re.sub(r"^0([123]) ", r"\1. ", e["quote"])
            if clean(target) in clean(combined):
                return True
        return False
    for b in source["blocks"]:
        if b["type"] != "table" or " ".join(b["headers"]) != e["header"]:
            continue
        rows = [r for r in b["rows"] if " ".join(r) in e["quote"]]
        if " ".join(v for row in rows for v in row) != e["quote"]:
            return False
        return all(any(" | ".join(f"{k}: {v}" for k, v in zip(b["headers"], row, strict=True))
                       in text for text in passages.values()) for row in rows)
    return False


def run():
    path = ROOT / "experiments/results"
    original = json.loads((path / "EX-004-01.json").read_bytes())
    if CONFIG != original["config"]:
        raise ValueError("Not the baseline")
    pages = {(d["document_id"], p["physical_page"]): p
             for d in json.loads(OUTPUT.read_bytes())["documents"] for p in d["pages"]}
    items = {c["id"]: c for c in chunks(Encoder())}
    scores = {}
    for row, result in zip(development(), original["queries"], strict=True):
        if row["id"] != result["id"]:
            raise ValueError("Question mismatch")
        if not row["evidence"]:
            continue
        found = []
        for e in row["evidence"]:
            key = e["document_id"], e["page"]
            passages = {}
            for cid in result["chunks"]:
                item = items[cid]
                m = item["metadata"]
                if (m["document_id"], m["page"]) == key:
                    passages[m["ordinal"]] = item["text"].split("\n", 1)[1]
            found.append(contains(e, passages, pages[key]))
        scores[row["id"]] = found
    print(sum(map(sum, scores.values())), sum(map(len, scores.values())),
          sum(map(all, scores.values())), len(scores))
    print({k:v for k,v in scores.items() if not all(v)})
    (path / "EX-004-01-support.json").write_text(json.dumps(scores, indent=2)+"\n", newline="\n")


if __name__ == "__main__":
    run()
