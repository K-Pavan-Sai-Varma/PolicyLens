"""EX-009 single-pass runner. Only use with explicit protected evaluation approval."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import sqlite3
import time
from unittest.mock import patch

from dotenv import dotenv_values
from app.baseline.generation import ROOT, CONFIG, PROMPT, today
from app.phase8.flow import answer
from app.phase8.selected import LOCK, selected_generator
from scripts.control_phase8 import catalog_from_snapshot, require
from scripts.live_phase8 import LEDGER, searcher, valid_limits
from scripts.summary_phase9 import selected
from scripts.verify_phase9 import DATA, read, digest
from scripts.verify_evaluation import audit

DAY = "2026-12-22"
PRIVATE = ROOT / ".cache/phase9"
CHECKPOINT = PRIVATE / "private.json"
LIMIT = 40000


def rows():
    path = DATA / "held_out.json"
    require(digest(path) == read(LOCK)["protected_expected_sha256"], "Release drift")
    return read(path)["records"]


def reserve(path, day, stamp, index, prior, model):
    require(path.is_file() and day == DAY, "No allowance")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS ex009(slot INTEGER PRIMARY KEY, ts REAL)")
        used = {r[0] for r in db.execute("SELECT slot FROM ex009")}
        count, last = db.execute("SELECT COUNT(*),MAX(ts) FROM calls WHERE day=?", (day,)).fetchone()
        require(used == set(prior) and index not in used and 0 <= index < 20, "Attempt blocked")
        require(count == 30+len(used) and count < 50 and stamp-last >= 62, "Ledger or pacing")
        db.execute("INSERT INTO ex009 VALUES (?,?)", (index, stamp))
        db.execute("INSERT INTO calls VALUES (?,?,?,?)", (day, stamp, "groq", model))


def once(index, question, search, catalog, prior, remaining):
    gen = selected_generator()
    stats = {}
    send = gen.request

    def dispatch(key, body):
        estimate = len((PROMPT+body).encode()) + 256 + CONFIG["max_output"]
        require(estimate <= min(remaining, 8000), "Insufficient token headroom")
        reserve(LEDGER, today(), time.time(), index, prior, gen.model)
        stats["attempt"] = True
        start = time.perf_counter()
        reply, inp, out = send(key, body)
        stats.update(input_tokens=inp, output_tokens=out, quota=gen.quota,
                     generation_ms=(time.perf_counter()-start)*1000)
        return reply, inp, out

    def authorize():
        key = dotenv_values(ROOT/".env", interpolate=False).get("GROQ_API_KEY")
        require(key and today() == DAY, "Missing confirmation")
        return key

    start = time.perf_counter()
    hits = search(question)
    retrieval = (time.perf_counter()-start)*1000
    with patch.object(gen, "authorize", authorize), patch.object(gen, "request", dispatch):
        result = answer(question, hits, catalog, gen)
    total = (time.perf_counter()-start)*1000
    keys = [h["id"] for h in hits]
    return dict(status=result["status"], answer=result["answer"], keys=keys,
                cited_ranks=[keys.index(c["chunk_id"])+1 for c in result["citations"]],
                retrieval_ms=retrieval, total_ms=total, utc=datetime.now(timezone.utc).isoformat(), **stats)


def run():
    require(today() == DAY, "Approval window closed")
    selected()
    audit(full=True)
    PRIVATE.mkdir(exist_ok=True)
    done = read(CHECKPOINT) if CHECKPOINT.exists() else []
    prior = []
    remaining = LIMIT
    search = None
    catalog = catalog_from_snapshot()
    for i, row in enumerate(rows()):
        if i == len(done):
            if search is None:
                search = searcher()
            record = once(i, row["question"], search, catalog, prior, remaining)
            done.append(record)
            tmp = CHECKPOINT.with_suffix(".tmp")
            tmp.write_text(json.dumps(done, indent=2), encoding="utf8")
            tmp.replace(CHECKPOINT)
            print(i+1, record["status"], flush=True)
        record = done[i]
        if record.get("attempt"):
            prior.append(i)
            require(valid_limits(record.get("quota", {})), "Stop for quota or usage review")
            remaining -= record["input_tokens"] + record["output_tokens"]
            require(remaining >= 0 and int(record["quota"]["x-ratelimit-remaining-requests"]) >= 19-i,
                    "Review quota")
            if i+1 == len(done) and i < 19:
                time.sleep(62)
        else:
            require(record["status"] in ("clarify", "refuse", "insufficient"), "Dispatch blocked")
    print("Attempts", len(prior), "tokens", LIMIT-remaining)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--approved-ex009", action="store_true", required=True)
    parser.parse_args()
    run()
