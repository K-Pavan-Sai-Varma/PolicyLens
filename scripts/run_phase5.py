"""One controlled development run per fresh interpreter. No provider calls."""
import argparse
import json
import math
import platform
import statistics
import subprocess
import time
import uuid
from pathlib import Path

from app.baseline.encoder import Encoder
from app.baseline.dense import CONFIG, ROOT, fingerprint
from app.phase5.scoring import pages, page_text, OUT, evidence_flags, require
from app.phase5.splitting import build
from scripts.evaluate_baseline import development, metrics, DEV_HASH
from scripts.benchmark_extraction import peak_bytes
from scripts.prepare_phase5 import directory, MODELS, digest

PLAN = json.loads((ROOT/"experiments/configs/phase5.json").read_bytes())
CLOCK = time.perf_counter


class Cpu(Encoder):
    def __init__(self, alias):
        import torch
        from sentence_transformers import SentenceTransformer

        folder = directory(alias)
        _, _, sha, self.prefix = MODELS[alias]
        require(digest(folder/"model.safetensors") == sha, "Invalid model digest")
        torch.set_num_threads(2)
        self.model = SentenceTransformer(str(folder), device="cpu", local_files_only=True,
                                         trust_remote_code=False)
        self.tokenizer = self.model.tokenizer
        self.limit = min(self.model.max_seq_length, self.tokenizer.model_max_length)
        require(self.model.get_sentence_embedding_dimension()==384, "Wrong vector size")

    def count(self, text):
        return len(self.tokenizer.encode(text, add_special_tokens=True, truncation=False, verbose=False))


def distribution(values):
    order = sorted(values)
    return dict(min=order[0], mean=statistics.mean(order), median=statistics.median(order),
                p95=order[math.ceil(.95*len(order))-1], max=order[-1])


def evaluate(case, location=OUT):
    import chromadb
    from chromadb.config import Settings
    settings = PLAN[case]
    method, cap, overlap, alias, parent = settings
    k = CONFIG["top_k"]
    require(k == 5 and CONFIG["metric"]=="cosine", "Baseline drift")
    source = pages()
    start = CLOCK()
    enc = Cpu(alias)
    load = CLOCK()-start
    start = CLOCK()
    items = build(source, enc, method, cap, overlap)
    split = CLOCK()-start
    keys = sorted(items)
    corpus = [items[key]["text"] for key in keys]
    metas = [items[key]["metadata"] for key in keys]
    start = CLOCK()
    vectors = enc.encode(corpus)
    embed = CLOCK()-start
    start = CLOCK()
    path = ROOT/".cache/phase5"/(case+"-"+uuid.uuid4().hex)
    client = chromadb.PersistentClient(path=str(path),settings=Settings(anonymized_telemetry=False))
    db = client.create_collection("agt_"+case,embedding_function=None,
                                  configuration={"hnsw":{"space":"cosine","num_threads":1}})
    db.add(ids=keys,documents=corpus,metadatas=metas,embeddings=vectors)
    index = CLOCK()-start
    stored = db.get(include=["documents","metadatas"])
    require(set(stored["ids"]) == set(keys), "Incomplete collection")
    for key, doc, meta in zip(stored["ids"],stored["documents"],stored["metadatas"],strict=True):
        require(fingerprint([meta,doc])==key, "Metadata or text changed")
    observations = []
    for row in development():
        start = CLOCK()
        vector = enc.encode([enc.prefix+row["question"]])
        ranked = db.query(query_embeddings=vector,n_results=k,include=["distances"])
        ids = ranked["ids"][0]
        require(len(set(ids)) == k, "Ranking depth")
        hits = [items[i]["metadata"] for i in ids]
        ranking = [(m["document_id"],m["page"]) for m in hits]
        unique = list(dict.fromkeys(ranking))
        context = [items[i]["text"] for i in ids]
        if parent:
            # Only expand returned children. Never embed, rerank or backfill a parent.
            context = [source[p]["section_heading"]+"\n"+page_text(source[p]) for p in unique]
        elapsed = (CLOCK()-start)*1000
        gold = {(e["document_id"],e["page"]) for e in row["evidence"]}
        raw = evidence_flags(row, hits, source)
        selected = [dict(document_id=p[0],page=p[1],start=0,end=len(page_text(source[p])))
                    for p in unique] if parent else hits
        flags = evidence_flags(row, selected, source)
        observations.append(dict(id=row["id"],ranked=ids,ranking=ranking,
                                 scores=[1-d for d in ranked["distances"][0]],
                                 metrics=metrics(gold,ranking,k), raw_support=raw, support=flags,
                                 latency_ms=elapsed, context_tokens=sum(enc.count(t) for t in context)))
    judged = [q for q in observations if q["metrics"]]
    require(len(observations)==30 and len(judged)==27 and sum(len(q["support"]) for q in judged)==45,
            "Evaluation denominator drift")
    summary = {key:statistics.mean(q["metrics"][key] for q in judged) for key in judged[0]["metrics"]}
    summary.update(complete=sum(all(q["support"]) for q in judged),
                   raw_complete=sum(all(q["raw_support"]) for q in judged),
                   excerpts=sum(sum(q["support"]) for q in judged),
                   chunks=len(keys), tokens=distribution([m["tokens"] for m in metas]),
                   repeated_chars=sum(m["overlap_chars"] for m in metas),
                   context=distribution([q["context_tokens"] for q in observations]),
                   latency_ms=distribution([q["latency_ms"] for q in observations]),
                   peak_mib=peak_bytes()/2**20, load_s=load, split_s=split,
                   embed_s=embed, index_s=index, build_s=split+embed+index,
                   index_bytes=sum(p.stat().st_size for p in path.rglob("*") if p.is_file()))
    result = dict(case=case, parameters=settings, encoder=MODELS[alias], limit=enc.limit,
                  corpus=CONFIG["snapshot_sha256"], development=DEV_HASH, k=k, metric="cosine",
                  python=platform.python_version(), versions=digest(ROOT/"requirements-baseline.lock"),
                  engine=chromadb.__version__, commit=subprocess.check_output(
                      ["git","rev-parse","HEAD"],text=True).strip(), summary=summary,
                  chunks={k:[m["section_id"],m["start"],m["end"],m["tokens"]]
                          for k,m in zip(keys,metas,strict=True)}, queries=observations)
    location.mkdir(parents=True, exist_ok=True)
    (location/(case+".json")).write_text(json.dumps(result,indent=2)+"\n", encoding="utf8")
    print(case, enc.limit, summary, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case",choices=list(PLAN))
    parser.add_argument("--repeat",action="store_true")
    args = parser.parse_args()
    evaluate(args.case,ROOT/".cache/phase5/repeat" if args.repeat else OUT)
