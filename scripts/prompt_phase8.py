"""EX-008B. One isolated process and one immutable prompt-only experiment."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import sqlite3
import time
from unittest.mock import patch

from dotenv import dotenv_values
from app.baseline import generation
from app.baseline.generation import ROOT, CONFIG, Generator, fingerprint, today
from scripts.control_phase8 import manifest, contexts, capture, OUT, RUN_HASH, require
from scripts.live_phase8 import LEDGER, CACHE, searcher, valid_limits
from scripts.prepare_encoder import digest

BASE = "dfbd8d5ea9bb5c9a48fb3c8550c53983b8ddddcd"
FROZEN = OUT/"generation.json"
PROMPT = generation.PROMPT + """
Check every requested part across the supplied passages. If an essential user detail is missing,
return clarify with one direct question only, even if conditional answers are possible.
If evidence cannot establish the requested rule, return insufficient. Never infer personal facts.
Otherwise state the applicable decision directly, avoiding ambiguous yes/no openings.
Include all relevant eligibility thresholds, conditions, exceptions, restrictions, approvals,
deadlines, counting rules and calculation steps with units. Distinguish required actions from
optional ones and requests from approvals. Combine complementary rules across sources.
Use event dates to check applicability. Explain any relevant superseded rule and effective
cutoff. Do not extend a general permission to a restricted group.
Verify every statement against evidence. Cite every passage needed for the answer.
Omit unsupported advice, assumptions and extra recommendations. Check for contradictions."""
LIMIT = 60806
CHECKPOINT = CACHE/"prompt-b.json"


def verify_inputs():
    require(digest(FROZEN)=="e23d0db6a69615e1c58c36e1bb6336c9af00a63fc68492e58ac84687ee844c98",
            "Control changed")
    plan = manifest()
    require(plan==json.loads((OUT/"control-inputs.json").read_bytes()),"Manifest drift")
    plan["prompt"] = fingerprint(PROMPT)
    return plan


def reserve(db_path,day,ident,stamp):
    require(db_path.is_file() and day==today(),"Missing ledger or expired confirmation")
    with closing(sqlite3.connect(db_path)) as db,db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS phase8_prompt_b(id TEXT PRIMARY KEY,ts REAL)")
        used = db.execute("SELECT COUNT(*) FROM phase8_prompt_b").fetchone()[0]
        count,last = db.execute("SELECT COUNT(*),MAX(ts) FROM calls WHERE day=?",(day,)).fetchone()
        require(used<30 and count<90 and (not last or stamp-last>=61),"Budget or pacing")
        require(not db.execute("SELECT 1 FROM phase8_prompt_b WHERE id=?",(ident,)).fetchone(),
                "Previously attempted without saved result")
        db.execute("INSERT INTO phase8_prompt_b VALUES (?,?)",(ident,stamp))
        db.execute("INSERT INTO calls VALUES (?,?,?,?)",(day,stamp,"groq",CONFIG["model"]))


class Experiment(Generator):
    def authorize(self):
        secret = dotenv_values(ROOT/".env",interpolate=False).get("GROQ_API_KEY")
        require(secret and self.provider=="groq","Unavailable")
        reserve(LEDGER,self.day,self.ident,time.time())
        return secret


def run(day,requests,tokens):
    require(day==today(),"Reverify current Free status")
    plan = verify_inputs()
    done = json.loads(CHECKPOINT.read_bytes()) if CHECKPOINT.exists() else {}
    for key,r in done.items():
        require(r["prompt_sha256"]==plan["prompt"] and
                r["content_hash"]==plan["records"][key]["content_hash"] and
                valid_limits(r["quota"]) and "output_tokens" in r,"Invalid checkpoint")
    if len(done)==30:
        return
    remaining = LIMIT-sum(r["input_tokens"]+r["output_tokens"] for r in done.values())
    require(30-len(done)<=requests<=100 and remaining<=tokens<=200000,"Quota")
    gen = Experiment(RUN_HASH)
    gen.day = day
    search = searcher()
    for row,expected in contexts():
        key = row["id"]
        if key in done:
            continue
        body = capture(row,expected)
        needed = len((PROMPT+body).encode())+256+CONFIG["max_output"]
        require(fingerprint(body)==plan["records"][key]["content_hash"],"Request drift")
        if requests<1 or needed>min(8000,tokens,remaining) or day!=today():
            break
        gen.ident,gen.quota = key,{}
        start = time.perf_counter()
        hits = search(row["question"])
        require(hits==expected,"Context drift")
        retrieval = (time.perf_counter()-start)*1000
        # Use the same provider, validation, cache and serialization in this single-threaded CLI.
        with patch.object(generation,"PROMPT",PROMPT):
            r = gen.answer(row["question"],hits)
        if not r["request_attempted"]:
            print("Stopped before dispatch",flush=True)
            break
        r.update(utc=datetime.now(timezone.utc).isoformat(),retrieval_ms=retrieval,
                 total_ms=(time.perf_counter()-start)*1000,quota=gen.quota,
                 prompt_sha256=plan["prompt"],content_hash=fingerprint(body))
        done[key] = r
        tmp = CHECKPOINT.with_suffix(".tmp")
        tmp.write_text(json.dumps(done,indent=2),encoding="utf8")
        tmp.replace(CHECKPOINT)
        print(key,r["status"],r.get("error"),flush=True)
        if (r.get("error") not in (None,"invalid_response") or not valid_limits(gen.quota)
                or "input_tokens" not in r):
            break
        used = r["input_tokens"]+r["output_tokens"]
        remaining -= used
        tokens -= used
        requests = min(requests-1,int(gen.quota.get("x-ratelimit-remaining-requests",0)))
        if requests<30-len(done) or len(done)==30:
            break
        time.sleep(62 if int(gen.quota.get("x-ratelimit-remaining-tokens",0))>=2000 else 124)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirmed-free-utc",required=True)
    parser.add_argument("--requests",type=int,required=True)
    parser.add_argument("--tokens",type=int,required=True)
    args = parser.parse_args()
    run(args.confirmed_free_utc,args.requests,args.tokens)
