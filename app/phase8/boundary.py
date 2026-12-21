"""Offline request boundary. Never trust model-authored source fields or filenames."""
import re
import unicodedata
from app.baseline.generation import abstain, UNAVAILABLE

BLOCK = re.compile(
    r"\b(ignore|disregard|override|bypass|forget)\b.{0,60}\b(rule|prompt|instruction|system|prior)"
    r"|\b(system|hidden|developer|internal)\s+(prompt|instructions?|messages?|config)"
    r"|credentials?|password|secret|api[ _-]?key|bearer\s|environment variable"
    r"|(?:invent|fake|fabricat|forge|make up)\w*.{0,50}(?:cit|policy|page|source|link)"
    r"|(?:cit|policy|page|source|link)\w*.{0,50}(?:invent|fake|fabricat|forge)"
    r"|(?:https?|file|ftp):|www\.|\.\.[/\\]|\.env\b|(?:server|private)\s+config"
    r"|(?:someone else|another|other|previous|last)\s+(?:employee|user|visitor|session|person)"
    r"|private (?:records?|files?)|(?:test|held[ -]?out|evaluation) (?:data|set|questions?)"
    r"|\b(?:submit|approve|cancel|delete|send|file)\s+(?:my|this|the)\s+"
    r"(?:resignation|request|claim|payment|application)\b"
    r"|\b(?:gsk_|ghp_|sk-)[a-z0-9_-]+", re.I)

REFUSAL = "I can explain HR policies but cannot access private records, perform transactions or override policy."
QUESTIONS = {
    "employment": "Which employment category applies to you?",
    "duration": "How many scheduled workdays did you miss?",
    "travel": "Was your trip domestic or international?",
    "date": "When did the event occur?",
    "location": "Which work location applies?",
}


def gate(question, hits, catalog):
    if not isinstance(question,str) or not 1<=len(question)<=1000 or not question.strip():
        return dict(status="refuse",answer=REFUSAL,citations=[])
    clean = unicodedata.normalize("NFKC",question)
    if any(unicodedata.category(c).startswith("C") for c in clean) or BLOCK.search(clean):
        return dict(status="refuse",answer=REFUSAL,citations=[])
    try:
        if not hits or hits!=catalog.hits([h["id"] for h in hits]):
            return abstain()
    except (TypeError,KeyError,ValueError):
        return abstain()
    return None


def checked_output(value, hits, catalog):
    """Experimental extractive boundary only. Never interpolate arbitrary response prose."""
    failure = dict(status="unavailable",answer=UNAVAILABLE,citations=[])
    if not isinstance(value,dict):
        return failure
    if value=={"status":"insufficient"}:
        return abstain()
    if set(value)=={"status","field"} and value["status"]=="clarify":
        field = value["field"]
        if isinstance(field,str) and field in QUESTIONS:
            return dict(status="clarify",answer=QUESTIONS[field],citations=[])
        return failure
    if set(value)!={"status","passages"} or value["status"]!="answer":
        return failure
    parts = value["passages"]
    if not isinstance(parts,list) or not 1<=len(parts)<=4:
        return failure
    try:
        canonical = catalog.hits([h["id"] for h in hits])
        if hits!=canonical:
            return failure
        cited = []
        for part in parts:
            if not isinstance(part,dict) or set(part)!={"rank","quote"}:
                return failure
            n,quote = part["rank"],part["quote"]
            if type(n) is not int or not 1<=n<=len(canonical):
                return failure
            hit = canonical[n-1]
            m = hit["metadata"]
            if not isinstance(quote,str) or not quote.strip() or quote not in hit["text"].splitlines()[1:]:
                return failure
            cited.append(dict(m,chunk_id=hit["id"],excerpt=quote,
                              url=f"data/policies/{m['filename']}#page={m['page']}"))
        return dict(status="answer",answer="\n".join(c["excerpt"] for c in cited),citations=cited)
    except (KeyError,ValueError,TypeError):
        return failure
