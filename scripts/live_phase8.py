"""One approved, checkpointed Groq control. No prompt or provider alternatives."""
import argparse
from datetime import datetime, timezone
import json
import sqlite3
from contextlib import closing
import time
import uuid

from dotenv import dotenv_values
from app.baseline.generation import CONFIG, Generator, ROOT, today, fingerprint, PROMPT
from app.phase5.scoring import require
from scripts.control_phase8 import contexts, capture, manifest, OUT, RUN_HASH
from scripts.run_phase6 import Cpu, dense, build, pages

CACHE = ROOT/".cache/phase8"
LEDGER = ROOT/".cache/phase4/usage.sqlite3"
MAX_CALLS = 30


def reserve(path,ident,stamp,day):
    """Reserve in the existing daily ledger and a durable one-use-per-ID registry."""
    require(path.is_file() and day==today(),"Ledger or UTC confirmation missing")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS phase8_control(id TEXT PRIMARY KEY, ts REAL)")
        if db.execute("SELECT 1 FROM phase8_control WHERE id=?",(ident,)).fetchone():
            raise ValueError("Previously reserved ID without checkpoint. Review before resuming.")
        count,last = db.execute("SELECT COUNT(*),MAX(ts) FROM calls WHERE day=?",(day,)).fetchone()
        used = db.execute("SELECT COUNT(*) FROM phase8_control").fetchone()[0]
        require(count < CONFIG["daily_calls"]+MAX_CALLS and used < MAX_CALLS,"Budget exhausted")
        if last and stamp-last<61:
            return 62-(stamp-last)
        db.execute("INSERT INTO phase8_control VALUES (?,?)",(ident,stamp))
        db.execute("INSERT INTO calls VALUES (?,?,?,?)",(day,stamp,"groq",CONFIG["model"]))
    return 0


class Control(Generator):
    def __init__(self,day):
        super().__init__(RUN_HASH)
        self.day = day
        self.quota = {}

    def authorize(self):
        key = dotenv_values(ROOT/".env",interpolate=False).get("GROQ_API_KEY")
        require(key and self.day==today(),"Free account check required")
        wait = reserve(LEDGER,self.ident,time.time(),self.day)
        require(wait==0,"Pacing guard")
        return key


def searcher():
    import chromadb
    from chromadb.config import Settings
    enc = Cpu("L6")
    items = build(pages(),enc,"fixed",256,0)
    keys = sorted(items)
    client = chromadb.PersistentClient(path=str(CACHE/uuid.uuid4().hex),
                                       settings=Settings(anonymized_telemetry=False))
    db = client.create_collection("control",embedding_function=None,
                                  configuration={"hnsw":{"space":"cosine","num_threads":1}})
    db.add(ids=keys,embeddings=enc.encode([items[k]["text"] for k in keys]),
           documents=[items[k]["text"] for k in keys],metadatas=[items[k]["metadata"] for k in keys])
    return lambda question:[dict(id=k,**items[k]) for k,_ in dense(question,enc,db)[:20][:4]]


def reserve_tokens(row,hits):
    # Conservative byte allowance for these text inputs, plus template and completion headroom.
    return len((PROMPT+capture(row,hits)).encode("utf8"))+256+CONFIG["max_output"]


def valid_limits(headers):
    return (headers.get("x-ratelimit-limit-requests")=="100" and
            headers.get("x-ratelimit-limit-tokens")=="8000")


def run(day,requests,tokens):
    require(day==today(),"Current free plan confirmation required")
    plan = manifest()
    require(plan==json.loads((OUT/"control-inputs.json").read_bytes()),"Request drift")
    CACHE.mkdir(exist_ok=True,parents=True)
    path = CACHE/"control.json"
    done = json.loads(path.read_bytes()) if path.exists() else {}
    for ident,r in done.items():
        require(r["content_hash"]==plan["records"][ident]["content_hash"] and
                r["prompt_sha256"]==plan["prompt"] and r["model"]==plan["model"],"Checkpoint drift")
    remaining = MAX_CALLS-len(done)
    if not remaining:
        return
    require(remaining<=requests<=100 and remaining*2000<=tokens<=200000,"Insufficient verified headroom")
    gen = Control(day)
    search = searcher()
    for row,expected in contexts():
        ident = row["id"]
        if ident in done:
            continue
        gen.ident = ident
        gen.quota = {}
        need = reserve_tokens(row,expected)
        if requests<=0 or min(tokens,8000)<need or day!=today():
            break
        start = time.perf_counter()
        hits = search(row["question"])
        require(hits==expected,"Unexpected live context")
        retrieval = (time.perf_counter()-start)*1000
        result = gen.answer(row["question"],hits)
        total = (time.perf_counter()-start)*1000
        if not result["request_attempted"]:
            print("Stopped before request",flush=True)
            break
        result.update(utc=datetime.now(timezone.utc).isoformat(),retrieval_ms=retrieval,
                      total_ms=total,quota=gen.quota,prompt_sha256=fingerprint(PROMPT),
                      content_hash=plan["records"][ident]["content_hash"])
        done[ident] = result
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(done,indent=2),encoding="utf8")
        tmp.replace(path)
        print(ident,result["status"],result.get("error"),flush=True)
        if result.get("error") not in (None,"invalid_response") or "input_tokens" not in result:
            break
        if not valid_limits(gen.quota):
            print("Limits changed or unavailable",flush=True)
            break
        requests = min(requests-1,int(gen.quota.get("x-ratelimit-remaining-requests",0)))
        tokens -= result["input_tokens"]+result["output_tokens"]
        if requests<=0 or tokens<2000 or len(done)==MAX_CALLS:
            break
        minute = int(gen.quota.get("x-ratelimit-remaining-tokens",0))
        # 62 seconds already covers a whole minute. Add a second window under pressure.
        time.sleep(62 if minute>=2000 else 124)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirmed-free-utc",required=True)
    parser.add_argument("--remaining-requests",required=True,type=int)
    parser.add_argument("--remaining-tokens",required=True,type=int)
    args = parser.parse_args()
    run(args.confirmed_free_utc,args.remaining_requests,args.remaining_tokens)
