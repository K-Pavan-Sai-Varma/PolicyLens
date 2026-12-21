"""Fresh index, paired warm timings and independent CPU reranking by depth."""
import json
import platform
import time
import uuid
from scripts.run_phase6 import (ROOT, DEST, DEV_HASH, CONFIG, Cpu, build, pages, development,
                                peak_bytes, revision, digest, MODELS, dense, require)
from scripts.prepare_phase7 import MODEL, REV, SHA
from app.phase7.rerank import Pairs, rerank

OUT = ROOT/"experiments/results/phase7"
PLAN = json.loads((ROOT/"experiments/configs/phase7.json").read_bytes())


def measure(fn):
    wall = time.perf_counter()
    cpu = time.process_time()
    value = fn()
    return value, dict(ms=(time.perf_counter()-wall)*1000,cpu_ms=(time.process_time()-cpu)*1000)


def run():
    begin = time.perf_counter()
    import chromadb
    from chromadb.config import Settings
    history = json.loads((DEST/"search.json").read_bytes())
    rows = development()
    source = pages()
    enc, load = measure(lambda: Cpu("L6"))
    items, split = measure(lambda: build(source,enc,"fixed",256,0))
    keys = sorted(items)
    require(keys == history["keys"] and enc.limit == 256 and len(keys)==44,"Corpus drift")
    texts = [items[k]["text"] for k in keys]
    vectors, embedding = measure(lambda: enc.encode(texts))
    path = ROOT/".cache/phase7"/uuid.uuid4().hex

    def index():
        client = chromadb.PersistentClient(path=str(path),settings=Settings(anonymized_telemetry=False))
        db = client.create_collection("phase7",embedding_function=None,
                                      configuration={"hnsw":{"space":"cosine","num_threads":1}})
        db.add(ids=keys,documents=texts,metadatas=[items[k]["metadata"] for k in keys],
               embeddings=vectors)
        return db

    db, indexing = measure(index)
    require(db.count()==44,"Index incomplete")

    def five(question):
        vector = enc.encode([question])
        ids = db.query(query_embeddings=vector,n_results=5,include=["distances"])["ids"][0]
        return [items[k]["text"] for k in ids], [items[k]["metadata"] for k in ids]

    def full(question):
        return dense(question,enc,db)

    def sample(row, mode):
        question = row["question"]
        expected = [keys[i] for i,_ in history["searches"][row["id"]]["dense"][0]]
        if mode=="five":
            (_,metas), elapsed = measure(lambda: five(question))
            require(metas==[items[k]["metadata"] for k in expected[:5]],"Top five drift")
        else:
            hits, elapsed = measure(lambda: full(question))
            require([k for k,_ in hits][:20]==expected[:20],"Dense drift")
        return elapsed

    ready = (time.perf_counter()-begin)*1000
    first = sample(rows[0],"full")
    warmup = sample(rows[0],"five")
    repeats = []
    for i in range(PLAN["paired_rounds"]):
        order = ["five","full"][::1 if i%2==0 else -1]
        repeats.append({r["id"]:{mode:sample(r,mode) for mode in order} for r in rows})
        print("timing round",i+1,flush=True)
    dense_peak = peak_bytes()
    scorer, ce_load = measure(Pairs)
    def packed(ranking):
        return [(keys.index(key),score) for key,score in ranking]
    def second(question,candidates):
        return rerank(question,candidates,items,scorer)
    candidates = full(rows[0]["question"])
    _, first_pair = measure(lambda: second(rows[0]["question"],candidates[:5]))
    results = {}
    for i,row in enumerate(rows):
        question = row["question"]
        ranking, elapsed = measure(lambda: full(question))
        entry = dict(retrieval=elapsed,dense=packed(ranking[:20]),depths={})
        require([j for j,_ in entry["dense"]] ==
                [j for j,_ in history["searches"][row["id"]]["dense"][0][:20]],"Prefix changed")
        depths = PLAN["depths"]
        offset = i%len(depths)
        for depth in depths[offset:]+depths[:offset]:
            pool = ranking[:depth]
            (control,_), bypass = measure(lambda: rerank(question,pool,items))
            require(control==pool,"Bypass changed ranks")
            (ordered,lengths), timing = measure(lambda: second(question,pool))
            entry["depths"][depth] = dict(order=packed(ordered),lengths=lengths,
                                          rerank=timing,bypass=bypass,peak=peak_bytes())
        results[row["id"]] = entry
        if (i+1)%5==0:
            print("queries",i+1,flush=True)
    data = dict(commit=revision(),plan=PLAN,python=platform.python_version(),os=platform.platform(),
                cpu=platform.processor(),lock=digest(ROOT/"requirements-baseline.lock"),
                encoder=MODELS["L6"],model=MODEL,revision=REV,hashes=SHA,limit=scorer.limit,
                development=DEV_HASH,corpus=CONFIG["snapshot_sha256"],keys=keys,
                phase6=digest(DEST/"search.json"),load=load,split=split,embedding=embedding,
                indexing=indexing,ready_ms=ready,first_full=first,first_five=warmup,
                paired=repeats,dense_peak=dense_peak,ce_load=ce_load,first_rerank5=first_pair,
                peak=peak_bytes(),queries=results)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"run.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__ == "__main__":
    run()
