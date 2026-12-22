"""Run as a separate process against only the staged Vercel source tree."""

import os
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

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
    from index import app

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
        print(
            f"Cold load + retrieval {elapsed:.2f}s, warm search {perf_counter() - then:.3f}s, 44 vectors, 10 PDFs, no generation"
        )


if __name__ == "__main__":
    main()
