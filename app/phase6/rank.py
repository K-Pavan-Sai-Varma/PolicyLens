"""Label-free rankings over an approved in-memory chunk map and local Chroma collection."""
import math
import re
from collections import Counter, defaultdict


def ordered(scores):
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


def terms(text):
    return re.findall(r"\w+", text.casefold())


class BM25:
    def __init__(self, items):
        self.postings = defaultdict(dict)
        self.lengths = {}
        for key, item in items.items():
            tokens = terms(item["text"])
            self.lengths[key] = len(tokens)
            for term, count in Counter(tokens).items():
                self.postings[term][key] = count
        self.avg = sum(self.lengths.values()) / len(items)

    def search(self, question, k1=1.2, b=.75):
        if k1 <= 0 or not 0 <= b <= 1:
            raise ValueError("Invalid BM25 parameters")
        scores = defaultdict(float)
        for term in sorted(set(terms(question))):
            posting = self.postings.get(term, {})
            idf = math.log1p((len(self.lengths)-len(posting)+.5)/(len(posting)+.5))
            for key, tf in posting.items():
                norm = 1-b+b*self.lengths[key]/self.avg
                scores[key] += idf*tf*(k1+1)/(tf+k1*norm)
        return ordered(scores)


def dense(question, encoder, collection):
    # The small corpus fits in one request. Resolve boundary ties before limiting candidates.
    vector = encoder.encode([question])
    result = collection.query(query_embeddings=vector, n_results=collection.count(),
                              include=["distances"])
    return ordered({key: 1-distance for key,distance in
                    zip(result["ids"][0], result["distances"][0], strict=True)})


def fuse(lists, depth, constant, dense_weight=1):
    if depth <= 0 or constant <= 0 or not 0 < dense_weight < math.inf:
        raise ValueError("Invalid RRF settings")
    scores = defaultdict(float)
    for index, ranking in enumerate(lists):
        seen = set()
        for rank, (key, _) in enumerate(ranking[:depth], 1):
            if key not in seen:
                scores[key] += (dense_weight if index == 0 else 1)/(constant+rank)
                seen.add(key)
    return ordered(scores)


def scope(question):
    """Only accept an explicit exclusive scope prefix. Never infer dates from events."""
    match = re.match(r"only in (AGT-\d{2})(?: section (\d+))?(?: version (\d+\.\d+))?"
                     r"(?: effective (\d{4}-\d\d-\d\d))?:\s+(.+)", question, re.I)
    if not match:
        return {}
    policy, section, version, date, body = match.groups()
    if re.search(r"AGT-|compare|versus|previous|superseded|historical|conflict|other polic|"
                 r"\bold\b|\bversion\b|\beffective\b", body, re.I):
        return {}
    policy = policy.upper()
    fields = dict(document_id=policy, section_id=policy+"."+section if section else None,
                  version=version, effective_date=date)
    return {k:v for k,v in fields.items() if v}


def select(question, items, rankings, method, depth, k, constant=60, metadata=False, dense_weight=1):
    if not 0 < k <= depth:
        raise ValueError("Depth must cover context")
    filters = scope(question) if metadata else {}
    def scoped(ranking):
        if not filters:
            return ranking
        return [(key,score) for key,score in ranking
                if all(items[key]["metadata"].get(f)==v for f,v in filters.items())]
    if method == "hybrid":
        result = fuse([scoped(rankings[m]) for m in ("dense","bm25")], depth, constant, dense_weight)
    elif method in ("dense","bm25"):
        result = scoped(rankings[method])[:depth]
    else:
        raise ValueError(method)
    return result[:k]
