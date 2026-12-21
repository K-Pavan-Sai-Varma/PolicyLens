"""Literal passage scoring using only retrieved source intervals (development only)."""
import json
import re
from app.baseline.dense import units, OUTPUT, CONFIG, ROOT
from scripts.prepare_encoder import digest

OUT = ROOT / "experiments/results/phase5"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pages():
    require(digest(OUTPUT) == CONFIG["snapshot_sha256"], "Snapshot changed")
    return {(d["document_id"], p["physical_page"]): p
            for d in json.loads(OUTPUT.read_bytes())["documents"] for p in d["pages"]}


def page_text(page):
    return "\n".join(text for _, text, _ in units(page))


def locate(page, evidence):
    """Map the exact quote to canonical body characters, including repeated table headers."""
    if evidence["kind"] == "table":
        b = next(b for b in page["blocks"] if b["type"] == "table")
        require(evidence["header"] == " ".join(b["headers"]), "Header mismatch")
        rows = [r for r in b["rows"] if " ".join(r) in evidence["quote"]]
        require(" ".join(v for r in rows for v in r) == evidence["quote"], "Row mismatch")
        target = " ".join(" | ".join(f"{h}: {v}" for h, v in zip(b["headers"], r, strict=True))
                          for r in rows)
    else:
        # Only rewrite numbered procedure markers. Preserve dates and policy references.
        target = evidence["quote"]
        for b in page["blocks"]:
            if b["type"] == "step":
                n = b["number"]
                marker = f"{n:02} " + b["text"][:16]
                target = target.replace(marker, f"{n}. " + b["text"][:16])
    body = page_text(page).replace("\n", " ")
    require(body.count(target) == 1, f"Non-unique evidence: {target}")
    start = body.index(target)
    return start, start + len(target)


def covered(body, span, intervals):
    """Ignore separators between adjacent pieces, never bridge a missing word."""
    cursor, end = span
    for left, right in sorted(intervals):
        if left > cursor and body[cursor:min(left, end)].strip():
            return False
        cursor = max(cursor, right)
        if cursor >= end:
            return True
    return not body[cursor:end].strip()


def evidence_flags(row, hits, source):
    flags = []
    for ev in row["evidence"]:
        key = ev["document_id"], ev["page"]
        page = source[key]
        ranges = [(m["start"], m["end"]) for m in hits if (m["document_id"], m["page"]) == key]
        flags.append(covered(page_text(page), locate(page, ev), ranges))
    return flags
