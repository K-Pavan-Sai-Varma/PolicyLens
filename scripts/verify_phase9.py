"""Read-only Phase 9 preflight. Never open the protected split."""
import hashlib
import json

from app.baseline.dense import ROOT
from app.baseline.generation import PROMPT, CONFIG
from app.phase8.sources import CATALOG
from scripts.control_phase8 import OUT, RUN, RUN_HASH, manifest, digest, require
from scripts.evaluate_baseline import DATA, development

BASE = "20406e8e2503f5d881e63fc5e0c57029318e61df"
LOCK = ROOT / "experiments/configs/phase9.json"
RELEASE = DATA / "sha256.json"
FILES = """
app/baseline/generation.py app/baseline/dense.py app/baseline/encoder.py
app/phase5/scoring.py app/phase5/splitting.py app/phase6/rank.py
app/phase8/flow.py app/phase8/clarification.py app/phase8/sources.py app/phase8/boundary.py
scripts/live_phase8.py scripts/run_phase5.py scripts/run_phase6.py scripts/control_phase8.py
scripts/evaluate_baseline.py scripts/score_generation.py scripts/score_phase8.py
experiments/configs/baseline.json experiments/configs/phase5.json
experiments/configs/phase6.json experiments/configs/phase7.json
experiments/results/phase6/search.json experiments/results/phase8/control-inputs.json
requirements-baseline.lock EVALUATION.md
""".split()


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot():
    release = read(RELEASE)
    prefix = "data/evaluation/v1.0.0/"
    accessible = [prefix + name for name in ("development.json", "security.json",
                                             "evaluation.schema.json", "security.schema.json")]
    accessible += [f"data/policies/AGT-{i:02}.pdf" for i in range(1, 11)]
    protected = prefix + "held_out.json"
    require(set(release) == set(accessible + [protected]), "Unexpected release files")
    for name in accessible:
        require(digest(ROOT / name) == release[name], "Release drift: " + name)
    require(len(development()) == 30 and digest(RUN) == RUN_HASH, "Snapshot drift")
    run = read(RUN)
    plan = run["plan"]
    require(plan["control"] == [20, 4] and plan["chunk"] == ["fixed", 256, 0, "L6"]
            and run["encoder"][:2] == [CONFIG["encoder"], CONFIG["revision"]], "Selection drift")
    require(manifest() == read(OUT / "control-inputs.json"), "Development evidence drift")
    return dict(base=BASE, release="v1.0.0", manifest_sha256=digest(RELEASE),
                protected_expected_sha256=release[protected], protected_count=20,
                retrieval=dict(chunk=plan["chunk"], encoder=run["encoder"], metric=plan["metric"],
                               database="Chroma CPU", candidates=20, final_k=4, tie=plan["tie"],
                               reranker=None, snapshot=RUN_HASH, catalog=CATALOG,
                               corpus=CONFIG["snapshot_sha256"]),
                generation=dict({k: CONFIG[k] for k in ("provider", "model", "prompt", "max_output",
                                                        "temperature", "daily_calls")},
                                prompt_utf8_sha256=sha(PROMPT.encode()), reasoning="low",
                                format="json_object", fallback=False),
                flow=["gate", "route", "Generator.answer", "validate and match citations"],
                scoring="first turn, no session, no retries, frozen EVALUATION.md",
                files_lf_sha256={p: sha((ROOT / p).read_bytes().replace(b"\r\n", b"\n")) for p in FILES})


def verify():
    require(snapshot() == read(LOCK), "Phase 9 configuration drift")
    checksum = sha(LOCK.read_bytes().replace(b"\r\n", b"\n"))
    require(checksum == "72da4d612ceded52d6d656583947aaa319eab8a4d80a16dded1efa89b906f36e",
            "Lock digest mismatch")
    return checksum


if __name__ == "__main__":
    print("Verified lock SHA-256", verify(), "Protected bytes unchecked")
