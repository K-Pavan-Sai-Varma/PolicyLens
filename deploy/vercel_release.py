"""Create a self-contained private Vercel project. No cloud commands or credentials."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory, mkdtemp

from deploy.package import FILES, ROOT
from scripts.prepare_encoder import FOLDER, digest


def tracked(name):
    return subprocess.check_output(["git", "show", "HEAD:" + name], cwd=ROOT)


def create():
    (ROOT / "build").mkdir(exist_ok=True)
    out = Path(mkdtemp(prefix="vercel-", dir=ROOT / "build"))

    def add(name, data):
        if re.search(
            rb"(?:gsk|ghp|github_pat)_[a-zA-Z0-9_-]{12,}|BEGIN [A-Z ]*PRIVATE KEY|postgres(?:ql)?://[^ /]+:[^ /]+@",
            data,
        ):
            raise ValueError(f"Review {name} before delivery")
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    for name in FILES + ["app/api/conversation.py", "app/api/serverless.py"]:
        if (
            not name.startswith(("frontend/", "deploy/"))
            and name != "app/api/hosted.py"
        ):
            add(name, tracked(name))
    for name in ["index.py", "vercel.json"]:
        add(name, tracked("deploy/" + name))
    add(".python-version", b"3.13\n")
    lock = tracked("deploy/linux.lock").splitlines()
    add(
        "requirements.txt",
        b"\n".join(
            line for line in lock if not line.startswith((b"reportlab==", b"pypdf=="))
        )
        + b"\n",
    )
    snapshot = ROOT / "data/processed/asteron-v2.json"
    if (
        digest(snapshot)
        != json.loads(tracked("experiments/configs/baseline.json"))["snapshot_sha256"]
    ):
        raise ValueError("Run the approved extraction first")
    add("data/processed/asteron-v2.json", snapshot.read_bytes())
    for name, expected in json.loads(tracked("deploy/encoder.json")).items():
        data = (FOLDER / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Unexpected encoder asset: " + name)
        add("encoder/" + name, data)

    # Build committed UI files in isolation from ignored local .env and public files.
    vite = ROOT / "frontend/node_modules/vite/bin/vite.js"
    with TemporaryDirectory(dir=ROOT / "frontend") as tmp:
        for name in FILES:
            if name.startswith("frontend/"):
                dest = Path(tmp) / name.removeprefix("frontend/")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(tracked(name))
        env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("VITE_", "GROQ_", "POLICYLENS_"))
        }
        env["VITE_API_URL"] = "same-origin"
        subprocess.run(
            ["node", str(vite), "build"],
            cwd=tmp,
            env=env,
            check=True,
            stdout=sys.stderr,
        )
        dist = Path(tmp) / "dist"
        for asset in dist.rglob("*"):
            if asset.is_file():
                if asset.suffix not in {".html", ".svg", ".js", ".css", ".woff2"}:
                    raise ValueError("Unexpected frontend asset")
                add("public/" + asset.relative_to(dist).as_posix(), asset.read_bytes())
    return out


if __name__ == "__main__":
    print(create())
