"""Only the authorized MiniLM and BGE safetensors and tokenizer assets."""
import shutil
import urllib.request

from scripts.prepare_encoder import FILES, MODEL, REVISION, WEIGHTS, ROOT, digest

MODELS = {
    "L6": (MODEL, REVISION, WEIGHTS, ""),
    "L12": ("sentence-transformers/all-MiniLM-L12-v2", "a50ef00143b4d5391434df20ae11632588ac25be",
            "d2d541e5f101695ae495eacd867a8d025ecfe8f9674fb23aa6cf93cdb60a5542", ""),
    "BGE": ("BAAI/bge-small-en-v1.5", "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a",
            "3c9f31665447c8911517620762200d2245a2518d6e7208acc78cd9db317e21ad",
            "Represent this sentence for searching relevant passages: "),
}


def directory(alias):
    name, revision, _, _ = MODELS[alias]
    return ROOT / ".cache" / name / revision


def prepare(alias):
    name, revision, expected, _ = MODELS[alias]
    for file in FILES:
        path = directory(alias) / file
        if path.exists() and (file != "model.safetensors" or digest(path) == expected):
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".part")
        url = f"https://huggingface.co/{name}/resolve/{revision}/{file}"
        with urllib.request.urlopen(url, timeout=120) as src, temp.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        if file == "model.safetensors" and digest(temp) != expected:
            raise ValueError("Weight checksum mismatch")
        temp.replace(path)
    print(alias, "weights verified", flush=True)


if __name__ == "__main__":
    for alias in MODELS:
        prepare(alias)
