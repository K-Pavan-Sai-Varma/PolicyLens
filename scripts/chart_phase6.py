"""Render benchmark plots directly from paired observations."""
import json
from scripts.chart_phase5 import render
from scripts.run_phase6 import DEST


def plot(folder=DEST):
    runs = json.loads((folder/"comparison.json").read_bytes())["cases"]
    rows = [(k,v["summary"]) for k,v in runs.items()]
    render(folder,"ranking","Evidence and ranking by retrieval setting",
           "27 judged queries. Each page earns credit once. A complete query needs every verified passage.",
           rows,[("Complete / 27",lambda s:s["complete"],27,0),
                 ("Excerpts / 45",lambda s:s["excerpts"],45,0),
                 ("Page precision",lambda s:s["precision"],1,3),
                 ("nDCG",lambda s:s["ndcg"],1,3)])
    render(folder,"context","Context and search costs",
           "30 development queries. Hybrid time adds sequential search and fusion costs. Scales start at zero.",
           rows,[("Mean tokens",lambda s:s["context"]["mean"],None,0),
                 ("P95 tokens",lambda s:s["context"]["p95"],None,0),
                 ("Median ms",lambda s:s["latency"]["median"],None,3),
                 ("P95 ms",lambda s:s["latency"]["p95"],None,3)])


if __name__ == "__main__":
    plot()
