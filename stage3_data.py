"""python stage3_data.py <train_big.jsonl> <train_polish.jsonl>  -> data/train_stage3.jsonl and test3/"""
import json, multiprocessing as mp, os, random, sys
from collections import Counter
from make_data import make
from polish import gen
from puzzles.fresh import FRESH
from puzzles.registry import HARD, NEW
from stage3_types import LETTERS, OTHER, SUMS, TEST_ONLY

SEED = 314159
load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
KEEP = ("id", "family", "source", "voice", "question", "answer", "answer_type", "solution")
ALL = {**SUMS, **LETTERS, **OTHER, **TEST_ONLY}


def own(job):
    f, n, levels, tag = job
    rng, seen, rows, tries = random.Random(f"{SEED}-{tag}-{f}"), set(), [], 0
    while len(rows) < n and tries < 20 * n:
        tries += 1
        r = ALL[f](rng, levels[tries % len(levels)])
        if r["question"] not in seen:
            seen.add(r["question"])
            rows.append({"id": f"{tag}-{f}-{len(rows)}", "family": f, "source": "stage3", "voice": None, **r})
    return rows


def main():
    big, pol = load(sys.argv[1]), load(sys.argv[2])
    rng = random.Random(SEED)
    fresh = load("fresh/eval.jsonl")
    used = {r["question"] for r in big + pol + fresh}
    with mp.Pool() as pool:
        flat = lambda f, jobs: [r for part in pool.imap(f, jobs) for r in part]
        # New test: the 480 'seen' puzzles stay; 'harder' and 'unseen' are new, and no model has met them.
        hard = [r for part in pool.imap(make, [("hard", f, 45, [5], SEED, "test3") for f in HARD]) for r in [x for x in part if x["question"] not in used][:30]]
        new = flat(own, [(f, 40, [2, 3, 4], "test3") for f in TEST_ONLY])
        test = [{**r, "split": "harder"} for r in hard] + [{**r, "split": "unseen"} for r in new]
        rows = flat(own, [("number_code", 2600, [1, 2, 3, 3], "s3"), ("weekday", 2600, [2, 3, 3, 4], "s3"), ("month_day", 300, [1], "s3"), ("clock_time", 1200, [1], "s3")]
                    + [(f, 300, [1, 2, 3, 4], "s3") for f in LETTERS] + [(f, 220, [1, 2, 3, 4], "s3") for f in OTHER])
        # Harder scheduling, seating and letter codes; only solutions that fit well inside the answer limit.
        G = {"scheduling": 60, "seating": 24, "coding": 20, "arith": 8, "series": 6, "direction": 4, "blood": 4}
        made = flat(gen, [("hard", f, 50, SEED, i) for f, n in G.items() for i in range(n)])
        rows += [r for r in made if len(r["solution"]) <= 2300]
        rows += flat(make, [("new", f, 50, [2, 3, 4], SEED, "s3") for f in NEW])
    n_new = len(rows)
    # Earlier puzzles, so that nothing is forgotten: the model's own words first of all.
    rng.shuffle(big)
    rng.shuffle(pol)
    # Old number-code solutions state sums without working them out, so they are left out.
    ok = lambda r: not (r["family"] == "coding" and r["answer_type"] == "integer")
    pools = [([r for r in big if r.get("voice") == "own"], 3600), ([r for r in pol if r["source"] == "provided" and r["family"] != "calendar" and ok(r)], 3200),
             ([r for r in big if r["source"] == "provided" and r.get("voice") != "own" and r["family"] in ("blood", "series", "arith", "direction")], 1600), ([r for r in pol if r["source"] == "new"], 1200)]
    for p, n in pools:
        rows += p[:n]
    block = {r["question"] for r in fresh + test}
    if os.path.exists("data/eval.jsonl"):
        block |= {r["question"] for r in load("data/eval.jsonl")}
    rows = list({r["question"]: r for r in rows if r["question"] not in block}.values())
    rng.shuffle(rows)
    assert not {r["family"] for r in rows} & (set(TEST_ONLY) | set(FRESH)), "test type in training data"
    os.makedirs("data", exist_ok=True)
    os.makedirs("test3", exist_ok=True)
    put = lambda p, rs: open(p, "w", encoding="utf-8").writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rs)
    put("data/train_stage3.jsonl", [{k: r.get(k) for k in KEEP} for r in rows])
    # One input file: the 960 old test puzzles and the 480 new ones.
    put("test3/eval.jsonl", fresh + test)
    put("test3/eval_inputs.jsonl", [{"id": r["id"], "question": r["question"]} for r in fresh + test])
    assert len({r["id"] for r in fresh + test}) == len(fresh + test)
    print("training rows:", len(rows), "| new:", n_new, "| test:", dict(Counter(r["split"] for r in fresh + test)))


if __name__ == "__main__":
    main()
