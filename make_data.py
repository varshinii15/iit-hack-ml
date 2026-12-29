"""Generate all puzzle files. Same seed -> same files.

    python make_data.py --kit <starter kit folder> --seed 1234 --out data

pool.jsonl      training puzzles: provided families (from the kit), harder versions (levels 2-4) and new types
withheld.jsonl  puzzles of the withheld types; used only for the final model, never in experiments
eval.jsonl      local copy of the hidden test's shape: seen / harder (level 5) / unseen (withheld types)
eval_inputs.jsonl  the same without answers"""
import argparse
import json
import multiprocessing as mp
import os
import random
from collections import Counter

from puzzles.registry import HARD, NEW, WITHHELD

GEN = {**{("hard", k): v for k, v in HARD.items()}, **{("new", k): v for k, v in NEW.items()}}


def make(job):
    kind, fam, n, levels, seed, tag = job
    rng, seen, rows, tries = random.Random(f"{seed}-{tag}-{kind}-{fam}"), set(), [], 0
    while len(rows) < n and tries < 6 * n:  # small types run out of different puzzles; then we stop early
        tries += 1
        lv = levels[len(rows) % len(levels)]
        r = GEN[kind, fam](rng, lv)
        if r["question"] not in seen:
            seen.add(r["question"])
            rows.append({"id": f"{tag}-{kind}-{fam}-{len(rows)}", "family": fam, "difficulty": lv, "source": kind, **r})
    return rows


def dump(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(f"{path}: {len(rows)} rows, {len({r.get('family') for r in rows} - {None})} families")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True)
    ap.add_argument("--seed", type=int, required=True, help="pick your own team number")
    ap.add_argument("--out", default="data")
    ap.add_argument("--per-type", type=int, default=800)
    ap.add_argument("--provided", type=int, default=12000)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tr = lambda n, lv, tag: [("hard", f, n, lv, a.seed, tag) for f in HARD]
    jobs = tr(a.per_type * 5 // 4, [2, 3, 4], "train") + [("new", f, a.per_type, [1, 2, 3, 4], a.seed, "train") for f in NEW]
    ev = [("hard", f, 30, [5], a.seed, "eval") for f in HARD] + [("new", f, 40, [2, 3, 4], a.seed, "eval") for f in WITHHELD]
    with mp.Pool() as pool:
        out = pool.map(make, ev + jobs, chunksize=1)
    evals = [r for rows in out[:len(ev)] for r in rows]
    train = [r for rows in out[len(ev):] for r in rows]
    rng = random.Random(a.seed)
    dev = [json.loads(l) for l in open(os.path.join(a.kit, "data", "dev.jsonl"))]
    rng.shuffle(dev)
    cnt = Counter()
    for r in dev:
        if cnt[r["family"]] < 30:
            cnt[r["family"]] += 1
            evals.append({**r, "split": "seen"})
    for r in evals:
        if "split" not in r:
            r["split"] = "harder" if r["source"] == "hard" else "unseen"
    test_q = {r["question"] for r in evals}
    kit = [json.loads(l) for l in open(os.path.join(a.kit, "data", "train.jsonl"))]
    rng.shuffle(kit)
    kit = [{**r, "source": "provided"} for r in kit[:a.provided]]
    train = [r for r in kit + train if r["question"] not in test_q]
    rng.shuffle(train)
    dump(f"{a.out}/pool.jsonl", [r for r in train if r["family"] not in WITHHELD])
    dump(f"{a.out}/withheld.jsonl", [r for r in train if r["family"] in WITHHELD])
    dump(f"{a.out}/eval.jsonl", evals)
    dump(f"{a.out}/eval_inputs.jsonl", [{"id": r["id"], "question": r["question"]} for r in evals])


if __name__ == "__main__":
    main()
