"""Development-only casebook. Read frozen dispositions, never invoke a provider."""
from collections import Counter
from scripts.control_phase8 import OUT, contexts, manifest
from scripts.score_phase8 import read, require
from app.baseline.generation import validate

CASEBOOK = OUT / "offline-review.md"


def replay(record, hits):
    if record["status"] == "unavailable":
        require(record["error"] == "invalid_response" and "generation_ms" in record
                and record["output_tokens"] > 0, "Recheck rejection stage")
        return "Rejected after JSON decoding. Original payload and validator branch unavailable."
    value = dict(status=record["status"], answer=record["answer"], citations=record["cited_ranks"])
    result = validate(value, hits)
    require(result["answer"] == record["answer"] and result["status"] == record["status"]
            and [c["chunk_id"] for c in result["citations"]] ==
            [hits[i-1]["id"] for i in value["citations"]], "Normalized replay mismatch")
    return "Normalized output accepted."


def build():
    require(manifest() == read(OUT / "control-inputs.json"), "Evidence drift")
    runs = [read(OUT / name)["responses"] for name in ("generation.json", "prompt-b.json")]
    lines = ["# EX-008C Development casebook", "",
             "Source snapshot 30445a2. Each block reproduces the application output. "
             "Insufficient and unavailable text is standardized. Original model payloads "
             "cannot be inferred from these messages. Ranks refer to the same four passages. "
             "Pass and fail use the expected behavior for each category. "
             "See [remediation routes](../../../EXPERIMENT_LOG.md#ex-008c-offline-review).", ""]
    counts = Counter()
    for row, hits in contexts():
        key = row["id"]
        pair = [r[key] for r in runs]
        outcome = {(True, True): "Both pass", (True, False): "Regression",
                   (False, True): "Improvement", (False, False): "Both fail"}[
                       tuple(r["correct"] for r in pair)]
        counts[outcome] += 1
        lines.extend([f"## {key} · {outcome}", "", row["question"], "",
                      f"**Expected {row['expected_behavior']}** — {row['expected_answer']}", "",
                      "Required facts — " + " · ".join(row["required_facts"]), ""])
        for e in row["evidence"]:
            lines.extend([f"{e['document_id']} v{e['version']} p. {e['page']} · {e['section']}", "",
                          "> " + e["quote"].replace("\n", "\n> "), ""])
        if not row["evidence"]:
            lines.extend(["No labeled policy support. Retrieved sections were " +
                          ", ".join(h["metadata"]["section_id"] for h in hits) + ".", ""])
        for arm, r in zip(("Control", "Prompt B"), pair, strict=True):
            check = replay(r, hits)
            lines.extend([f"**{arm}** · {r['status']} · ranks {r['cited_ranks']} · "
                          f"{r['input_tokens']} input and {r['output_tokens']} output tokens", "",
                          "> " + r["answer"].replace("\n", "\n> "), "",
                          check + (" " + r["note"] if r["note"] else ""), ""])
            for claim in r["claims"]:
                if not set(claim["supporting_ranks"]).intersection(r["cited_ranks"]):
                    issue = "Uncited" if claim["supporting_ranks"] else "Unsupported"
                    lines.extend([f"- {issue} — {claim['claim']}", ""])
    return "\n".join(lines), counts


if __name__ == "__main__":
    body, totals = build()
    CASEBOOK.write_text(body, encoding="utf8")
    print(totals)
