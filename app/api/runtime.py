"""Local retrieval and immutable PDF assets. No evaluation records at runtime."""
import hashlib
from types import MappingProxyType

from app.baseline.dense import APPROVED, POLICIES, ROOT
from app.baseline.encoder import Encoder
from app.phase5.scoring import pages, require
from app.phase5.splitting import build
from app.phase6.rank import dense
from app.phase8.sources import Catalog, CATALOG
from app.phase8.selected import selected_generator


class Runtime:
    def __init__(self, directory=ROOT / ".cache/api/chroma"):
        import chromadb
        from chromadb.config import Settings

        selected_generator()  # verifies the pinned 120B lock without calling Groq
        self.encoder = Encoder()
        items = build(pages(), self.encoder, "fixed", 256, 0)
        keys = sorted(items)
        metadata = [items[k]["metadata"] for k in keys]
        self.catalog = Catalog(keys, metadata)
        self.documents = documents(metadata)
        self.client = chromadb.PersistentClient(
            path=str(directory), settings=Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(
            name="api_" + CATALOG[:24], embedding_function=None,
            configuration={"hnsw": {"space": "cosine", "num_threads": 1}})
        require(self.collection.configuration["hnsw"]["space"] == "cosine", "Index metric")
        existing = set(self.collection.get(include=[])["ids"])
        require(existing <= set(keys), "Unexpected vectors")
        missing = [k for k in keys if k not in existing]
        if missing:
            self.collection.add(ids=missing,
                                embeddings=self.encoder.encode([items[k]["text"] for k in missing]))
        require(self.collection.count() == len(keys), "Incomplete index")

    def search(self, question):
        if self.encoder.count(question) > self.encoder.limit:
            raise QuestionTooLong
        candidates = dense(question, self.encoder, self.collection)[:20]
        return self.catalog.hits([key for key, _ in candidates[:4]])


class QuestionTooLong(ValueError):
    pass


def documents(metadata):
    """Only serve verified bytes from the ten catalog PDFs, never a client path."""
    hashes = {m["document_id"]: m["source_sha256"] for m in metadata}
    require(set(hashes) == set(APPROVED), "PDF inventory")
    files = {}
    for code in APPROVED:
        path = POLICIES / (code + ".pdf")
        require(path.resolve() == path, "Unexpected PDF path")
        data = path.read_bytes()
        require(hashlib.sha256(data).hexdigest() == hashes[code], "PDF changed")
        files[code] = data
    return MappingProxyType(files)
