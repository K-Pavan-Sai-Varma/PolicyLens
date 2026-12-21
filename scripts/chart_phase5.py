"""Render frozen Phase 5 measurements, or a repeat directory, without plotting dependencies."""
import argparse
import json
from pathlib import Path
from scripts.run_phase5 import PLAN, OUT


def render(folder, name, title, note, rows, columns):
    height = 147 + 37*len(rows)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" '
           f'viewBox="0 0 1120 {height}" role="img" aria-label="{title}">',
           '<rect width="100%" height="100%" fill="#f8fafc"/>',
           '<g font-family="Segoe UI,Arial,sans-serif" fill="#142f45">']

    def label(x, y, text, size=15, weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{text}</text>')

    label(26, 36, title, 24, 700)
    label(26, 63, note)
    label(26, 101, "Case", 15, 700)
    for i, (case, _) in enumerate(rows):
        label(26, 137+i*37, case, 16, 600)
    for j, (metric, get, maximum, digits) in enumerate(columns):
        x = 165 + j*236
        label(x, 101, metric, 15, 700)
        values = [get(row) for _, row in rows]
        for i, value in enumerate(values):
            y = 123+i*37
            color = ["#097665", "#3874ac", "#87599f", "#b65b29"][j]
            width = 144*value/(maximum or max(values))
            svg.extend([f'<rect x="{x}" y="{y}" width="144" height="15" fill="#e1e8ef"/>',
                        f'<rect x="{x}" y="{y}" width="{width:.2f}" height="15" fill="{color}"/>'])
            label(x+152, y+14, f"{value:.{digits}f}")
    svg.append("</g></svg>")
    (folder/(name+".svg")).write_text("\n".join(svg)+"\n", encoding="utf8")


def charts(folder):
    rows = [(key,json.loads((folder/(key+".json")).read_bytes())["summary"]) for key in PLAN]
    render(folder, "quality", "Development evidence at five retrieved chunks",
           "27 questions with evidence. Context includes expansion only for parent cases. MRR and nDCG score the original ranks.",
           rows, [("Raw complete / 27", lambda r:r["raw_complete"],27,0),
                  ("Context complete / 27", lambda r:r["complete"],27,0),
                  ("MRR",lambda r:r["rr"],1,3), ("nDCG",lambda r:r["ndcg"],1,3)])
    render(folder, "cost", "CPU cost and context size",
           "One fresh process per case. Mean context uses encoder tokens. Each column runs from zero to its observed maximum.",
           rows, [("Build (s)",lambda r:r["build_s"],None,2),
                  ("Median query (ms)",lambda r:r["latency_ms"]["median"],None,1),
                  ("Peak RSS (MiB)",lambda r:r["peak_mib"],None,0),
                  ("Mean context",lambda r:r["context"]["mean"],None,0)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder",type=Path,default=OUT)
    charts(parser.parse_args().folder)
