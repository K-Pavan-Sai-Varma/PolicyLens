"""Vercel ASGI application. Cold functions share only the PostgreSQL state."""

import json
import os
import sys
from time import perf_counter
from pathlib import Path
from tempfile import mkdtemp
from threading import Lock

import psycopg
from fastapi.responses import RedirectResponse

from app.baseline.dense import CONFIG, OUTPUT
from app.phase8.selected import selected_generator
from scripts.prepare_encoder import digest
from .conversation import Conversation
from .main import Settings, create_app, error, Problem
from .postgres import Ledger, LedgerUnavailable
from .runtime import Runtime, documents


class Instance:
    """Serve PDFs immediately. Construct one CPU index on the first chat."""

    def __init__(self):
        selected_generator()
        if digest(OUTPUT) != CONFIG["snapshot_sha256"]:
            raise ValueError("Snapshot changed")
        self.documents = documents(json.loads(OUTPUT.read_bytes())["documents"])
        self.lock = Lock()
        self.engine = None
        self.failed = False

    def load(self):
        with self.lock:
            if not self.engine and not self.failed:
                try:
                    self.engine = Runtime(Path(mkdtemp(prefix="policylens-")))
                except Exception:
                    self.failed = True
            if self.failed:
                raise Problem(503, "runtime_failed", "Policy search is unavailable.")
            return self.engine

    def search(self, question):
        return self.load().search(question)

    @property
    def catalog(self):
        return self.load().catalog


def build(settings=None, ledger=None, instance=None):
    settings = settings or Settings(_env_file=None)
    ledger = ledger or Ledger(
        preview_demo=os.getenv("VERCEL_ENV") in {"preview", "production"}
    )
    instance = instance or Instance()
    if settings.policylens_live:
        if not settings.enabled():
            raise RuntimeError("Live mode requires current free authorization")
        try:
            ledger.ready()
        except (LedgerUnavailable, psycopg.Error):
            raise RuntimeError("Persistent accounting unavailable") from None

    api = create_app(
        settings,
        lambda: instance,
        ledger=ledger,
        conversation_factory=lambda session, chat: Conversation(
            ledger.connect, session, chat, settings.policylens_session_seconds
        ),
    )
    # Some adapters do not start a lifespan cycle before dispatch.
    api.state.runtime = instance

    @api.exception_handler(psycopg.Error)
    @api.exception_handler(LedgerUnavailable)
    async def unavailable(request, exc):
        return error(request, 503, "accounting_unavailable", "Please try again later.")

    @api.get("/", include_in_schema=False)
    def home():
        return RedirectResponse("/index.html")

    @api.get("/favicon.ico", include_in_schema=False)
    def favicon():
        return RedirectResponse("/mark.svg")

    # Standard Protection authenticates Preview requests before dispatch.
    if os.getenv("VERCEL_ENV") == "preview" and not settings.policylens_live:

        @api.get("/api/preview/check", include_in_schema=False)
        def preview_check():
            ledger.verify_read_only()
            cold = instance.engine is None
            start = perf_counter()
            engine = instance.load()
            hits = engine.search("How do I report a lost laptop?")
            elapsed = round((perf_counter() - start) * 1000)
            count = engine.collection.count()
            if count != 44 or len({hit["id"] for hit in hits}) != 4:
                raise Problem(503, "runtime_failed", "Policy search is unavailable.")
            peak = None
            if sys.platform == "linux":
                import resource

                peak = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
            return dict(
                database="read_only_ok",
                vectors=count,
                hits=len(hits),
                cold_index=cold,
                retrieval_ms=elapsed,
                process_peak_mib=peak,
            )

    return api
