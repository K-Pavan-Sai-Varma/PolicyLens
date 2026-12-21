"""Asteron v2 born-digital template. Fail closed on unknown page layouts."""
import re
from datetime import datetime


class ExtractionError(ValueError):
    """The input cannot safely be represented by this extraction profile."""


def check(ok, reason):
    if not ok:
        raise ExtractionError(reason)


def normalize(text):
    return " ".join(text.split())


def words(spans):
    return normalize(" ".join(s["text"] for s in spans))


def bounds(spans):
    check(spans, "Empty block")
    boxes = [s["bbox"] for s in spans]
    return [round(fn(b[i] for b in boxes), 2) for i, fn in enumerate((min, min, max, max))]


def block(role, spans):
    return {"type": role, "bbox": bounds(spans), "text": words(spans)}


def reconstruct(page, spans):
    """Each shaded band is one row. Common left edges define columns, even on wraps."""
    check(spans, "Missing table")
    ymin, ymax = bounds(spans)[1::2]
    bands = sorted((d["rect"] for d in page.get_drawings()
                    if d["fill"] and d["rect"].width > page.rect.width * 0.8
                    and d["rect"].y0 < ymax and d["rect"].y1 > ymin), key=lambda r: r.y0)
    columns = sorted({round(s["bbox"][0]) for s in spans})
    check(len(bands) == 4 and len(columns) == 3, "Unexpected row or column count")
    cells = [[[] for _ in columns] for _ in bands]
    for span in spans:
        x, y = span["origin"]
        matches = [i for i, r in enumerate(bands) if r.y0 < y < r.y1]
        check(len(matches) == 1, "Unassigned or overlapping table row")
        cells[matches[0]][columns.index(round(x))].append(span)
    matrix = [[words(sorted(cell, key=lambda s: s["origin"][1])) for cell in row]
              for row in cells]
    check(all(all(row) for row in matrix), "Empty table cell")
    check(len(set(matrix[0])) == len(columns), "Duplicate table header")
    return matrix


def extract_page(page, code, total, native=False):
    spans = [s for b in page.get_text("dict")["blocks"] for line in b.get("lines", [])
             for s in line["spans"] if s["text"].strip()]
    check(len(spans) >= 15, "Missing text layer or incomplete page")
    spans.sort(key=lambda s: (round(s["origin"][1]), s["origin"][0]))
    number = page.number + 1
    header = words(spans[:2])
    match = re.fullmatch(r"ASTERON / GLOBAL TECHNOLOGIES (AGT-\d{2}) / v(\d+\.\d+)", header)
    check(match and match[1] == code, "Policy ID mismatch")
    metadata = re.fullmatch(r"Effective (.+?) / Owner: (.+)", words(spans[3:4]))
    check(metadata, "Missing effective date or owner")
    date = datetime.strptime(metadata[1], "%d %b %Y").date().isoformat()
    check(words(spans[-1:]) == f"Page {number} of {total}", "Physical page mismatch")
    check("fictional company" in spans[-2]["text"], "Missing fictional designation")
    info = {"document_id": code, "title": words(spans[2:3]), "version": match[2],
            "effective_date": date, "owner": metadata[2]}
    heading = words(spans[4:5])
    check(heading.startswith(f"{number}. "), "Section numbering mismatch")
    body = spans[5:-2]
    heads = [i for i, s in enumerate(body) if s["size"] == 13]
    check(len(heads) == 2, "Expected table and procedure headings")
    first, second = heads
    grid = body[first+1:second]
    if native:
        # Comparison only. Keep all detections, including false positives.
        matrices = [[[normalize(c or "") for c in row] for row in t.extract()]
                    for t in page.find_tables().tables]
    else:
        matrices = [reconstruct(page, grid)]
    blocks = [block("paragraph", body[:first]), block("heading", [body[first]])]
    for matrix in matrices:
        blocks.append({"type": "table", "bbox": bounds(grid), "headers": matrix[0],
                       "rows": matrix[1:]})
    blocks.append(block("heading", [body[second]]))
    tail = body[second+1:]
    markers = [i for i, s in enumerate(tail) if re.fullmatch(r"\d{2}", s["text"].strip())
               and s["size"] == 11 and s["origin"][0] < 50]
    check([tail[i]["text"] for i in markers] == ["01", "02", "03"], "Invalid step numbers")
    note = next((i for i, s in enumerate(tail) if s["size"] == 11 and i not in markers), None)
    check(note and markers[0] == 0 and note > markers[-1], "Missing note or procedure")
    for n, (start, stop) in enumerate(zip(markers, markers[1:] + [note]), 1):
        step = block("step", tail[start+1:stop])
        blocks.append(dict(step, number=n))
    blocks.append(block("note", tail[note:]))
    result = {"physical_page": number, "section_id": f"{code}.{number}",
              "section_heading": heading, "heading_bbox": bounds([spans[4]]),
              "size_pt": [round(page.rect.width, 2), round(page.rect.height, 2)],
              "blocks": blocks}
    return info, result


def flatten(page):
    """Serialize logical content in reading order, excluding repeated furniture."""
    parts = [page["section_heading"]]
    for b in page["blocks"]:
        if b["type"] == "table":
            parts.extend(b["headers"])
            for row in b["rows"]:
                parts.extend(row)
        else:
            if b["type"] == "step":
                parts.append(f"{b['number']:02}")
            parts.append(b["text"])
    return normalize(" ".join(parts))
