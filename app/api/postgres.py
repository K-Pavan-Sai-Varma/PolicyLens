"""Persistent quota for the hosted entrypoint. No credentials or prompts in the ledger."""

import os
import re
from datetime import timedelta, timezone

import certifi
import psycopg
from psycopg.conninfo import conninfo_to_dict

from .quota import Limited


class LedgerUnavailable(Exception):
    pass


def neon_connection():
    try:
        cfg = conninfo_to_dict(os.environ["POLICYLENS_DATABASE_URL"])
        if (
            cfg.get("dbname") != "policylens"
            or cfg.get("user") != "policylens_runtime"
            or not re.fullmatch(
                r"ep-[a-z0-9-]+[.][a-z0-9.-]+[.]neon[.]tech", cfg.get("host", "")
            )
            or not cfg.get("password")
            or set(cfg)
            - {
                "host",
                "port",
                "user",
                "password",
                "dbname",
                "sslmode",
                "channel_binding",
            }
        ):
            raise LedgerUnavailable()
        return psycopg.connect(
            **{k: cfg[k] for k in ("host", "user", "password", "dbname")},
            port=5432,
            sslmode="verify-full",
            sslrootcert=certifi.where(),
            channel_binding="require",
            connect_timeout=8,
            prepare_threshold=None,
        )
    except (KeyError, ValueError, psycopg.Error):
        raise LedgerUnavailable() from None


def check_window(rows, now, bound):
    if bound > 8000:
        raise Limited(code="quota_size")
    if len(rows) >= 100 or sum(cost for _, cost, _ in rows) + bound > 200000:
        raise Limited(code="quota_rolling")
    recent = [
        (stamp, cost) for stamp, cost, _ in rows if (now - stamp).total_seconds() < 60
    ]
    total = sum(cost for _, cost in recent)
    wait = max(
        ((until - now).total_seconds() for _, _, until in rows if until), default=0
    )
    for i, (stamp, cost) in enumerate(recent):
        if len(recent) - i < 10 and total + bound <= 8000:
            break
        wait = max(wait, 60 - (now - stamp).total_seconds())
        total -= cost
    if wait > 0:
        raise Limited(wait)


class Ledger:
    def __init__(self, connect=neon_connection, *, preview_demo=False):
        self.connect = connect
        self.preview_demo = preview_demo

    @staticmethod
    def state(db):
        db.execute("SET LOCAL lock_timeout = '3s'")
        db.execute("SET LOCAL statement_timeout = '5s'")
        row = db.execute(
            "SELECT last_id FROM policylens.guard WHERE singleton FOR UPDATE"
        ).fetchone()
        if (
            row is None
            or row[0]
            != db.execute("SELECT count(*) FROM policylens.usage").fetchone()[0]
        ):
            raise LedgerUnavailable()
        return row[0]

    def verify_read_only(self):
        """Check identity, ledger consistency and session access in one snapshot."""
        with self.connect() as db:
            db.execute("SET TRANSACTION READ ONLY")
            db.execute("SET LOCAL statement_timeout = '5s'")
            row = db.execute(
                "SELECT current_database(), current_user, "
                "current_setting('transaction_read_only'), "
                "last_id = (SELECT count(*) FROM policylens.usage) "
                "FROM policylens.guard WHERE singleton"
            ).fetchone()
            if row != ("policylens", "policylens_runtime", "on", True):
                raise LedgerUnavailable()
            db.execute("SELECT 1 FROM policylens.pending, policylens.turns LIMIT 0")

    def ready(self):
        with self.connect() as db:
            self.state(db)

    def reserve(self, bound, limit, session, authorized_day):
        # One short serialized transaction. Release the lock before the network call.
        with self.connect() as db:
            slot = self.state(db) + 1
            # The first protected demonstration spans restarts and UTC rollovers.
            # Count reservations and settled usage under the existing guard lock.
            if self.preview_demo:
                if slot > 5:
                    raise Limited(code="quota_demo")
                used = db.execute(
                    "SELECT COALESCE(sum(tokens), 0) FROM policylens.usage"
                ).fetchone()[0]
                if used + bound > 10_000:
                    raise Limited(code="quota_tokens")
            now = (
                db.execute("SELECT clock_timestamp()")
                .fetchone()[0]
                .astimezone(timezone.utc)
            )
            if now.date().isoformat() != authorized_day:
                raise LedgerUnavailable()
            rows = db.execute(
                "SELECT stamp,tokens,retry_until,session_id FROM policylens.usage "
                "WHERE stamp > %s ORDER BY stamp",
                (now - timedelta(days=1),),
            ).fetchall()
            if sum(
                r[0].astimezone(timezone.utc).date() == now.date() for r in rows
            ) >= min(limit, 30):
                raise Limited(code="quota_daily")
            turns = [
                stamp
                for stamp, _, _, sid in rows
                if sid == session and now - stamp < timedelta(minutes=1)
            ]
            if len(turns) >= 5:
                raise Limited(60 - (now - turns[-5]).total_seconds())
            check_window([row[:3] for row in rows], now, bound)
            db.execute(
                "INSERT INTO policylens.usage(id,stamp,tokens,session_id) VALUES (%s,%s,%s,%s)",
                (slot, now, bound, session),
            )
            db.execute(
                "UPDATE policylens.guard SET last_id=%s WHERE singleton", (slot,)
            )
            return slot

    def settle(self, slot, tokens=None, wait=None):
        with self.connect() as db:
            self.state(db)
            result = db.execute(
                "UPDATE policylens.usage SET tokens=COALESCE(%s,tokens), "
                "retry_until=clock_timestamp()+%s::interval, settled=true "
                "WHERE id=%s AND NOT settled",
                (tokens, timedelta(seconds=wait) if wait is not None else None, slot),
            )
            if result.rowcount != 1:
                raise LedgerUnavailable()
