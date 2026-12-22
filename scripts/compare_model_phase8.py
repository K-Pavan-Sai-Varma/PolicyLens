"""EX-008E offline preflight only. No credentials, account checks or provider requests."""
import json
import math
from unittest.mock import patch

from app.baseline import generation
from scripts.control_phase8 import OUT, RUN_HASH, capture, contexts, fingerprint, require
from scripts.score_generation import score
from scripts.verify_phase9 import development, digest, read, verify

CANDIDATE = "openai/gpt-oss-120b"


def payload(model, body):
    client = generation.Generator(RUN_HASH)
    client.model = model
    with patch.object(generation.httpx, "post") as post:
        post.return_value.raise_for_status.return_value.json.return_value = {
            "choices": [{"message": {"content": "{}"}}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0}}
        client.request("offline", body)
        post.assert_called_once()
        return post.call_args.kwargs["json"]


def prepare():
    lock = verify()
    frozen = OUT / "generation.json"
    require(digest(frozen) == "e23d0db6a69615e1c58c36e1bb6336c9af00a63fc68492e58ac84687ee844c98",
            "Control drift")
    records = read(frozen)["responses"]
    specs = read(OUT / "control-inputs.json")["records"]
    summary = score(development(), records)
    require(summary == {k: v for k, v in read(frozen)["after"].items() if k != "relevancy"},
            "Historical score drift")
    hashes = {}
    for row, hits in contexts():
        key = row["id"]
        body = capture(row, hits)
        old = records[key]
        require(fingerprint(body) == specs[key]["content_hash"] and
                fingerprint(generation.PROMPT) == old["prompt_sha256"], "Input drift")
        a = payload(old["model"], body)
        b = payload(CANDIDATE, body)
        require(a["model"] != CANDIDATE and dict(a, model=CANDIDATE) == b, "Unexpected variable")
        hashes[key] = fingerprint(b)
    require(len(hashes) == 30 and set(hashes) == set(records), "Incomplete pairing")
    input_estimate = summary["input_tokens"]
    output_cap = len(hashes) * generation.CONFIG["max_output"]
    return dict(experiment="EX-008E", status="offline preflight only", control_lock=lock,
                candidate=CANDIDATE, candidate_request_hashes=hashes,
                control_strict=summary["answer_correctness"],
                control_overall=sum(int(r["correct"]) for r in records.values()),
                attempts=len(hashes), input_estimate=input_estimate, output_cap=output_cap,
                total_estimate=input_estimate + output_cap,
                proposed_ceiling=math.ceil(input_estimate * 1.1) + output_cap)


if __name__ == "__main__":
    print(json.dumps(prepare(), indent=2))
