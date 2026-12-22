"""Run from the standalone release root. No provider or database access."""

import os
import sys
import time
from pathlib import Path
import json

os.environ["POLICYLENS_LIVE"] = "false"
from fastapi.testclient import TestClient
from app.api.hosted import build


def measure():
    if sys.platform == "win32":
        import ctypes as c

        data = (c.c_size_t * 10)()
        if not c.windll.psapi.GetProcessMemoryInfo(
            c.c_void_p(-1), data, c.sizeof(data)
        ):
            raise OSError("Process memory unavailable")
        return data[1] / 2**20
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def main():
    t = time.perf_counter()
    with TestClient(build()) as client:
        r = client.app.state.runtime
        assert client.get("/health").status_code == 200
        assert client.get("/ready").json()["code"] == "generation_disabled"
        assert "PolicyLens" in client.get("/").text
        assert r.collection.count() == 44 and len(r.documents) == 10
        for code in r.documents:
            assert client.get("/api/policies/" + code).content.startswith(b"%PDF")
        question = "How do I report a lost laptop?"
        keys = [h["id"] for h in r.search(question)]
        assert len(keys) == 4
        check = Path(".cache/smoke.json")
        if check.exists():
            assert json.loads(check.read_text()) == keys
        else:
            check.write_text(json.dumps(keys))
        assert (
            client.post(
                "/api/chat", json={"question": "What is my hotel limit?"}
            ).json()["status"]
            == "clarify"
        )
        print(
            f"44 vectors, 10 PDFs, Top-4, clarification, peak {measure():.2f} MiB in {time.perf_counter() - t:.2f}s"
        )


if __name__ == "__main__":
    main()
