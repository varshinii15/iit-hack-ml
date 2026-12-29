"""Replace the generated placement puzzles by new ones whose solutions write the seat arithmetic out.

    python refresh.py --data data --seed 961739

Error analysis of the first experiments showed that the model skipped this arithmetic. The evaluation set is not touched,
so scores stay comparable. New rows have new ids; solutions that the base model wrote for old rows are not mixed up."""
import argparse
import json
import multiprocessing as mp
import random

from make_data import dump, make

FAMILIES = [("hard", "seating", 1250, [2, 3, 4]), ("hard", "scheduling", 1000, [2, 3, 4]), ("new", "race", 800, [1, 2, 3, 4]),
            ("new", "matching", 600, [1, 2, 3, 4]), ("new", "floors", 800, [1, 2, 3, 4])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--part", type=int, default=50, help="rows per job")
    a = ap.parse_args()
    load = lambda n: [json.loads(l) for l in open(f"{a.data}/{n}.jsonl", encoding="utf-8")]
    test_q = {r["question"] for r in load("eval")}
    jobs = [(k, f, a.part, lv, a.seed, f"v2.{i}") for k, f, n, lv in FAMILIES for i in range(n // a.part)]
    with mp.Pool() as pool:
        new = [r for rows in pool.map(make, jobs, chunksize=1) for r in rows if r["question"] not in test_q]
    swap = {(k, f) for k, f, _, _ in FAMILIES}
    for name in ("pool", "withheld"):
        old = load(name)
        fams = {(r["source"], r["family"]) for r in old} & swap
        rows = [r for r in old if (r["source"], r["family"]) not in swap] + [r for r in new if (r["source"], r["family"]) in fams]
        random.Random(a.seed).shuffle(rows)
        dump(f"{a.data}/{name}.jsonl", rows)


if __name__ == "__main__":
    main()
