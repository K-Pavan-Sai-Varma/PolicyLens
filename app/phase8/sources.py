"""Canonical evidence for the frozen dense retrieval selection. No evaluation data."""
from copy import deepcopy
from app.baseline.dense import POLICIES, APPROVED, fingerprint
from app.phase5.scoring import page_text, pages, require
from scripts.prepare_encoder import digest

CATALOG = "00444a064ee6a80d07a20e3fdb3274e4ce908a4c3244465d0c6642d7615f1037"


class Catalog:
    def __init__(self,keys,metadata):
        require(fingerprint([keys,metadata])==CATALOG, "Catalog integrity")
        source = pages()
        self._items = {}
        for key,m in zip(keys,metadata,strict=True):
            doc = m["document_id"]
            require(doc in APPROVED and m["filename"]==doc+".pdf","Unknown PDF")
            path = POLICIES/m["filename"]
            require(path.resolve()==path and digest(path)==m["source_sha256"],"PDF integrity")
            p = source[doc,m["page"]]
            require(m["section_id"]==p["section_id"] and m["heading"]==p["section_heading"],
                    "Section integrity")
            text = m["heading"]+"\n"+page_text(p)[m["start"]:m["end"]]
            require(fingerprint([m,text])==key, "Chunk integrity")
            self._items[key] = dict(id=key,metadata=deepcopy(m),text=text)

    def hits(self,keys):
        if len(keys)>4 or len(set(keys))!=len(keys) or any(k not in self._items for k in keys):
            raise ValueError("Invalid context")
        return [deepcopy(self._items[k]) for k in keys]
