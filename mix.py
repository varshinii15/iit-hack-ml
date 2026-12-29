"""Build one training file ('arm'). All experiment arms have the same size, so differences come from content only.

    python mix.py --arm provided|breadth|voices|final --n 8000 --out data/train_voices.jsonl"""
import argparse
import glob
import json
import random
from collections import Counter

load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["provided", "breadth", "voices", "final"], required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--data", default="data")
    ap.add_argument("--own-share", type=float, default=0.4, help="share of rows that use the model's own solution")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--first", help="use the rows of this file first (the base model has already tried them)")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    rows = load(f"{a.data}/pool.jsonl") + (load(f"{a.data}/withheld.jsonl") if a.arm == "final" else [])
    rng.shuffle(rows)
    if a.first:
        tried = {r["id"] for r in load(a.first)}
        seen, rank = Counter(), {}
        withheld = {r["id"] for r in load(f"{a.data}/withheld.jsonl")} if a.arm == "final" else set()
        for r in rows:  # tried rows, then up to 350 of every withheld type, then the rest
            seen[r["family"]] += r["id"] in withheld
            rank[r["id"]] = 0 if r["id"] in tried else 1 if r["id"] in withheld and seen[r["family"]] <= 350 else 2
        rows.sort(key=lambda r: rank[r["id"]])
    by = {s: [r for r in rows if r["source"] == s] for s in ("provided", "hard", "new")}
    share = {"provided": 1.0} if a.arm == "provided" else {"provided": .30, "hard": .25, "new": .45}
    out = [r for s, w in share.items() for r in by[s][:round(a.n * w)]]
    if len(out) < a.n:
        print(f"note: only {len(out)} rows available; raise --per-type in make_data.py for more")
    if a.arm in ("voices", "final"):
        own = {r["id"]: r["solution"] for p in glob.glob(f"{a.data}/own_*.jsonl") for r in load(p)}
        have = [r for r in out if r["id"] in own]
        rng.shuffle(have)
        pick = {r["id"] for r in have[:round(a.own_share * len(out))]}
        out = [{**r, "solution": own[r["id"]], "voice": "own"} if r["id"] in pick else r for r in out]
    rng.shuffle(out)
    with open(a.out, "w", encoding="utf-8") as f:
        f.writelines(json.dumps({k: r.get(k) for k in ("id", "family", "source", "voice", "question", "answer", "answer_type", "solution")}, ensure_ascii=False) + "\n" for r in out)
    print(a.arm, len(out), dict(Counter(r["source"] for r in out)), "own voice:", sum(r.get("voice") == "own" for r in out))


if __name__ == "__main__":
    main()
