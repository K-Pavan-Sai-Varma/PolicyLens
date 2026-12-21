"""Only the ten approved policy paths can enter the extraction pipeline."""
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import pymupdf

from .layout import ExtractionError, check, extract_page, flatten, normalize

ROOT = Path(__file__).resolve().parents[2]
POLICIES = ROOT / "data/policies"
OUTPUT = ROOT / "data/processed/asteron-v2.json"
APPROVED = {f"AGT-{i:02}": n for i, n in enumerate([5, 5, 4, 4, 4, 4, 4, 4, 3, 3], 1)}


def discover():
    check(POLICIES.resolve() == POLICIES, "Redirected policy directory")
    files = sorted(POLICIES.glob("*.pdf"))
    check([p.name for p in files] == [code + ".pdf" for code in APPROVED], "Policy inventory mismatch")
    check(all(p.is_file() and p.resolve() == p for p in files), "Unsafe policy path")
    return files


def parse_pdf(data, code, native=False):
    check(code in APPROVED and data.startswith(b"%PDF-"), "Invalid policy or PDF signature")
    result = []
    current = 0
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            check(not doc.needs_pass and not doc.is_repaired, "Encrypted or repaired PDF")
            check(len(doc) == APPROVED[code], "Unexpected page count")
            for current, page in enumerate(doc, 1):
                info, record = extract_page(page, code, len(doc), native)
                if current == 1:
                    metadata = info
                check(info == metadata, "Inconsistent document metadata")
                if native:
                    record["plain_text"] = normalize(page.get_text())
                else:
                    # Independent PDF stream order guards against dropped or reordered text.
                    raw = normalize(page.get_text())
                    check(flatten(record) in raw, "Body differs from PDF text stream")
                result.append(record)
    except Exception as exc:
        raise ExtractionError(f"{code} page {current}: {exc}") from exc
    return dict(metadata, filename=code + ".pdf", source_sha256=hashlib.sha256(data).hexdigest(),
                pages=result)


def check_duplicates(documents):
    seen = {}
    for doc in documents:
        for page in doc["pages"]:
            content = flatten(page).removeprefix(page["section_heading"]).strip().casefold()
            key = page["section_id"]
            check(content not in seen, f"Duplicate page body: {seen.get(content)} and {key}")
            seen[content] = key


def extract(native=False):
    docs = [parse_pdf(path.read_bytes(), path.stem, native) for path in discover()]
    if not native:
        check_duplicates(docs)
    return {"schema_version": "1.0", "engine": "PyMuPDF " + pymupdf.VersionBind,
            "profile": "native-comparison" if native else "asteron-v2-bands", "documents": docs}


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def publish(data):
    check(data["profile"] == "asteron-v2-bands", "Cannot publish diagnostic data")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=OUTPUT.parent, delete=False) as temp:
        path = Path(temp.name)
        try:
            temp.write(encode(data))
            temp.close()
            os.replace(path, OUTPUT)
        finally:
            temp.close()
            path.unlink(missing_ok=True)
