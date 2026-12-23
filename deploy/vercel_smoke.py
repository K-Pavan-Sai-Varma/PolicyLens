"""Run as a separate process against only the staged Vercel source tree."""

import os
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from unittest.mock import Mock, patch

root = Path(sys.argv[1]).resolve()
os.chdir(root)
sys.path.insert(0, str(root))
os.environ["POLICYLENS_LIVE"] = "false"
for key in ("GROQ_API_KEY", "POLICYLENS_DATABASE_URL"):
    os.environ.pop(key, None)


def readonly(event, args):
    if (
        event == "open"
        and isinstance(args[0], (str, bytes))
        and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)
    ):
        path = args[0]
    elif event in ("os.mkdir", "os.remove", "os.rename", "os.rmdir"):
        path = args[0]
    else:
        return
    if Path(os.fsdecode(path)).absolute().is_relative_to(root):
        raise PermissionError("Deployment is read-only")


sys.addaudithook(readonly)


def main():
    from fastapi.testclient import TestClient

    os.environ.pop("VERCEL_ENV", None)
    from index import app
    from app.api.serverless import build
    from app.api.postgres import LedgerUnavailable

    assert (root / "public/index.html").is_file()
    assert not any(
        p.name in {".git", ".env", "evaluation", "results", "node_modules", ".cache"}
        for p in root.rglob("*")
    )
    with TestClient(app) as c:
        worker = app.state.runtime
        assert c.get("/health").json() == {"status": "ok"}
        assert c.get("/ready").json()["code"] == "generation_disabled"
        for code in worker.documents:
            pdf = c.get("/api/policies/" + code + "#page=2")
            attachment = c.get("/api/policies/" + code + "/download")
            assert pdf.content.startswith(b"%PDF") and attachment.content == pdf.content
            assert attachment.headers["Content-Disposition"].startswith("attachment")
        assert (
            c.get("/favicon.ico", follow_redirects=False).headers["location"]
            == "/mark.svg"
        )
        assert (root / "public/mark.svg").is_file()
        assert c.get("/api/preview/check").status_code == 404
        assert worker.engine is None
        start = perf_counter()
        with ThreadPoolExecutor(max_workers=3) as pool:
            instances = list(pool.map(lambda _: worker.load(), range(3)))
        assert all(r is worker.engine for r in instances)
        assert worker.engine.collection.count() == 44
        question = "How do I report a lost laptop?"
        first = worker.search(question)
        elapsed = perf_counter() - start
        then = perf_counter()
        assert first == worker.search(question) and len(first) == 4
        with patch.dict(os.environ, VERCEL_ENV="production"):
            with patch("app.api.serverless.Ledger") as factory:
                with TestClient(build(instance=worker)) as production:
                    factory.assert_called_once_with(preview_demo=True)
                    assert production.get("/api/preview/check").status_code == 404
        with patch.dict(os.environ, VERCEL_ENV="preview"):
            ledger = Mock()
            with TestClient(build(ledger=ledger, instance=worker)) as preview:
                path = "/api/preview/check"
                assert path not in preview.app.openapi()["paths"]
                response = preview.get(path)
                assert response.status_code == 200
                assert response.json()["hits"] == 4
                assert response.json()["vectors"] == 44
                assert response.json()["database"] == "read_only_ok"
                ledger.verify_read_only.assert_called_once()
                ledger.verify_read_only.side_effect = LedgerUnavailable()
                assert preview.get(path).status_code == 503
                ledger.reserve.assert_not_called()
        print(
            f"Cold load + retrieval {elapsed:.2f}s, warm search {perf_counter() - then:.3f}s, 44 vectors, 10 PDFs, no generation"
        )


if __name__ == "__main__":
    main()
