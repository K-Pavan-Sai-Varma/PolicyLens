"""EX-008E selection. Construct a session-local generator without making a call."""
import hashlib
import json

from app.baseline.generation import Generator, ROOT

LOCK = ROOT / "experiments/configs/selected-120b.json"


def selected_generator():
    data = LOCK.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != "204310e500261a984dff3a1cf7da6e4264a4fb0fa30e01f041f0592adc467a36":
        raise ValueError("Selected model lock drift")
    spec = json.loads(data)
    generator = Generator(spec["retrieval"]["snapshot"])
    generator.model = spec["generation"]["model"]
    return generator
