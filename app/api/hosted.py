"""Single-origin container entrypoint. Never fall back to a local budget."""

import psycopg
from fastapi.staticfiles import StaticFiles

from .main import Settings, create_app, error
from .postgres import Ledger, LedgerUnavailable


def build():
    settings = Settings(_env_file=None)
    ledger = Ledger()
    if settings.policylens_live:
        if not settings.enabled():
            raise RuntimeError(
                "Fresh free authorization and a bounded request budget required"
            )
        try:
            ledger.ready()
        except (LedgerUnavailable, psycopg.Error):
            raise RuntimeError("Persistent accounting unavailable") from None
    api = create_app(settings, ledger=ledger)

    @api.exception_handler(psycopg.Error)
    @api.exception_handler(LedgerUnavailable)
    async def unavailable(request, exc):
        return error(
            request, 503, "accounting_unavailable", "Service temporarily unavailable."
        )

    api.mount("/", StaticFiles(directory="web", html=True), name="web")
    return api
