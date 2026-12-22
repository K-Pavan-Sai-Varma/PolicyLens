"""One approved loopback demonstration. Expires at UTC midnight, even on restart."""
import os
import sqlite3
import time
from contextlib import closing

from dotenv import dotenv_values

from app.api.main import Settings, create_app
from app.baseline.generation import CONFIG, PROMPT, ROOT, today
from app.phase8.selected import selected_generator

DAY = "2026-12-22"
LEDGER = ROOT / ".cache/phase4/usage.sqlite3"
MODEL = "openai/gpt-oss-120b"


def connect():
    return sqlite3.connect(LEDGER.resolve().as_uri() + "?mode=rw", uri=True)


def reserve(content):
    # Byte-level BPE takes at most one token per input byte. Reserve additional
    # provider chat framing and all possible completion tokens before dispatch.
    bound = len((PROMPT + content).encode()) + 512 + CONFIG["max_output"]
    with closing(connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        now = time.time()
        if today() != DAY or bound > 8000:
            raise ValueError("Expired or too large")
        db.execute("CREATE TABLE IF NOT EXISTS demo_20261222(slot INTEGER PRIMARY KEY, tokens INTEGER)")
        count, last, matching = db.execute(
            "SELECT count(*),max(ts),sum(provider='groq' AND model=?) FROM calls WHERE day=?",
            (MODEL, DAY)).fetchone()
        slots, used = db.execute(
            "SELECT count(*),coalesce(sum(tokens),0) FROM demo_20261222").fetchone()
        if (count != 49 + slots or matching != count or count >= 59 or now-last < 61
                or used + bound > 20000):
            raise ValueError("Demo allowance unavailable")
        db.execute("INSERT INTO calls VALUES (?,?,?,?)", (DAY, now, "groq", MODEL))
        db.execute("INSERT INTO demo_20261222 VALUES (?,?)", (count+1, bound))
        return count+1


def demo_generator():
    generator = selected_generator()
    if generator.model != MODEL or generator.provider != "groq":
        raise ValueError("Unexpected generator")
    original = generator.request

    def authorize():
        if today() != DAY or not Settings().enabled():
            return None
        return os.getenv("GROQ_API_KEY") or dotenv_values(ROOT/".env", interpolate=False).get("GROQ_API_KEY")

    def request(key, content):
        slot = reserve(content)
        # Keep the full reservation on failure, including timeouts. Never retry.
        reply, inp, out = original(key, content)
        if type(inp) is int and type(out) is int and inp > 0 and out >= 0:
            with closing(connect()) as db, db:
                db.execute("UPDATE demo_20261222 SET tokens=? WHERE slot=?", (inp+out, slot))
        return reply, inp, out

    generator.authorize = authorize
    generator.request = request
    return generator


if __name__ == "__main__":
    import uvicorn

    settings = Settings()
    if today() != DAY or not settings.enabled():
        raise SystemExit("Demo expired or missing explicit live configuration")
    uvicorn.run(create_app(settings=settings, generator_factory=demo_generator),
                host="127.0.0.1", port=8000, access_log=False, proxy_headers=False)
