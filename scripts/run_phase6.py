"""Offline development experiment. Build once and pair the same measured searches across K."""
import json
import statistics as st
import time
import uuid
import subprocess
import tracemalloc
from collections import defaultdict

from app.phase6.rank import BM25, dense, scope, select
from app.phase5.scoring import locate, page_text, evidence_flags, require
from scripts.run_phase5 import (Cpu, ROOT, OUT, build, pages, development, metrics,
                                DEV_HASH, CONFIG, distribution, peak_bytes, digest, MODELS)

DEST = ROOT/"experiments/results/phase6"
PLAN = json.loads((ROOT/"experiments/configs/phase6.json").read_bytes())
CLOCK = time.perf_counter
BASE = json.loads((OUT/"larger.json").read_bytes())


def write(name, data):
    (DEST/name).write_text(json.dumps(data, separators=(",",":"), allow_nan=False)+"\n",encoding="utf8")


def cases():
    depth = PLAN["depth"]
    for k in PLAN["final"]:
        for method in ("dense","bm25","hybrid"):
            yield f"{method}-{k}", (method, depth, k, 60, False, 0)
    for i in range(1,len(PLAN["bm25"])):
        yield f"sparse{i}", ("bm25",depth,5,60,False,i)
    for d,c in PLAN["rrf"][1:]:
        yield f"fusion{d}-{c}", ("hybrid",d,5,c,False,0)
    if PLAN["metadata"]:
        yield "scope", ("dense",depth,5,60,True,0)
    yield from PLAN.get("followups",{}).items()


def timed(fn):
    start = CLOCK()
    value = fn()
    return value, (CLOCK()-start)*1000


def gather():
    import chromadb
    from chromadb.config import Settings
    source = pages()
    enc, load = timed(lambda: Cpu("L6"))
    items, split = timed(lambda: build(source,enc,"fixed",256,0))
    keys = sorted(items)
    require(keys==sorted(BASE["chunks"]) and enc.limit==256, "Chunk drift")
    texts = [items[k]["text"] for k in keys]
    metas = [items[k]["metadata"] for k in keys]
    vectors, embed = timed(lambda: enc.encode(texts))
    path = ROOT/".cache/phase6"/uuid.uuid4().hex
    def create():
        client = chromadb.PersistentClient(path=str(path),settings=Settings(anonymized_telemetry=False))
        db = client.create_collection("phase6",embedding_function=None,
                                      configuration={"hnsw":{"space":"cosine","num_threads":1}})
        db.add(ids=keys,documents=texts,metadatas=metas,embeddings=vectors)
        return db
    db, index = timed(create)
    require(db.count()==len(keys), "Incomplete collection")
    dense_peak = peak_bytes()
    tracemalloc.start()
    sparse, sparse_time = timed(lambda: BM25(items))
    allocation = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    def pack(result):
        ranking, elapsed = result
        return [[(keys.index(key),score) for key,score in ranking],elapsed]
    searches = {}
    for row,prior in zip(development(),BASE["queries"],strict=True):
        question = row["question"]
        d = timed(lambda: dense(question,enc,db))
        require([key for key,_ in d[0][:5]]==prior["ranked"],"Phase 5 ranking drift")
        searches[row["id"]] = dict(dense=pack(d), bm25=[
            pack(timed(lambda: sparse.search(question,k1,b))) for k1,b in PLAN["bm25"]])
    data = dict(commit=revision(), development=DEV_HASH, snapshot=CONFIG["snapshot_sha256"],
                lock=digest(ROOT/"requirements-baseline.lock"), encoder=MODELS["L6"],
                bm25=PLAN["bm25"], keys=keys, searches=searches, metadata=metas,
                load_ms=load, split_ms=split, embed_ms=embed, chroma_ms=index,
                dense_peak_bytes=dense_peak, sparse_alloc_bytes=allocation, sparse_ms=sparse_time,
                index_bytes=sum(p.stat().st_size for p in path.rglob("*") if p.is_file()),
                peak_bytes=peak_bytes())
    write("search.json",data)


def revision():
    return subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()


def score(row, hits, source):
    gold = {(e["document_id"],e["page"]) for e in row["evidence"]}
    ranking = [(h["document_id"],h["page"]) for h in hits]
    flags = evidence_flags(row,hits,source)
    touched = []
    for pair,hit in zip(ranking,hits):
        for e in row["evidence"]:
            if pair != (e["document_id"],e["page"]):
                continue
            left,right = locate(source[pair],e)
            a,b = max(left,hit["start"]),min(right,hit["end"])
            if a < b and page_text(source[pair])[a:b].strip():
                touched.append(True)
                break
        else:
            touched.append(False)
    return gold,ranking,flags,touched


def summarize(records,k):
    judged = [q for q in records if q["metrics"]]
    s = dict(n=len(records), judged=len(judged),
             context=distribution([q["tokens"] for q in records]),
             latency=distribution([q["ms"] for q in records]))
    if judged:
        s.update({key:st.mean(q["metrics"][key] for q in judged) for key in judged[0]["metrics"]})
        s.update(excerpts=sum(sum(q["flags"]) for q in judged),
                 total=sum(len(q["flags"]) for q in judged),
                 complete=sum(all(q["flags"]) for q in judged),
                 supporting_chunks=sum(sum(q["touched"]) for q in judged),
                 slots=len(judged)*k)
    return s


def replay():
    data = json.loads((DEST/"search.json").read_bytes())
    keys = data["keys"]
    require(keys==sorted(BASE["chunks"]) and data["development"]==DEV_HASH
            and data["bm25"]==PLAN["bm25"] and data["snapshot"]==CONFIG["snapshot_sha256"],
            "Incompatible cached rankings")
    items = {key:dict(metadata=m) for key,m in zip(keys,data["metadata"],strict=True)}
    source = pages()
    rows = development()
    results = {}
    for name,params in cases():
        method, depth, k, constant, metadata, sparse_id = params[:6]
        weight = params[6] if len(params) == 7 else 1
        records = []
        groups = defaultdict(list)
        for row in rows:
            raw = data["searches"][row["id"]]
            rankings = {}
            elapsed = 0
            for label, (pairs,ms) in (("dense",raw["dense"]),("bm25",raw["bm25"][sparse_id])):
                if method in (label,"hybrid"):
                    rankings[label] = [(keys[i],s) for i,s in pairs]
                    elapsed += ms
            ranked, overhead = timed(lambda: select(row["question"],items,rankings,method,
                                                    depth,k,constant,metadata,weight))
            hits = [items[key]["metadata"] for key,_ in ranked]
            gold,ranking,flags,touched = score(row,hits,source)
            q = dict(id=row["id"],category=row["category"],ranked=[keys.index(x) for x,_ in ranked],
                     scores=[s for _,s in ranked],metrics=metrics(gold,ranking,k),flags=flags,
                     touched=touched,tokens=sum(m["tokens"] for m in hits),
                     ms=elapsed+overhead,selection_ms=overhead)
            records.append(q)
            groups[row["category"]].append(q)
        results[name] = dict(params=params,summary=summarize(records,k),queries=records,
                             categories={g:summarize(q,k) for g,q in groups.items()})
    write("comparison.json",dict(commit=revision(),scoped=sum(bool(scope(r["question"])) for r in rows),
                                 cases=results))


if __name__ == "__main__":
    import sys
    if "--replay" not in sys.argv:
        gather()
    replay()
