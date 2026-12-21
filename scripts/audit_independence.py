"""Owner-authorized release check only. No vector or held-out content persisted."""
import json
from app.baseline.encoder import Encoder
from scripts.verify_evaluation import DATA, audit, load

if __name__ == "__main__":
    audit(full=True)
    encoder = Encoder()
    a, b = [load(DATA / (name + ".json"))["records"] for name in ("development", "held_out")]
    result = {}
    for field in ("question", "required_facts"):
        def strings(rows):
            return [r[field] if isinstance(r[field], str) else " ".join(r[field]) for r in rows]

        scores = encoder.encode(strings(a)) @ encoder.encode(strings(b)).T
        result[field] = {"pairs": scores.size, "max": float(scores.max()),
                         "pairs_at_or_above_0.65": int((scores >= .65).sum())}
        for idx in scores.ravel().argsort()[::-1][:5]:
            i, j = divmod(int(idx), len(b))
            print(field, a[i]["id"], b[j]["id"], round(float(scores[i,j]), 3))
    print(json.dumps(result))
