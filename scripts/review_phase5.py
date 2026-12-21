"""Run after repeating control and larger. No generation or evaluation split selection."""
import json
from scripts.run_phase5 import Cpu, PLAN, ROOT, OUT, CONFIG, build, pages, development, require
from scripts.evaluate_baseline import RESULTS
from app.baseline.dense import chunks, fingerprint


def read(path):
    return json.loads(path.read_bytes())


class Audit(Cpu):
    def verify(self, texts):
        lengths = []
        for i in range(0, len(texts), 16):
            batch = texts[i:i+16]
            encoded = self.model.tokenize(batch)
            for text, ids, mask in zip(batch, encoded["input_ids"], encoded["attention_mask"], strict=True):
                expected = self.tokenizer.encode(text, truncation=False, add_special_tokens=True)
                require(ids[mask.bool()].tolist() == expected and len(expected) <= self.limit,
                        "Token mismatch")
                lengths.append(len(expected))
        return [len(lengths), max(lengths)]

    def encode(self, texts):
        self.semantic.append(self.verify(texts))
        return super().encode(texts)


def review():
    old = read(RESULTS/"EX-004-01.json")
    flags = read(RESULTS/"EX-004-01-support.json")
    source = pages()
    rows = development()
    require(old["config"] == CONFIG and PLAN["control"] == [
        "fixed", CONFIG["max_tokens"], CONFIG["overlap"], "L6", False], "Control drift")
    audit = {}
    runs = {}
    for alias in ("L6", "L12", "BGE"):
        enc = Audit(alias)
        queries = enc.verify([enc.prefix+r["question"] for r in rows])
        for name, (method, cap, overlap, model, parent) in PLAN.items():
            if alias != model:
                continue
            frozen = read(OUT/(name+".json"))
            enc.semantic = []
            items = build(source, enc, method, cap, overlap)
            require(sorted(items) == sorted(frozen["chunks"]), name)
            audit[name] = dict(limit=enc.limit, documents=enc.verify([v["text"] for v in items.values()]),
                               queries=queries, semantic=[sum(n for n,_ in enc.semantic),
                                                       max((m for _,m in enc.semantic), default=0)],
                               raw=frozen["summary"]["raw_complete"])
            if name not in ("control","larger"):
                continue
            run = read(ROOT/".cache/phase5/repeat"/(name+".json"))
            for key in ("chunks","corpus","development","encoder","parameters","k","metric","versions"):
                require(run[key] == frozen[key], key)
            for q, ref in zip(run["queries"], frozen["queries"], strict=True):
                for key in ("id","ranked","support","metrics","context_tokens"):
                    require(q[key] == ref[key], key)
            if name == "control":
                original = {c["id"]: c for c in chunks(enc)}
                mapped = {}
                for key,item in items.items():
                    meta = {k:v for k,v in item["metadata"].items()
                            if k not in ("start","end","overlap_chars")}
                    mapped[key] = fingerprint([meta,item["text"]])
                require(set(mapped.values()) == set(original), "Historical chunks")
                for q, ref in zip(run["queries"],old["queries"],strict=True):
                    require(q["id"] == ref["id"] and [mapped[k] for k in q["ranked"]] == ref["chunks"],
                            "Historical ranking")
            runs[name] = run
            print(name, audit[name], flush=True)
    require([k for k,v in audit.items() if v["raw"] == 27] == ["larger"], "Revisit selection")
    changes = {q["id"]:[flags[q["id"]],q["support"]] for q in runs["control"]["queries"]
               if q["support"] and q["support"] != flags[q["id"]]}
    require(list(changes) == ["DEV-018"], "Unexpected correction")
    report = dict(historical=old["mean"], corrected_flags=changes, token_counts_and_maxima=audit,
                  corrected_baseline=runs["control"], selected=runs["larger"])
    (OUT/"integrity.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__ == "__main__":
    review()
