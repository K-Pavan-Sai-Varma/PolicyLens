"""Resume only EX-004-01 development generation. Preserve the recorded retrieval run."""
import json
import time
from datetime import datetime, timezone

from app.baseline.dense import Dense, ROOT, CONFIG, fingerprint
from app.baseline.generation import Generator, PROMPT
from scripts.evaluate_baseline import development, RESULTS

BASE = json.loads((RESULTS / "EX-004-01.json").read_bytes())
CACHE = ROOT / ".cache/phase4" / ("groq-" + BASE["index"] + ".json")


def save(done):
    temp = CACHE.with_suffix(".tmp")
    temp.write_text(json.dumps(done, indent=2), encoding="utf-8")
    temp.replace(CACHE)


def run():
    index = Dense()
    if index.key != BASE["index"] or CONFIG != BASE["config"]:
        raise ValueError("Baseline drift")
    gen = Generator(index.key)
    done = json.loads(CACHE.read_bytes()) if CACHE.exists() else {}
    for row, recorded in zip(development(), BASE["queries"], strict=True):
        ident = row["id"]
        if ident != recorded["id"]:
            raise ValueError("Query order changed")
        if ident in done:
            continue
        start = time.perf_counter()
        hits = index.search(row["question"])
        retrieval_ms = (time.perf_counter()-start)*1000
        if [h["id"] for h in hits] != recorded["chunks"]:
            raise ValueError("Ranked context changed")
        gen.quota = {}
        result = gen.answer(row["question"], hits)
        if not result["request_attempted"]:
            print("Local quota or credential check stopped run", flush=True)
            break
        result.update(utc=datetime.now(timezone.utc).isoformat(), retrieval_ms=retrieval_ms,
                      total_ms=(time.perf_counter()-start)*1000, quota=gen.quota,
                      prompt_sha256=fingerprint(PROMPT))
        result["behavior_match"] = result["status"] == {
            "answerable":"answer", "ambiguous":"clarify", "unanswerable":"insufficient"
        }[row["answerability"]]
        done[ident] = result
        save(done)
        print(ident, result["status"], result.get("error"), result.get("input_tokens"),
              result.get("output_tokens"), gen.quota, flush=True)
        if result.get("error") not in (None, "invalid_response"):
            break
        if not gen.quota or int(gen.quota.get("x-ratelimit-remaining-requests", "0")) <= 0:
            break
        if len(done) < 30:
            time.sleep(62)


if __name__ == "__main__":
    run()
