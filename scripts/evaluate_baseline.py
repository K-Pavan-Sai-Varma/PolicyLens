"""Development set only. Rank raw chunk slots with first-hit page credit."""
import argparse
import json
import math
import platform
import statistics
import subprocess
import time

from app.baseline.dense import CONFIG, ROOT, STORE, Dense
from app.baseline.generation import Generator
from scripts.prepare_encoder import digest
from scripts.verify_evaluation import DATA

RESULTS = ROOT / "experiments/results"
DEV_HASH = "7669e42bdd877f43d0618ed3177ad5c55a3a107c98d33aabc86b60436547a7ce"


def metrics(gold, ranking, k=5):
    if not gold:
        return None
    seen = set()
    gains = []
    for page in ranking[:k]:
        gains.append(int(page in gold and page not in seen))
        seen.add(page)
    count = sum(gains)
    dcg = sum(g/math.log2(i+2) for i, g in enumerate(gains))
    ideal = sum(1/math.log2(i+2) for i in range(min(len(gold), k)))
    return {"hit": int(count > 0), "recall": count/len(gold), "precision": count/k,
            "rr": 1/(gains.index(1)+1) if count else 0, "ndcg": dcg/ideal}


def development():
    path = DATA / "development.json"
    if digest(path) != DEV_HASH:
        raise ValueError("Frozen development set changed")
    return json.loads(path.read_bytes())["records"]


def run(live=None):
    rows = development()
    start = time.perf_counter()
    index = Dense()
    load_ms = (time.perf_counter()-start)*1000
    if live:
        generate(index, rows, live)
        return
    results = []
    for row in rows:
        start = time.perf_counter()
        hits = index.search(row["question"])
        ms = (time.perf_counter()-start)*1000
        ranking = [(h["metadata"]["document_id"], h["metadata"]["page"]) for h in hits]
        gold = {(e["document_id"], e["page"]) for e in row["evidence"]}
        results.append(dict(id=row["id"], gold=sorted(gold), ranking=ranking,
                            chunks=[h["id"] for h in hits], scores=[h["similarity"] for h in hits],
                            latency_ms=ms, metrics=metrics(gold, ranking, CONFIG["top_k"])))
    times = sorted(r["latency_ms"] for r in results)
    judged = [r["metrics"] for r in results if r["metrics"]]
    summary = {k: statistics.mean(x[k] for x in judged) for k in judged[0]}
    report = dict(config=CONFIG, development_sha256=DEV_HASH, index=index.key,
                  python=platform.python_version(), os=platform.platform(),
                  dependencies_sha256=digest(ROOT / "requirements-baseline.lock"),
                  commit=subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip(),
                  chunks=len(index.items), max_tokens=max(x["metadata"]["tokens"] for x in index.items.values()),
                  new_vectors=index.new_vectors, index_dir_bytes=sum(p.stat().st_size for p in STORE.rglob("*") if p.is_file()),
                  embedding_ms=index.embedding_ms, startup_ms=load_ms,
                  median_ms=statistics.median(times), p95_ms=times[math.ceil(.95*len(times))-1],
                  judged=len(judged), hits=sum(x["hit"] for x in judged), mean=summary)
    print(json.dumps(report))
    report["queries"] = results
    RESULTS.mkdir(exist_ok=True, parents=True)
    path = RESULTS / (CONFIG["id"] + ".json")
    if path.exists():
        path = ROOT / ".cache/phase4/repeat.json"
    path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8", newline="\n")


def generate(index, rows, provider):
    gen = Generator(index.key, provider)
    path = ROOT / ".cache/phase4" / (provider + "-" + index.key + ".json")
    done = json.loads(path.read_bytes()) if path.exists() else {}
    for row in rows:
        if row["id"] in done:
            continue
        query = row["question"]
        answer = gen.answer(query, index.search(query))
        if answer["status"] == "unavailable":
            print("Stopped:", answer["error"])
            return
        expected = {"answerable": "answer", "ambiguous": "clarify", "unanswerable": "insufficient"}
        answer["behavior_match"] = answer["status"] == expected[row["answerability"]]
        answer["review"] = {"correctness": None, "faithfulness": None, "citation_accuracy": None}
        done[row["id"]] = answer
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(done, indent=2), encoding="utf-8")
        tmp.replace(path)
        print(row["id"], answer["status"], flush=True)
        if len(done) < len(rows):
            time.sleep(62)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", choices=["groq", "gemini"])
    run(parser.parse_args().live)
