"""Single-worker API accounting. Benchmark generators remain untouched."""
import math
import os
import sqlite3
import time
from contextlib import closing

import httpx
from dotenv import dotenv_values

from app.baseline.generation import CONFIG, PROMPT, ROOT, confirmed, today
from app.phase8.selected import selected_generator

LEDGER = ROOT / ".cache/phase4/usage.sqlite3"
MODEL = "openai/gpt-oss-120b"
DEMO_DAY = "2026-12-22"


class Limited(Exception):
    def __init__(self, seconds=None, *, code="quota_exhausted"):
        self.code = code
        self.seconds = None if seconds is None else max(1, math.ceil(seconds))


def token_bound(content):
    # Byte-level BPE upper estimate, framing margin and full output allowance.
    return len((PROMPT + content).encode()) + 512 + CONFIG["max_output"]


def reserve(content, limit, demo=False):
    bound = token_bound(content)
    if bound > 8000:
        raise Limited(code="quota_size")
    if demo and not LEDGER.is_file():
        raise Limited()
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(LEDGER)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        now, day = time.time(), today()
        db.execute("CREATE TABLE IF NOT EXISTS calls(day TEXT, ts REAL, provider TEXT, model TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS api_usage(id INTEGER PRIMARY KEY, tokens INTEGER, until REAL)")
        count, matching = db.execute(
            "SELECT count(*),sum(provider='groq' AND model=?) FROM calls WHERE day=?",
            (MODEL, day)).fetchone()
        slot = None
        if demo:
            db.execute("CREATE TABLE IF NOT EXISTS demo_20261222(slot INTEGER PRIMARY KEY, tokens INTEGER)")
            slots, used = db.execute(
                "SELECT count(*),coalesce(sum(tokens),0) FROM demo_20261222").fetchone()
            if day != DEMO_DAY or count != 49 + slots or matching != count:
                raise Limited()
            if count >= 59:
                raise Limited(code="quota_demo")
            if used + bound > 20000:
                raise Limited(code="quota_tokens")
            slot = count+1
        elif count >= min(30, limit):
            raise Limited(code="quota_daily")

        # Unknown recent legacy reservations occupy the whole minute.
        rows = db.execute(
            "SELECT c.ts,u.tokens,coalesce(u.until,0),c.day FROM calls c "
            "LEFT JOIN api_usage u ON u.id=c.rowid WHERE c.provider='groq' AND c.model=? "
            "AND c.ts>? ORDER BY c.ts", (MODEL, now-86400)).fetchall()
        # Count the verified pre-launch usage once while legacy rows remain.
        legacy = [r for r in rows if r[1] is None and r[3] == DEMO_DAY]
        daily = sum(cost if cost is not None else 8000 for _, cost, _, d in rows
                    if cost is not None or d != DEMO_DAY)
        if legacy:
            daily += 68951 + max(0, len(legacy)-49)*8000
        if len(rows) >= 100 or daily+bound > 200000:
            raise Limited(code="quota_rolling")
        wait = max((until-now for _, _, until, _ in rows), default=0)
        recent = [(ts, cost or 8000) for ts, cost, _, _ in rows if ts > now-60]
        total = sum(cost for _, cost in recent)
        for i, (ts, cost) in enumerate(recent):
            if len(recent)-i < 10 and total+bound <= 8000:
                break
            wait = max(wait, ts+60-now)
            total -= cost
        if wait > 0:
            raise Limited(wait)
        row = db.execute("INSERT INTO calls VALUES (?,?,?,?)", (day, now, "groq", MODEL)).lastrowid
        db.execute("INSERT INTO api_usage VALUES (?,?,0)", (row, bound))
        if demo:
            db.execute("INSERT INTO demo_20261222 VALUES (?,?)", (slot, bound))
        return row, slot


def api_generator(*, demo=False, ledger=None, session=None):
    generator = selected_generator()
    if generator.model != MODEL or generator.provider != "groq":
        raise ValueError("Unexpected generator")
    original = generator.request
    limit = 0
    authorized_day = None

    def authorize():
        nonlocal limit, authorized_day
        authorized_day = today()
        env = {**dotenv_values(ROOT/".env", interpolate=False), **os.environ}
        limit = int(env.get("GROQ_CALL_BUDGET") or 0)
        if 0 < limit <= 30 and confirmed(env.get("GROQ_FREE_CONFIRMED_UTC")):
            return env.get("GROQ_API_KEY")

    def request(key, content):
        if ledger is None:
            row, slot = reserve(content, limit, demo)
        else:
            row = ledger.reserve(token_bound(content), limit, session, authorized_day)
        try:
            reply, inp, out = original(key, content)
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != 429:
                raise
            value = exc.response.headers.get("retry-after", "")
            delay = int(value) if value.isdigit() and len(value) <= 6 else 60
            if ledger is not None:
                ledger.settle(row, wait=delay)
            else:
                with closing(sqlite3.connect(LEDGER)) as db, db:
                    db.execute("UPDATE api_usage SET until=? WHERE id=?", (time.time()+delay, row))
            raise Limited(delay) from None
        if type(inp) is int and type(out) is int and inp > 0 and out >= 0:
            if ledger is not None:
                ledger.settle(row, tokens=inp+out)
                return reply, inp, out
            with closing(sqlite3.connect(LEDGER)) as db, db:
                db.execute("UPDATE api_usage SET tokens=? WHERE id=?", (inp+out, row))
                if slot:
                    db.execute("UPDATE demo_20261222 SET tokens=? WHERE slot=?", (inp+out, slot))
        return reply, inp, out

    generator.authorize = authorize
    generator.request = request
    return generator
