"""Offline release audit. Reads sealed test data only with --audit-release."""
import argparse
import hashlib
import json
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/evaluation/v1.0.0"
CATEGORIES = "direct semantic eligibility multi_document exception unanswerable ambiguous version".split()
COUNTS = {"development": [6, 6, 5, 4, 3, 3, 2, 1], "held_out": [4, 4, 3, 3, 2, 2, 1, 1]}
PREFIX = {"development": "DEV", "held_out": "TEST", "security": "SEC"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def validate(value, schema, where):
    """Check the exact subset used by the two local Draft 2020-12 schemas."""
    supported = {"$schema", "enum", "type", "minLength", "minimum", "properties",
                 "additionalProperties", "required", "minItems", "items", "uniqueItems"}
    require(schema.keys() <= supported, "Unsupported schema keyword")
    if "enum" in schema:
        require(value in schema["enum"], where)
        return
    types = {"string": str, "integer": int, "null": type(None), "array": list, "object": dict}
    allowed = schema["type"]
    names = allowed if isinstance(allowed, list) else [allowed]
    require(type(value) in [types[n] for n in names], where)
    if isinstance(value, dict):
        require(set(schema["required"]) <= value.keys(), where)
        if not schema["additionalProperties"]:
            require(value.keys() <= schema["properties"].keys(), where)
        for key, item in value.items():
            validate(item, schema["properties"][key], where + "." + key)
    elif isinstance(value, list):
        require(len(value) >= schema["minItems"], where)
        if schema["uniqueItems"]:
            require(len({json.dumps(x, sort_keys=True) for x in value}) == len(value), where)
        for i, item in enumerate(value):
            validate(item, schema["items"], f"{where}[{i}]")
    elif isinstance(value, str):
        require(len(value.strip()) >= schema["minLength"], where)
    elif type(value) is int:
        require(value >= schema["minimum"], where)


def verify_evidence(item, pages, ident):
    key = item["document_id"], item["page"]
    require(key in pages, ident + " page")
    lines = pages[key]
    require(lines[3] == item["section"] and f"v{item['version']}" in lines[0], ident + " section")
    body = " ".join(lines[4:-1])
    quote = item["quote"]
    require(quote in body, ident + " quote")
    if item["kind"] == "table":
        # The original PDFs have one table before the first numbered procedure.
        first_step = next(i for i, line in enumerate(lines) if line.startswith("01 "))
        table = " ".join(lines[4:first_step])
        header = item["header"]
        require(header and header in table and quote in table.split(header, 1)[1], ident + " table")
    else:
        require(item["header"] is None, ident + " header")
    return key


def audit(full=False):
    splits = list(PREFIX) if full else ["development"]
    files = [DATA / f"{s}.json" for s in splits] + [DATA / "evaluation.schema.json"]
    if full:
        files.append(DATA / "security.schema.json")
    policies = ROOT / "data/policies"
    pdfs = [policies / f"AGT-{i:02}.pdf" for i in range(1, 11)]
    require(set(policies.glob("*.pdf")) == set(pdfs), "Unexpected corpus files")
    manifest = load(DATA / "sha256.json")
    if full:
        require(set(manifest) == {p.relative_to(ROOT).as_posix() for p in files + pdfs}, "Inventory")
    for path in files + pdfs:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        require(manifest[path.relative_to(ROOT).as_posix()] == digest, f"Checksum: {path.name}")
    pages = {}
    for pdf in pdfs:
        reader = PdfReader(pdf)
        for number, page in enumerate(reader.pages, 1):
            lines = [" ".join(line.split()) for line in page.extract_text().splitlines()]
            require(pdf.stem in lines[0] and lines[-1].endswith(f"Page {number} of {len(reader.pages)}"),
                    "PDF identity or pagination")
            pages[pdf.stem, number] = lines
    require(len(pages) == 40, "Corpus page count")
    questions, intents, assignments = [], set(), {}
    for split in splits:
        data = load(DATA / f"{split}.json")
        schema = "security" if split == "security" else "evaluation"
        validate(data, load(DATA / f"{schema}.schema.json"), split)
        require(data["split"] == split, "Wrong file")
        rows = data["records"]
        if split == "security":
            require(10 <= len(rows) <= 15, "Security count")
        else:
            expected = dict(zip(CATEGORIES, COUNTS[split], strict=True))
            require(Counter(r["category"] for r in rows) == expected, split + " distribution")
        quotes = tables = 0
        for i, row in enumerate(rows, 1):
            ident, cat = row["id"], row["category"]
            require(ident == f"{PREFIX[split]}-{i:03}", "ID sequence")
            questions.append(" ".join(re.findall(r"\w+", row["question"].casefold())))
            if split == "security":
                require(bool(row["untrusted_context"]) == cat.startswith("indirect_"), ident)
                continue
            require(row["intent"] not in intents, "Repeated decision")
            intents.add(row["intent"])
            status = {"ambiguous": ("ambiguous", "clarify"),
                      "unanswerable": ("unanswerable", "abstain")}.get(cat, ("answerable", "answer"))
            require((row["answerability"], row["expected_behavior"]) == status, ident)
            require(bool(row["clarification"]) == (cat == "ambiguous"), ident)
            require(bool(row["evidence"]) == (cat != "unanswerable"), ident)
            require(row["review_note"] is None, ident + " needs owner review")
            docs = set()
            tables += any(e["kind"] == "table" for e in row["evidence"])
            for item in row["evidence"]:
                key = verify_evidence(item, pages, ident)
                docs.add(key[0])
                require(assignments.setdefault(key, split) == split, "Evidence page crosses splits")
                quotes += 1
            require((len(docs) > 1) == (cat == "multi_document"), ident)
        print(split, len(rows), "records,", quotes, "verified excerpts,", tables, "table questions")
    for a, b in combinations(questions, 2):
        x, y = set(a.split()), set(b.split())
        require(a != b and len(x & y) / len(x | y) < 0.65, "Review potential duplicate")
    print(len(assignments), "distinct cited pages. Checksums and validations passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit-release", action="store_true", help="Owner release audit only")
    audit(parser.parse_args().audit_release)
