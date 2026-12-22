"""Run against a new loopback-only PostgreSQL cluster, never a configured database."""

import os
import secrets
import socket
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from unittest.mock import patch

import psycopg

from app.api.postgres import Ledger, LedgerUnavailable, neon_connection
from app.api.quota import Limited

BIN = Path(os.environ.get("PG_BIN", "C:/Program Files/PostgreSQL/16/bin"))


class Database(unittest.TestCase):
    def test_refuse_unrelated_database(self):
        with (
            patch.dict(os.environ, POLICYLENS_DATABASE_URL="dbname=unrelated"),
            patch("psycopg.connect") as dial,
        ):
            self.assertRaises(LedgerUnavailable, neon_connection)
            dial.assert_not_called()

    def test_postgres(self):
        if not (BIN / ("initdb.exe" if os.name == "nt" else "initdb")).is_file():
            self.fail("Set PG_BIN to a local PostgreSQL bin directory")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / "cluster"
            pw = folder / "password"
            password = secrets.token_hex(24)
            pw.write_text(password + "\n")
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]

            def run(tool, *args):
                subprocess.run(
                    [str(BIN / tool), "-D", str(data), *args],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    timeout=60,
                )

            run(
                "initdb",
                "-U",
                "owner",
                "-A",
                "scram-sha-256",
                "--pwfile",
                str(pw),
                "--locale=C",
                "-E",
                "UTF8",
            )

            def start():
                run(
                    "pg_ctl",
                    "-l",
                    str(folder / "server.log"),
                    "-o",
                    f"-h 127.0.0.1 -p {port}" + (" -k ''" if os.name != "nt" else ""),
                    "-w",
                    "start",
                )

            def stop():
                run("pg_ctl", "-m", "fast", "-w", "stop")

            def connect(user="policylens_app", dbname="policylens"):
                return psycopg.connect(
                    host="127.0.0.1",
                    port=port,
                    user=user,
                    password=password,
                    dbname=dbname,
                )

            try:
                start()
            except subprocess.CalledProcessError:
                print((folder / "server.log").read_text(errors="replace")[-700:])
                raise
            try:
                with connect("owner", "postgres") as db:
                    db.autocommit = True
                    db.execute("CREATE DATABASE policylens")
                    db.execute(
                        psycopg.sql.SQL(
                            "CREATE ROLE policylens_app LOGIN PASSWORD {}"
                        ).format(psycopg.sql.Literal(password))
                    )
                ledger = Ledger(connect)
                self.assertRaises(psycopg.errors.UndefinedTable, ledger.ready)
                with connect("owner") as db:
                    db.execute(Path("deploy/schema.sql").read_text())
                session = uuid4()
                day = datetime.now(timezone.utc).date().isoformat()

                def attempt(_):
                    try:
                        return ledger.reserve(3000, 30, session, day)
                    except Limited:
                        return None

                with ThreadPoolExecutor(max_workers=5) as workers:
                    results = list(workers.map(attempt, range(5)))
                self.assertEqual(sorted(x for x in results if x), [1, 2])
                ledger.settle(1, 100)
                # Leave slot 2 unsettled, as after a process failure.
                stop()
                start()
                ledger = Ledger(connect)
                self.assertRaises(Limited, ledger.reserve, 5000, 30, uuid4(), day)
                self.assertRaises(Limited, ledger.reserve, 100, 2, uuid4(), day)
                for i in range(3):
                    ledger.reserve(100, 30, session, day)
                self.assertRaises(Limited, ledger.reserve, 100, 30, session, day)
                slot = ledger.reserve(100, 30, uuid4(), day)
                ledger.settle(slot, wait=90)
                self.assertRaises(Limited, ledger.reserve, 100, 30, uuid4(), day)
                # Simulate UTC rollover only in this disposable fixture.
                with connect("owner") as db:
                    db.execute(
                        "UPDATE policylens.usage SET stamp=clock_timestamp()-interval '1 day',retry_until=NULL"
                    )
                self.assertEqual(ledger.reserve(100, 1, uuid4(), day), 7)
                with connect("owner") as db:
                    db.execute("DELETE FROM policylens.usage WHERE id=1")
                self.assertRaises(LedgerUnavailable, ledger.ready)
            finally:
                stop()
