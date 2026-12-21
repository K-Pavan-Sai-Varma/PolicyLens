"""Render the controlled Markdown subset used by the fictional policy library."""
import re
import sys
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
NAVY, TEAL, INK = "#142E48", "#006E68", "#23394D"
W, H = A4
L, WIDTH = 44, W - 88
COUNTS = [5, 5, 4, 4, 4, 4, 4, 4, 3, 3]


def render(source):
    meta, *pages = source.read_text(encoding="utf-8-sig").strip().split("\n## ")
    title, info, label = meta.strip().split("\n\n")
    code, version, date, owner = info.split(" | ")
    title = title.removeprefix("# ")
    if source.stem != code or "fictional" not in label:
        raise ValueError(source)
    buf = BytesIO()
    c = Canvas(buf, pagesize=A4, invariant=1, pageCompression=1)
    c.setTitle(title)
    c.setAuthor("Asteron Global Technologies (fictional)")
    expected = []

    def box(x, y, w, h, color):
        c.setFillColor(color)
        c.rect(x, y, w, h, stroke=0, fill=1)

    def text(x, y, value, size=11, color=INK, bold=False, limit=WIDTH):
        font = "Helvetica-Bold" if bold else "Helvetica"
        if c.stringWidth(value, font, size) > limit + 0.01:
            raise ValueError(f"{code} overlong: {value}")
        c.setFillColor(color)
        c.setFont(font, size)
        c.drawString(x, y, value)
        expected.append(value)

    def wrap(value, width, size=11.5, bold=False):
        return simpleSplit(value, "Helvetica-Bold" if bold else "Helvetica", size, width)

    for number, page in enumerate(pages, 1):
        heading, intro, sub, table, action, steps, note = page.strip().split("\n\n")
        if not heading.startswith(f"{number}. ") or not note.startswith("> "):
            raise ValueError(heading)
        box(0, H-89, W, 89, NAVY)
        box(L, 802, 5, 17, "#56D6BA")
        text(L+13, 805, "ASTERON   /   GLOBAL TECHNOLOGIES", 10, "#FFFFFF", True)
        text(421, 805, code+"    /    "+version, 10, "#90F1D9", True, 130)
        text(L, 770, title, 19, "#FFFFFF", True)
        text(L, 729, "Effective "+date+"     /     Owner: "+owner, 10, TEAL, True)
        text(L, 687, heading, 22, NAVY, True)
        y = 657
        for line in wrap(intro, WIDTH):
            text(L, y, line, 11.5)
            y -= 16
        y -= 15
        text(L, y, sub.removeprefix("### "), 13, TEAL, True)
        y -= 12
        rows = table.splitlines()
        for i, row in enumerate(rows):
            if i == 1:
                continue
            cells = row.strip("|").split("|")
            widths = [123, 190, WIDTH-313]
            if len(cells) != 3:
                raise ValueError(row)
            lines = [wrap(v.strip(), w-18, 10.5, i == 0) for v,w in zip(cells,widths)]
            height = max(map(len, lines))*14+16
            box(L, y-height, WIDTH, height, NAVY if not i else "#E8F2F2" if i%2==0 else "#F2F6FA")
            x = L
            for cell, width in zip(lines,widths):
                for j, line in enumerate(cell):
                    text(x+9, y-18-j*14, line, 10.5, INK if i else "#FFFFFF", not i, width-18)
                x += width
            y -= height
        y -= 29
        text(L, y, action.removeprefix("### "), 13, TEAL, True)
        y -= 23
        for i, step in enumerate(steps.splitlines(), 1):
            if not step.startswith(f"{i}. "):
                raise ValueError(step)
            text(L, y, f"{i:02}", 11, TEAL, True)
            for line in wrap(step[3:], WIDTH-28):
                text(L+28, y, line, 11.5, limit=WIDTH-28)
                y -= 16
            y -= 8
        lines = wrap(note[2:], WIDTH-34, 11)
        height = 15*len(lines)+26
        if y < 90+height:
            raise ValueError(f"{code} page {number} overflow {y}")
        box(L, 86, WIDTH, height, "#E2F3EE")
        box(L, 86, 4, height, TEAL)
        for i, line in enumerate(lines):
            text(L+16, 86+height-21-15*i, line, 11, limit=WIDTH-34)
        box(L, 62, WIDTH, 1, "#CCD8DE")
        text(L, 40, label, 9, NAVY, True)
        text(465, 40, f"Page {number} of {len(pages)}", 10, TEAL, True, 86)
        c.showPage()
    c.save()
    pdf = PdfReader(buf)
    if len(pdf.pages) != len(pages):
        raise ValueError(code)
    actual = " ".join(p.extract_text() for p in pdf.pages)
    if actual.split() != " ".join(expected).split():
        raise ValueError(f"{code}: PDF text round trip failed")
    return buf.getvalue()


def main():
    outputs = {}
    targets = {f"AGT-{i:02}": n for i,n in enumerate(COUNTS,1)}
    for path in sorted((ROOT/"data/source").glob("*.md")):
        raw = path.read_text(encoding="utf-8-sig")
        if raw.count("\n## ") != targets[path.stem]:
            raise ValueError(path)
        for ref, page in re.findall(r"(AGT-\d+) p\.(\d+)", raw):
            if not 1 <= int(page) <= targets[ref]:
                raise ValueError((ref, page))
        outputs[path.stem] = render(path)
    if outputs.keys() != targets.keys():
        raise ValueError("Missing policy")
    folder = ROOT/"data/policies"
    folder.mkdir(parents=True, exist_ok=True)
    for code, content in outputs.items():
        path = folder/(code+".pdf")
        if "--check" in sys.argv:
            if path.read_bytes() != content:
                raise ValueError(f"Rebuild differs: {path}")
        else:
            path.write_bytes(content)
    print("Validated 10 policies, 40 pages")


if __name__ == "__main__":
    main()
