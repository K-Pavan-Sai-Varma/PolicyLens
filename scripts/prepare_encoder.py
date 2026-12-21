"""Download only the pinned baseline encoder and tokenizer. No remote code."""
import hashlib
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL = "sentence-transformers/all-MiniLM-L6-v2"
WEIGHTS = "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db"
FOLDER = ROOT / ".cache" / MODEL / REVISION
FILES = ("modules.json", "1_Pooling/config.json", "config.json", "config_sentence_transformers.json",
         "sentence_bert_config.json", "special_tokens_map.json", "tokenizer.json",
         "tokenizer_config.json", "vocab.txt", "model.safetensors")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def prepare():
    for name in FILES:
        target = FOLDER / name
        if target.exists() and (name != FILES[-1] or digest(target) == WEIGHTS):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_suffix(".part")
        url = f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}"
        with urllib.request.urlopen(url, timeout=90) as response, part.open("wb") as stream:
            shutil.copyfileobj(response, stream)
        if name == FILES[-1] and digest(part) != WEIGHTS:
            raise ValueError("Unexpected model digest")
        part.replace(target)
        print(name, target.stat().st_size, flush=True)


if __name__ == "__main__":
    prepare()
