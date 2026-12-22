"""Aggregate historical development records only. No provider or protected split."""
import json
from app.phase8.selected import LOCK, selected_generator
from scripts.verify_phase9 import OUT, development, read, require, sha, snapshot, verify
from scripts.score_generation import score, ratio

DEST = OUT.parent / "phase9"


def selected():
    parent = verify()
    lock = read(LOCK)
    generator = selected_generator()
    expected = snapshot()
    expected["generation"]["model"] = "openai/gpt-oss-120b"
    require(generator.model == expected["generation"]["model"] and
            all(lock[k] == v for k, v in expected.items()) and
            lock["parent_lock_sha256"] == parent, "Selected config drift")
    require(sha((OUT/"model-120b.json").read_bytes().replace(b"\r\n", b"\n")) ==
            lock["comparison_sha256_lf"], "Comparison drift")
    return sha(LOCK.read_bytes().replace(b"\r\n", b"\n"))


def summarize():
    lock = selected()
    rows = development()
    judged = sum(bool(r["evidence"]) for r in rows)
    excerpts = sum(len(r["evidence"]) for r in rows)
    require((len(rows), judged, excerpts) == (30, 27, 45), "Denominators")
    root = OUT.parent
    old = read(root/"EX-004-01.json")
    audit = read(root/"phase5/integrity.json")
    misses = read(root/"phase5/diagnosis.json")
    corrected = audit["corrected_baseline"]["summary"]
    original = dict(old["mean"], complete=judged-len(misses),
                    excerpts=excerpts-sum(not item["legacy_found"] for case in misses.values()
                                          for item in case["missing"]),
                    context=corrected["context"],
                    latency=dict(median=old["median_ms"], p95=old["p95_ms"]))
    dense = read(root/"phase6/comparison.json")["cases"]["dense-4"]["summary"]
    cases = read(root/"phase7/comparison.json")["cases"]
    retrieval = {}
    for name, k, s in [("Original", 5, original), ("Rescored", 5, corrected),
                       ("Fixed 256", 5, audit["selected"]["summary"]), ("Dense", 4, dense),
                       ("Retained", 4, cases["Dense 20/4"]["summary"]),
                       ("CE rejected", 4, cases["CE 20/4"]["summary"])]:
        retrieval[name] = dict({m:s[m] for m in ("hit","recall","precision","rr","ndcg")},
                               k=k, complete=ratio(s["complete"], judged),
                               excerpts=ratio(s["excerpts"], excerpts), mean_tokens=s["context"]["mean"],
                               run_latency_ms=s.get("latency", s.get("latency_ms")))
    generation = {}
    for name, path in [("Baseline", root/"EX-004-01-generation.json"), ("Control", OUT/"generation.json"),
                       ("B rejected", OUT/"prompt-b.json"), ("Selected", OUT/"model-120b.json")]:
        report = read(path)
        records = report["responses"]
        require(set(records) == {r["id"] for r in rows}, "Unpaired development records")
        stats = score(rows, records)
        source = report.get("after", report.get("summary"))
        require(all(source[k] == v for k,v in stats.items()), "Scoring drift")
        stats.update(overall=ratio(sum(bool(r["correct"]) for r in records.values()), len(rows)),
                     validation=ratio(stats["completed"], len(rows)),
                     total_tokens=stats["input_tokens"]+stats["output_tokens"],
                     source=path.relative_to(root).as_posix(), relevancy=source.get("relevancy"))
        generation[name] = stats
    security = read(OUT/"boundary.json")
    routing = read(OUT/"clarification.json")
    require(security["passed"] == len(security["records"]) == 12 and
            [r["field"] for r in routing["development_rows"] if r["field"]] == ["absence", "band"],
            "Recheck manual safeguard review")
    return dict(checkpoint="eea1911", selected_lock_sha256_lf=lock, split="development",
                retrieval=retrieval, historical_live_generation=generation,
                offline=dict(security=ratio(security["passed"], len(security["records"])),
                             routing=routing["development"], synthetic=routing["synthetic"],
                             functional_clarification=ratio(2,2), exact_attribute=ratio(1,2),
                             source="EX-008D manual review"),
                final_integrated_live=None)


def chart(title, subtitle, rows, columns):
    """Common 0–100 scale across all panels. Put exact values beside each bar."""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 440" role="img">',
           f'<title>{title}</title><desc>{subtitle}</desc>',
           '<rect width="1200" height="440" fill="#f6f9fc"/>',
           '<g font-family="Segoe UI,Arial,sans-serif" fill="#15324a">']
    def label(x,y,t,size=17,w=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}">{t}</text>')
    label(32,36,"POLICYLENS   /   DEVELOPMENT     •     30 QUESTIONS",15,700)
    label(32,80,title,32,700)
    label(32,112,subtitle)
    for j,(heading,_) in enumerate(columns):
        label(218+j*244,158,heading,16,700)
    for i,(name,record) in enumerate(rows.items()):
        y=196+i*(200//(len(rows)-1))
        accent=name in ("Retained","Selected")
        label(32,y,name,17,700 if accent else 400)
        for j,(_,get) in enumerate(columns):
            x=218+j*244
            value=100*get(record)
            color="#007466" if accent else "#51789b"
            for width,fill in ((145,"#dfe7ed"),(1.45*value,color)):
                svg.append(f'<rect x="{x}" y="{y-13}" width="{width:.2f}" height="13" rx="3" fill="{fill}"/>')
            label(x+152,y,f"{value:.2f}%",15)
    return "\n".join(svg+["</g></svg>",""])


def artifacts():
    d = summarize()
    retrieval = chart("Complete evidence and ranking quality",
                      "27 evidence-bearing questions. Top-5 for the first three rows, Top-4 thereafter. CE = cross-encoder.",
                      d["retrieval"], [("Complete", lambda r:r["complete"]["value"]),
                      ("Excerpts", lambda r:r["excerpts"]["value"]), ("Page precision", lambda r:r["precision"]),
                      ("Page recall", lambda r:r["recall"])])
    generation = chart("Historical live generation before local clarification",
                       "Strict uses 25 questions, overall 30. Claim counts vary. Control = 20B, Selected = 120B.",
                       d["historical_live_generation"],
                       [(label, lambda r,m=m:r[m]["value"]) for label,m in
                        [("Strict","answer_correctness"), ("Overall","overall"),
                         ("Faithfulness","faithfulness"), ("Citation accuracy","citation_accuracy")]])
    return {"development.json": json.dumps(d,indent=2)+"\n", "retrieval.svg":retrieval,
            "generation.svg":generation}


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    for filename, content in artifacts().items():
        (DEST/filename).write_text(content, encoding="utf8", newline="\n")
