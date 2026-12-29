"""Bigger training set: the 26,000 rows of train_final.jsonl plus 34,000 more, and a new test set that no model was trained on.

    python grow.py plan  --kit <starter kit> --data data --seed 961739     (writes data/extra.jsonl and fresh/)
    python grow.py build --data data                                       (writes data/train_big.jsonl)

Between the two steps self_solve.py lets the base model solve a part of extra.jsonl (files data/own_big_*.jsonl).
The families with the most errors (seating, scheduling, coding, calendar) get twice as many new rows."""
import argparse
import glob
import json
import multiprocessing as mp
import os
import random
from collections import Counter

from clarify import days, letters
from make_data import dump, make
from puzzles.fresh import FRESH
from puzzles.registry import HARD

WEAK = ("seating", "scheduling", "coding", "calendar")
load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
want = lambda f, weak, other: weak if f in WEAK else other


def fresh_job(job):
    f, n, seed = job
    rng, rows, seen = random.Random(f"{seed}-fresh-{f}"), [], set()
    while len(rows) < n:
        r = FRESH[f](rng, [2, 3, 4][len(rows) % 3])
        if r["question"] not in seen:
            seen.add(r["question"])
            rows.append({"id": f"fresh-new-{f}-{len(rows)}", "family": f, "source": "fresh", "split": "unseen", **r})
    return rows


def plan(a):
    rng = random.Random(a.seed + 5)
    kit = lambda n: load(os.path.join(a.kit, "data", n + ".jsonl"))
    old, first = load(f"{a.data}/eval.jsonl"), load(f"{a.data}/train_final.jsonl")
    used_id, used_q = {r["id"] for r in first}, {r["question"] for r in first}
    # 1. The new test set: other dev puzzles, new level-5 puzzles, and six types that never appear in any training file.
    old_q, cnt, test = {r["question"] for r in old}, Counter(), []
    dev = kit("dev")
    rng.shuffle(dev)
    for r in dev:
        if r["question"] not in old_q and cnt[r["family"]] < 60:
            cnt[r["family"]] += 1
            test.append({**r, "split": "seen"})
    with mp.Pool() as pool:
        for rows in pool.map(make, [("hard", f, 60, [5], a.seed, "fresh") for f in HARD], chunksize=1):
            test += [{**r, "split": "harder"} for r in rows if r["question"] not in old_q | used_q][:30]
        for rows in pool.map(fresh_job, [(f, 40, a.seed) for f in FRESH]):
            test += rows
        jobs = [("hard", f, 50, [2, 3, 4], a.seed, f"v3.{i}") for f in HARD for i in range(want(f, 48, 20))]
        made = [r for rows in pool.map(make, jobs, chunksize=1) for r in rows]
    os.makedirs("fresh", exist_ok=True)
    dump("fresh/eval.jsonl", test)
    dump("fresh/eval_inputs.jsonl", [{"id": r["id"], "question": r["question"]} for r in test])
    # 2. The new training rows. Nothing that is in a test set or was used before.
    block = {r["question"] for r in test + old + kit("dev") + kit("dev_unlabeled")} | used_q
    rest = load(f"{a.data}/pool.jsonl") + load(f"{a.data}/withheld.jsonl")
    more = [{**r, "source": "provided"} for r in kit("train")]
    rng.shuffle(rest)
    rng.shuffle(more)
    rng.shuffle(made)
    got, extra = Counter(), []
    limit = {("provided", f): want(f, 1900, 900) for f in HARD} | {("hard", f): want(f, 2075, 1050) for f in HARD}
    for r in rest + made + more:
        k = (r["source"], r["family"])
        if r["id"] in used_id or r["question"] in block:
            continue
        if k in limit and got[k] >= limit[k] or r["source"] == "new" and sum(v for (s, _), v in got.items() if s == "new") >= 10300:
            continue
        got[k] += 1
        block.add(r["question"])
        r["solution"] = letters(r["solution"]) if r["family"] == "coding" else days(r["solution"]) if r["family"] == "calendar" else r["solution"]
        extra.append(r)
    rng.shuffle(extra)
    dump(f"{a.data}/extra.jsonl", extra)
    print(dict(Counter(r["source"] for r in extra)))


def build(a):
    own = {r["id"]: r["solution"] for p in glob.glob(f"{a.data}/own_big_*.jsonl") for r in load(p)}
    rows = load(f"{a.data}/train_final.jsonl")
    for r in load(f"{a.data}/extra.jsonl"):
        r = {k: r.get(k) for k in ("id", "family", "source", "voice", "question", "answer", "answer_type", "solution")}
        rows.append({**r, "solution": own[r["id"]], "voice": "own"} if r["id"] in own else r)
    random.Random(a.seed).shuffle(rows)
    qs = {r["question"] for r in rows}
    test = {r["question"] for r in load("fresh/eval.jsonl") + load(f"{a.data}/eval.jsonl")}
    assert len(qs) == len(rows) and not qs & test and not {r["family"] for r in rows} & set(FRESH), "repeated or leaked puzzles"
    dump(f"{a.data}/train_big.jsonl", rows)
    print(dict(Counter(r["source"] for r in rows)), "own voice:", sum(r["voice"] == "own" for r in rows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["plan", "build"])
    ap.add_argument("--kit")
    ap.add_argument("--data", default="data")
    ap.add_argument("--seed", type=int, default=961739)
    a = ap.parse_args()
    {"plan": plan, "build": build}[a.step](a)
