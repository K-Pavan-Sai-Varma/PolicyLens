"""One primary attempt and at most one quota-only fallback per question."""

import math
import os
import sqlite3
import time
from contextlib import closing

import httpx
from dotenv import dotenv_values

from app.baseline.generation import CONFIG, PROMPT, ROOT, Generator, today
from app.phase8.selected import selected_generator

LEDGER = ROOT / ".cache/phase4/usage.sqlite3"
MODEL = "openai/gpt-oss-120b"


class Limited(Exception):
    def __init__(self, seconds=None, *, code="quota_exhausted"):
        self.code = code
        self.seconds = None if seconds is None else max(1, math.ceil(seconds))


def token_bound(content):
    # Byte-level BPE upper estimate, framing margin and full output allowance.
    return len((PROMPT + content).encode()) + 512 + CONFIG["max_output"]


class Exhausted(Limited):
    """A provider quota is exhausted, distinct from local protective throttling."""


def check_window(rows, now, bound, provider="groq"):
    # Rows are ordered by time, in Unix seconds. Provider responses cover
    # organization/project activity that this ledger cannot see.
    wait = max((until - now for _, _, until in rows if until), default=0)
    if wait > 0:
        raise Exhausted(wait)
    if provider != "groq":
        return  # Gemini limits vary by project. Honor its 429 and Retry-After.
    if bound > 8000:
        raise Limited(code="quota_size")
    if len(rows) >= 100:
        raise Exhausted()
    if sum(cost for _, cost, _ in rows) + bound > 200000:
        raise Limited(code="quota_rolling")
    recent = [(stamp, cost) for stamp, cost, _ in rows if stamp > now - 60]
    if len(recent) >= 10:
        raise Exhausted(recent[-10][0] + 60 - now)
    total = sum(cost for _, cost in recent)
    for stamp, cost in recent:
        if total + bound <= 8000:
            break
        wait = stamp + 60 - now
        total -= cost
    if wait > 0:
        raise Limited(wait)


def reserve(bound, provider, model):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(LEDGER)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS calls(day TEXT, ts REAL, provider TEXT, model TEXT)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS api_usage(id INTEGER PRIMARY KEY, tokens INTEGER, until REAL)"
        )
        now = time.time()
        rows = db.execute(
            "SELECT c.ts, coalesce(u.tokens,8000), u.until FROM calls c "
            "LEFT JOIN api_usage u ON u.id=c.rowid WHERE c.provider=? AND c.model=? "
            "AND c.ts>? ORDER BY c.ts",
            (provider, model, now - 86400),
        ).fetchall()
        check_window(rows, now, bound, provider)
        row = db.execute(
            "INSERT INTO calls VALUES (?,?,?,?)", (today(), now, provider, model)
        ).lastrowid
        db.execute("INSERT INTO api_usage VALUES (?,?,0)", (row, bound))
        return row


def api_generator(*, ledger=None, session=None):
    generator = selected_generator()
    if generator.model != MODEL or generator.provider != "groq":
        raise ValueError("Unexpected generator")
    original = generator.request
    env = {**dotenv_values(ROOT / ".env", interpolate=False), **os.environ}

    def settle(row, tokens=None, wait=None):
        if ledger is not None:
            ledger.settle(row, tokens=tokens, wait=wait)
        else:
            with closing(sqlite3.connect(LEDGER)) as db, db:
                db.execute(
                    "UPDATE api_usage SET tokens=coalesce(?,tokens),until=? WHERE id=?",
                    (tokens, time.time() + wait if wait else 0, row),
                )

    def attempt(client, send, key, content):
        bound = token_bound(content)
        row = (
            reserve(bound, client.provider, client.model)
            if ledger is None
            else ledger.reserve(bound, session, client.provider)
        )
        try:
            reply, inp, out = send(key, content)
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != 429:
                raise
            value = exc.response.headers.get("retry-after", "")
            delay = max(1, int(value)) if value.isdigit() and len(value) <= 6 else 60
            settle(row, wait=delay)
            raise Exhausted(delay) from None
        if type(inp) is int and type(out) is int and inp > 0 and out >= 0:
            settle(row, tokens=inp + out)
        return reply, inp, out

    def request(key, content):
        try:
            return attempt(generator, original, key, content)
        except Exhausted:
            fallback_key = env.get("GEMINI_API_KEY")
            if not fallback_key:
                raise Limited(code="quota_exhausted") from None
        # Same evidence and system prompt. Generator.answer validates the
        # returned JSON and citations exactly once, regardless of provider.
        gemini = Generator(generator.index_key, provider="gemini")
        try:
            return attempt(gemini, gemini.request, fallback_key, content)
        except Exhausted:
            raise Limited(code="quota_exhausted") from None

    generator.authorize = lambda: env.get("GROQ_API_KEY")
    generator.request = request
    return generator
