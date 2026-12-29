"""Data for the last training step (notebook 6): the weak families again, now with solutions that skip no step.

    python polish.py --kit <starter kit> --data data --seed 961739 --tok <base model>     (writes data/train_polish.jsonl)

Needs data/train_big.jsonl and the test sets of notebook 5. Puzzles of a test set are never used."""
import argparse
import json
import multiprocessing as mp
import os
import random
from collections import Counter

from clarify import days
from explain import coding, rewrite
from make_data import dump
from puzzles.fresh import FRESH
from puzzles.more import MORE
from puzzles.registry import HARD
from puzzles.table import Table

ORG = {"seating": 5000, "scheduling": 4500, "coding": 5000, "calendar": 1500, "arith": 500, "blood": 500, "direction": 500, "series": 500}
GEN = {"seating": 3000, "scheduling": 3500, "coding": 4000, "calendar": 500, "arith": 300, "blood": 300, "direction": 300, "series": 300}
load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]


def gen(job):
    kind, f, n, seed, part = job
    rng, rows, seen, tries = random.Random(f"{seed}-polish-{kind}-{f}-{part}"), [], set(), 0
    Table.EXPLAIN = True
    while len(rows) < n and tries < 20 * n:
        tries += 1
        r = (HARD if kind == "hard" else MORE)[f](rng, [3, 4, 5][tries % 3] if kind == "hard" else 1 + tries % 4)
        if r["question"] not in seen:
            seen.add(r["question"])
            if f == "coding":
                r["solution"] = coding(r["solution"])
            if f == "calendar":
                r["solution"] = days(r["solution"])
            rows.append({"id": f"polish-{kind}-{f}-{part}-{len(rows)}", "family": f, "source": kind, "voice": None, **r})
    return rows


def org(r):
    s = rewrite(r) if r["family"] in ("seating", "scheduling", "coding") else days(r["solution"])
    return s and {"id": r["id"], "family": r["family"], "source": "provided", "voice": None, "question": r["question"], "answer": r["answer"], "answer_type": r["answer_type"], "solution": s}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True)
    ap.add_argument("--data", default="data")
    ap.add_argument("--seed", type=int, default=961739)
    ap.add_argument("--tok", help="base model folder; solutions longer than 950 tokens are left out")
    a = ap.parse_args()
    rng = random.Random(a.seed + 6)
    kit = lambda n: load(os.path.join(a.kit, "data", n + ".jsonl"))
    big = load(f"{a.data}/train_big.jsonl")
    used, block = {r["id"] for r in big}, {r["question"] for r in load("fresh/eval.jsonl") + load(f"{a.data}/eval.jsonl") + kit("dev") + kit("dev_unlabeled")}
    with mp.Pool() as pool:
        jobs = [("hard", f, 50, a.seed, i) for f, n in GEN.items() for i in range(n // 50)] + [("new", f, 50, a.seed, i) for f in MORE for i in range(8)]
        made = [r for rows in pool.map(gen, jobs, chunksize=1) for r in rows]
        # The organisers' puzzles: first those that no model has seen, then the ones whose solution is now clearer.
        train = kit("train")
        rng.shuffle(train)
        train.sort(key=lambda r: r["id"] in used)
        cnt, pick = Counter(), []
        for r in train:
            if cnt[r["family"]] < ORG[r["family"]] * 1.06 and (r["id"] not in used or r["family"] in ("seating", "scheduling", "coding")):
                cnt[r["family"]] += 1
                pick.append(r)
        theirs = [r for r in pool.map(org, pick, chunksize=50) if r]
    # A share of the earlier new-type puzzles, half of them in the model's own words, so that nothing is forgotten.
    rng.shuffle(big)
    own, rest = [r for r in big if r.get("voice") == "own"], [r for r in big if r.get("voice") != "own" and r["source"] == "new"]
    rows, seen, long_ = [], set(), 0
    if a.tok:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(a.tok)
    for r in theirs + made + own[:2500] + rest[:2500]:
        if r["question"] in block or r["question"] in seen:
            continue
        if a.tok and len(tok(r["solution"])["input_ids"]) > 950:
            long_ += 1
            continue
        seen.add(r["question"])
        rows.append(r)
    rng.shuffle(rows)
    assert not {r["family"] for r in rows} & set(FRESH) and all(r["solution"].rstrip().endswith(f"ANSWER: {r['answer']}") or r.get("voice") == "own" for r in rows)
    dump(f"{a.data}/train_polish.jsonl", rows)
    print(dict(Counter(r["source"] for r in rows)), "| too long:", long_, "|", dict(Counter(r["family"] for r in rows).most_common(12)))


if __name__ == "__main__":
    main()
