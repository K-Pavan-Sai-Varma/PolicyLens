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


def cross_instance(connect):
    from types import SimpleNamespace
    from fastapi.testclient import TestClient
    from app.api.main import Settings
    from app.api.serverless import build
    from app.api.conversation import Conversation
    from scripts.control_phase8 import contexts, catalog_from_snapshot
    from app.phase8.selected import selected_generator

    hits = next(
        h for _, h in contexts() if h[0]["metadata"]["section_id"] == "AGT-05.2"
    )
    engine = SimpleNamespace(catalog=catalog_from_snapshot(), search=lambda q: hits)
    sid, cid = uuid4(), uuid4()
    headers = {"X-PolicyLens-Session": str(sid), "X-PolicyLens-Conversation": str(cid)}

    def app():
        return build(Settings(_env_file=None), Ledger(connect), engine)

    gen = selected_generator()
    gen.authorize = lambda: "fixture"

    def blocked(*args):
        raise Limited(2)

    gen.request = blocked
    with (
        patch("app.api.main.api_generator", return_value=gen),
        patch.object(Settings, "enabled", return_value=True),
        TestClient(app()) as first,
        TestClient(app()) as second,
    ):

        def ask(client, body, h=headers):
            return client.post("/api/chat", json=body, headers=h)

        question = {"question": "What is my hotel limit?"}
        assert ask(first, question, {}).status_code == 422
        token = ask(first, question).json()["session_id"]
        follow = {"session_id": token, "reply": "domestic"}
        for name in headers:
            assert (
                ask(second, follow, {**headers, name: str(uuid4())}).status_code == 409
            )
        assert ask(second, follow).status_code == 429
        gen.request = lambda *args: (
            {"status": "answer", "answer": "Fixture", "citations": [1]},
            10,
            10,
        )
        assert ask(second, follow).json()["status"] == "answer"
        assert ask(second, follow).status_code == 409
        with connect() as db:
            assert db.execute("SELECT count(*) FROM policylens.turns").fetchone() == (
                2,
            )
        token = ask(first, question).json()["session_id"]
        with ThreadPoolExecutor(max_workers=2) as pool:
            turns = list(
                pool.map(
                    lambda _: Conversation(connect, sid, cid, 600).take(token), range(2)
                )
            )
        assert sum(x is not None for x in turns) == 1
        token = ask(first, question).json()["session_id"]
        with connect("owner") as db:
            db.execute(
                "UPDATE policylens.pending SET expires=clock_timestamp()-interval '1 second'"
            )
        assert (
            ask(second, {"session_id": token, "reply": "domestic"}).status_code == 409
        )


class Database(unittest.TestCase):
    def test_refuse_unrelated_database(self):
        with (
            patch.dict(os.environ, POLICYLENS_DATABASE_URL="dbname=unrelated"),
            patch("psycopg.connect") as dial,
        ):
            self.assertRaises(LedgerUnavailable, neon_connection)
            dial.assert_not_called()

    def test_runtime_identity_and_tls(self):
        config = (
            "dbname=policylens host=ep-fixture-pooler.test.neon.tech "
            "password=fixture sslmode=disable channel_binding=disable user="
        )
        with patch("psycopg.connect") as dial:
            for role in ("policylens_app", "neondb_owner", "policylens_runtime_extra"):
                with patch.dict(os.environ, POLICYLENS_DATABASE_URL=config + role):
                    self.assertRaises(LedgerUnavailable, neon_connection)
            dial.assert_not_called()
            with patch.dict(
                os.environ, POLICYLENS_DATABASE_URL=config + "policylens_runtime"
            ):
                self.assertIs(neon_connection(), dial.return_value)
            dial.assert_called_once()
            options = dial.call_args.kwargs
            self.assertEqual(options["user"], "policylens_runtime")
            self.assertEqual(options["sslmode"], "verify-full")
            self.assertTrue(options["sslrootcert"])
            self.assertEqual(options["channel_binding"], "require")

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

            def connect(user="policylens_runtime", dbname="policylens"):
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
                            "CREATE ROLE policylens_runtime LOGIN NOINHERIT PASSWORD {}"
                        ).format(psycopg.sql.Literal(password))
                    )
                ledger = Ledger(connect)
                self.assertRaises(psycopg.errors.UndefinedTable, ledger.ready)
                with connect("owner") as db:
                    db.execute(Path("deploy/schema.sql").read_text())
                with connect("owner") as db:
                    db.execute(Path("deploy/sessions.sql").read_text())
                ledger.verify_read_only()
                self.assertRaises(
                    LedgerUnavailable, Ledger(lambda: connect("owner")).verify_read_only
                )
                cross_instance(connect)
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
                demo = Ledger(connect, preview_demo=True)
                with self.assertRaises(Limited) as blocked:
                    demo.reserve(6901, 30, uuid4(), day)
                self.assertEqual(blocked.exception.code, "quota_tokens")
                for i in range(3):
                    ledger.reserve(100, 30, session, day)
                self.assertRaises(Limited, ledger.reserve, 100, 30, session, day)
                # Five existing calls exhaust the one-time Preview cap.
                demo = Ledger(connect, preview_demo=True)
                with self.assertRaises(Limited) as blocked:
                    demo.reserve(100, 30, uuid4(), day)
                self.assertEqual(blocked.exception.code, "quota_demo")
                slot = ledger.reserve(100, 30, uuid4(), day)
                ledger.settle(slot, wait=90)
                self.assertRaises(Limited, ledger.reserve, 100, 30, uuid4(), day)
                # Simulate UTC rollover only in this disposable fixture.
                with connect("owner") as db:
                    db.execute(
                        "UPDATE policylens.usage SET stamp=clock_timestamp()-interval '1 day',retry_until=NULL"
                    )
                with self.assertRaises(Limited) as blocked:
                    Ledger(connect, preview_demo=True).reserve(100, 30, uuid4(), day)
                self.assertEqual(blocked.exception.code, "quota_demo")
                self.assertEqual(ledger.reserve(100, 1, uuid4(), day), 7)
                with connect("owner") as db:
                    db.execute("DELETE FROM policylens.usage WHERE id=1")
                self.assertRaises(LedgerUnavailable, ledger.ready)
            finally:
                stop()
