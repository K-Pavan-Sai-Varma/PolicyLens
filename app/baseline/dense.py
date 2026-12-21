"""Page-local fixed token budget, zero overlap, atomic header/value rows."""
import hashlib
import json
import time

from app.ingestion.pipeline import OUTPUT, POLICIES, APPROVED
from scripts.prepare_encoder import ROOT, MODEL, REVISION, digest
from .encoder import Encoder

CONFIG = json.loads((ROOT / "experiments/configs/baseline.json").read_text(encoding="utf-8-sig"))
STORE = ROOT / ".cache/phase4/chroma"


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def units(page):
    for i, b in enumerate(page["blocks"]):
        if b["type"] == "table":
            for j, row in enumerate(b["rows"]):
                text = " | ".join(f"{h}: {v}" for h, v in zip(b["headers"], row, strict=True))
                yield f"block{i}.row{j}", text, True
        else:
            prefix = str(b["number"]) + ". " if b["type"] == "step" else ""
            yield f"block{i}", prefix + b["text"], False


def split_page(page, encoder, budget):
    """Headers and special tokens count against the fixed cap. Never split table rows."""
    prefix = page["section_heading"] + "\n"
    parts, refs = [], []
    for ref, value, atomic in units(page):
        while value:
            start = prefix + ("\n".join(parts) + "\n" if parts else "")
            if encoder.count(start + value) <= budget:
                parts.append(value)
                refs.append(ref)
                break
            if not atomic:
                # Use actual character offsets, not a decode/re-encode round trip.
                offsets = encoder.tokenizer(value, add_special_tokens=False, truncation=False,
                                            return_offsets_mapping=True)["offset_mapping"]
                free = budget - encoder.count(start)
                if free > 0:
                    end = offsets[min(free, len(offsets))-1][1]
                    if end < len(value) and not value[end].isspace():
                        end = value.rfind(" ", 0, end+1)
                    if end > 0 and encoder.count(start + value[:end]) <= budget:
                        parts.append(value[:end].strip())
                        refs.append(ref)
                        value = value[end:].strip()
            if not parts:
                raise ValueError("Unsplittable row or token")
            yield prefix + "\n".join(parts), refs
            parts, refs = [], []
    if parts:
        yield prefix + "\n".join(parts), refs


def chunks(encoder):
    if digest(OUTPUT) != CONFIG["snapshot_sha256"]:
        raise ValueError("Revalidate the Phase 3 snapshot")
    if (CONFIG["encoder"], CONFIG["revision"], CONFIG["overlap"]) != (MODEL, REVISION, 0):
        raise ValueError("Unsupported baseline configuration")
    budget = CONFIG["max_tokens"]
    if not 0 < budget <= encoder.limit:
        raise ValueError("Invalid token cap")
    for doc in json.loads(OUTPUT.read_bytes())["documents"]:
        base = {k: v for k, v in doc.items() if k != "pages"}
        code = doc["document_id"]
        path = POLICIES / (code + ".pdf")
        if (code not in APPROVED or path.resolve() != path or path.name != doc["filename"]
                or digest(path) != doc["source_sha256"]):
            raise ValueError("Source integrity failure")
        for page in doc["pages"]:
            for ordinal, (text, refs) in enumerate(split_page(page, encoder, budget)):
                meta = dict(base, page=page["physical_page"], section_id=page["section_id"],
                            heading=page["section_heading"], ordinal=ordinal,
                            source_blocks=json.dumps(refs), tokens=encoder.count(text))
                yield {"id": fingerprint([meta, text]), "text": text, "metadata": meta}


class Dense:
    def __init__(self):
        import chromadb
        from chromadb.config import Settings

        self.encoder = Encoder()
        self.items = {c["id"]: c for c in chunks(self.encoder)}
        self.key = fingerprint([CONFIG, sorted(self.items)])
        self.client = chromadb.PersistentClient(path=str(STORE),
                                                settings=Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(
            name="agt_" + self.key[:24], embedding_function=None,
            configuration={"hnsw": {"space": "cosine", "num_threads": 1}})
        if self.collection.configuration["hnsw"]["space"] != CONFIG["metric"]:
            raise ValueError("Index metric mismatch")
        missing = sorted(set(self.items) - set(self.collection.get(include=[])["ids"]))
        self.new_vectors = len(missing)
        self.embedding_ms = 0
        if missing:
            docs = [self.items[k]["text"] for k in missing]
            start = time.perf_counter()
            embeddings = self.encoder.encode(docs)
            self.embedding_ms = (time.perf_counter()-start)*1000
            self.collection.add(ids=missing, documents=docs, embeddings=embeddings,
                                metadatas=[self.items[k]["metadata"] for k in missing])
        saved = self.collection.get(include=["documents", "metadatas", "embeddings"])
        if set(saved["ids"]) != self.items.keys():
            raise ValueError("Unexpected index inventory")
        for i, key in enumerate(saved["ids"]):
            if (fingerprint([saved["metadatas"][i], saved["documents"][i]]) != key
                    or len(saved["embeddings"][i]) != 384):
                raise ValueError("Index integrity failure")

    def search(self, question):
        if not isinstance(question, str) or not question.strip() or len(question) > 2000:
            raise ValueError("Invalid question")
        result = self.collection.query(query_embeddings=self.encoder.encode([question]),
                                       n_results=CONFIG["top_k"], include=["distances"])
        return [dict(self.items[k], similarity=1.0-d) for k, d in
                zip(result["ids"][0], result["distances"][0], strict=True)]
