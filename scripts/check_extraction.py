"""Compare extracted structures to independent authoring sources, never QA data."""
from datetime import datetime

from app.ingestion.layout import check, flatten
from app.ingestion.pipeline import ROOT, extract, publish


def reference(path):
    meta, *sections = path.read_text(encoding="utf-8-sig").strip().split("\n## ")
    title, details, _ = meta.strip().split("\n\n")
    code, version, date, owner = details.split(" | ")
    info = dict(document_id=code, filename=path.stem + ".pdf", title=title[2:],
                version=version[1:], effective_date=datetime.strptime(date, "%d %b %Y").date().isoformat(),
                owner=owner)
    pages = []
    for n, section in enumerate(sections, 1):
        heading, intro, caption, table, procedure, steps, note = section.strip().split("\n\n")
        matrix = [[c.strip() for c in line.strip("|").split("|")]
                  for i, line in enumerate(table.splitlines()) if i != 1]
        blocks = [dict(type="paragraph", text=intro), dict(type="heading", text=caption[4:]),
                  dict(type="table", headers=matrix[0], rows=matrix[1:]),
                  dict(type="heading", text=procedure[4:])]
        for line in steps.splitlines():
            number, text = line.split(". ", 1)
            blocks.append(dict(type="step", number=int(number), text=text))
        blocks.append(dict(type="note", text=note[2:]))
        pages.append(dict(physical_page=n, section_id=f"{code}.{n}", section_heading=heading,
                          blocks=blocks))
    return info, pages


def score(result):
    rows = []
    for doc in result["documents"]:
        info, expected = reference(ROOT / "data/source" / (doc["document_id"] + ".md"))
        for page, gold in zip(doc["pages"], expected, strict=True):
            tables = [b for b in page["blocks"] if b["type"] == "table"]
            actual = [tables[0]["headers"], *tables[0]["rows"]] if len(tables) == 1 else []
            table = gold["blocks"][2]
            matrix = [table["headers"], *table["rows"]]
            matches = sum(i < len(actual) and j < len(actual[i]) and actual[i][j] == cell
                          for i, row in enumerate(matrix) for j, cell in enumerate(row))
            linked = sum(i < len(actual) and j < len(actual[i]) and j < len(actual[0])
                         and actual[0][j] == matrix[0][j] and actual[i][0] == row[0]
                         and actual[i][j] == row[j]
                         for i, row in enumerate(matrix[1:], 1) for j in range(1, len(row)))
            plain = page.get("plain_text", "")
            refs = [b for b in gold["blocks"] if b["type"] != "table"]
            obtained = [b for b in page["blocks"] if b["type"] != "table"]
            # Independent of token recall, require exact, ordered, typed structures.
            structure = [{k: v for k, v in b.items() if k != "bbox"} for b in page["blocks"]]
            rows.append({
                "page": gold["section_id"],
                "metadata": all(doc[k] == v for k, v in info.items())
                and all(page[k] == gold[k] for k in ("section_id", "physical_page", "section_heading")),
                "prose": sum(b["text"] == a["text"] and b["type"] == a["type"]
                             for a, b in zip(obtained, refs)),
                "ordered_body": flatten(page) == flatten(gold),
                "plain_stream": flatten(gold) in plain if plain else flatten(gold) == flatten(page),
                "cells": matches, "linked_values": linked, "table": actual == matrix,
                "detected_tables": len(tables), "structure": structure == gold["blocks"],
                "note_as_table": any(gold["blocks"][-1]["text"] in b["headers"] for b in tables),
            })
    return rows


def verify(result):
    rows = score(result)
    failed = [r["page"] for r in rows if not all(r[k] for k in
              ("metadata", "structure", "ordered_body", "plain_stream", "table"))]
    check(len(rows) == 40 and not failed, f"Source verification failed: {failed}")
    return rows


if __name__ == "__main__":
    corpus = extract()
    verify(corpus)
    publish(corpus)
    print("Published 40 source-verified pages")
