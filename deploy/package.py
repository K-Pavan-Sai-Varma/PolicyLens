"""Build a fresh, explicit Docker context from tracked sources, never from the repo root."""

from pathlib import Path
import hashlib
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    """
deploy/Dockerfile deploy/linux.lock deploy/smoke.py
frontend/package.json frontend/package-lock.json frontend/index.html
frontend/public/mark.svg frontend/public/policies.svg
frontend/src/api.js frontend/src/main.jsx frontend/src/style.css
app/api/__init__.py app/api/main.py app/api/hosted.py app/api/models.py
app/api/postgres.py app/api/quota.py app/api/runtime.py app/api/state.py
app/baseline/dense.py app/baseline/encoder.py app/baseline/generation.py
app/ingestion/layout.py app/ingestion/pipeline.py
app/phase5/scoring.py app/phase5/splitting.py app/phase6/rank.py
app/phase8/flow.py app/phase8/clarification.py app/phase8/boundary.py
app/phase8/selected.py app/phase8/sources.py
scripts/prepare_encoder.py scripts/prepare_phase5.py
experiments/configs/baseline.json experiments/configs/selected-120b.json
""".split()
    + [f"data/policies/AGT-{n:02d}.pdf" for n in range(1, 11)]
)


def package():
    (ROOT / "build").mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="release-", dir=ROOT / "build"))
    lines = []
    for name in FILES:
        content = subprocess.check_output(["git", "show", "HEAD:" + name], cwd=ROOT)
        if re.search(
            rb"(?:gsk|ghp|github_pat)_[a-zA-Z0-9_-]{12,}|BEGIN [A-Z ]*PRIVATE KEY|postgres(?:ql)?://[^ /]+:[^ /]+@",
            content,
        ):
            raise ValueError(f"Unexpected credential pattern in {name}")
        dest = folder / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_bytes(content)
        lines.append(hashlib.sha256(content).hexdigest() + "  " + name)
    (folder / "SHA256SUMS").write_text(
        "\n".join(lines) + "\n", encoding="utf8", newline="\n"
    )
    return folder


if __name__ == "__main__":
    print(package())
