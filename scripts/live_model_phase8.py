"""EX-008E. One authorized generation attempt per development ID, no fallback."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import sqlite3
import time

from dotenv import dotenv_values
from app.baseline.generation import Generator, ROOT, today, fingerprint, PROMPT, CONFIG
from scripts.compare_model_phase8 import CANDIDATE, prepare, payload
from scripts.control_phase8 import contexts, capture, RUN_HASH, require
from scripts.live_phase8 import LEDGER, CACHE, valid_limits, searcher
from scripts.verify_phase9 import read

CHECKPOINT = CACHE / "model-120b.json"
LIMIT = 58751


def reserve(path, day, key, stamp, saved):
    require(path.is_file() and day == today(), "Ledger unavailable or confirmation expired")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS phase8_model_e(id TEXT PRIMARY KEY, ts REAL)")
        prior = {r[0] for r in db.execute("SELECT id FROM phase8_model_e")}
        count, last = db.execute("SELECT COUNT(*), MAX(ts) FROM calls WHERE day=?", (day,)).fetchone()
        require(prior == set(saved) and key not in prior and len(prior) < 30,
                "Duplicate, missing checkpoint or spent allowance")
        require(count < CONFIG["daily_calls"] and (not last or stamp-last >= 61), "Pacing or daily cap")
        db.execute("INSERT INTO phase8_model_e VALUES (?,?)", (key, stamp))
        db.execute("INSERT INTO calls VALUES (?,?,?,?)", (day, stamp, "groq", CANDIDATE))


class Candidate(Generator):
    def authorize(self):
        secret = dotenv_values(ROOT / ".env", interpolate=False).get("GROQ_API_KEY")
        require(secret and self.provider == "groq" and self.model == CANDIDATE, "Configuration")
        reserve(LEDGER, self.day, self.key, time.time(), self.saved)
        return secret


def check(record, expected):
    require(record["request_hash"] == expected and record["model"] == CANDIDATE
            and record["request_attempted"] and not record["cached"]
            and valid_limits(record["quota"]) and record.get("error") in (None, "invalid_response")
            and "input_tokens" in record and "output_tokens" in record, "Stop and review checkpoint")
    return record["input_tokens"] + record["output_tokens"]


def run(day, requests, tokens):
    require(day == today(), "Reconfirm free account and usage")
    hashes = prepare()["candidate_request_hashes"]
    saved = read(CHECKPOINT) if CHECKPOINT.exists() else {}
    remaining = LIMIT - sum(check(v, hashes[k]) for k, v in saved.items())
    require(30-len(saved) <= requests <= 100 and remaining <= tokens <= 200000, "Quota")
    if len(saved) == 30:
        return
    gen = Candidate(RUN_HASH)
    gen.model, gen.day, gen.saved = CANDIDATE, day, saved
    search = searcher()
    for row, expected in contexts():
        key = row["id"]
        if key in saved:
            continue
        body = capture(row, expected)
        require(fingerprint(payload(CANDIDATE, body)) == hashes[key], "Request drift")
        allowance = len((PROMPT + body).encode()) + 256 + CONFIG["max_output"]
        require(allowance <= min(remaining, 8000) and requests >= 30-len(saved), "Insufficient headroom")
        gen.key, gen.quota = key, {}
        start = time.perf_counter()
        hits = search(row["question"])
        require(hits == expected, "Context drift")
        retrieval = (time.perf_counter()-start)*1000
        result = gen.answer(row["question"], hits)
        require(result["request_attempted"], "Dispatch blocked")
        result.update(utc=datetime.now(timezone.utc).isoformat(), retrieval_ms=retrieval,
                      total_ms=(time.perf_counter()-start)*1000, quota=gen.quota,
                      prompt_sha256=fingerprint(PROMPT), content_hash=fingerprint(body),
                      request_hash=hashes[key])
        saved[key] = result
        tmp = CHECKPOINT.with_suffix(".tmp")
        tmp.write_text(json.dumps(saved, indent=2), encoding="utf8")
        tmp.replace(CHECKPOINT)
        remaining -= check(result, hashes[key])
        requests = min(requests-1, int(gen.quota.get("x-ratelimit-remaining-requests", 0)))
        print(key, result["status"], remaining, requests, flush=True)
        require(remaining >= 0 and requests >= 30-len(saved), "Stop for quota review")
        if len(saved) < 30:
            time.sleep(62 if int(gen.quota.get("x-ratelimit-remaining-tokens", 0)) >= 2000 else 124)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirmed-free-utc", required=True)
    parser.add_argument("--requests", type=int, required=True)
    parser.add_argument("--tokens", type=int, required=True)
    args = parser.parse_args()
    run(args.confirmed_free_utc, args.requests, args.tokens)
