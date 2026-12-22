"""Render only approved aggregate EX-009 measures."""
from scripts.summary_phase9 import DEST, read


def chart():
    report = read(DEST/"final.json")
    r, g = report["retrieval"], report["integrated"]
    items = [("Complete evidence", r["complete"]), ("Strict answer correctness", g["answer_correctness"]),
             ("Overall correct outcomes", g["overall"]), ("Supported claims", g["faithfulness"]),
             ("Useful citations", g["citation_accuracy"]), ("Claims with supporting citations", g["citation_completeness"]),
             ("Appropriate abstentions", g["unsupported_abstention"]), ("Targeted clarifications", g["clarification"])]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 590" role="img">',
           '<title>First-turn performance on 20 held-out policy questions</title>',
           '<rect width="1080" height="590" fill="#f5f8fc"/>',
           '<g font-family="Segoe UI,Arial,sans-serif" fill="#12304a">']
    def label(x,y,text,size=19,weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{text}</text>')
    label(42,44,"POLICYLENS    /    FINAL EVALUATION    •    20 HELD-OUT QUESTIONS",17,700)
    label(42,94,"Evidence coverage and first-turn outcomes",34,700)
    label(42,128,"GPT-OSS 120B   ·   Dense Top-4   ·   19 generation calls   ·   1 local clarification")
    for i,(title,s) in enumerate(items):
        y = 183+i*46
        label(42,y,title)
        for width,color in [(470,"#dce6ee"),(470*s["value"],"#006d62" if i in (1,2,6,7) else "#386996")]:
            svg.append(f'<rect x="360" y="{y-16}" width="{width:.2f}" height="18" rx="3" fill="{color}"/>')
        label(852,y,f'{100*s["value"]:.2f}%',19,700)
        label(966,y,f'{s["numerator"]}/{s["denominator"]}')
    label(42,555,"Strict scoring requires all required facts. A useful citation can accompany an incomplete answer.",17)
    return "\n".join(svg+["</g></svg>",""])


if __name__ == "__main__":
    (DEST/"final.svg").write_text(chart(),encoding="utf8",newline="\n")
