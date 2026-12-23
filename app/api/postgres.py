"""Persistent quota for the hosted entrypoint. No credentials or prompts in the ledger."""

import os
import re
from datetime import timedelta, timezone

import certifi
import psycopg
from psycopg.conninfo import conninfo_to_dict

from .quota import Limited, check_window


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


class Ledger:
    def __init__(self, connect=neon_connection):
        self.connect = connect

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
            db.execute("SELECT provider FROM policylens.usage LIMIT 0")

    def reserve(self, bound, session, provider):
        with self.connect() as db:
            slot = self.state(db) + 1
            now = (
                db.execute("SELECT clock_timestamp()")
                .fetchone()[0]
                .astimezone(timezone.utc)
            )
            rows = db.execute(
                "SELECT stamp,tokens,retry_until,session_id,provider FROM policylens.usage "
                "WHERE stamp > %s ORDER BY stamp",
                (now - timedelta(days=1),),
            ).fetchall()
            turns = [
                stamp
                for stamp, _, _, sid, name in rows
                if sid == session and (now - stamp).total_seconds() < 60
            ]
            if len(turns) >= 5:
                raise Limited(60 - (now - turns[-5]).total_seconds())
            check_window(
                [
                    (stamp.timestamp(), cost, until.timestamp() if until else None)
                    for stamp, cost, until, _, name in rows
                    if name == provider
                ],
                now.timestamp(),
                bound,
                provider,
            )
            db.execute(
                "INSERT INTO policylens.usage(id,stamp,tokens,session_id,provider) VALUES (%s,%s,%s,%s,%s)",
                (slot, now, bound, session, provider),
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
