"""Second voice: let the untrained base model solve training puzzles itself and keep only its correct solutions.

    CUDA_VISIBLE_DEVICES=0 python self_solve.py --weights-dir base_weights --pool data/pool.jsonl --out data/own_0.jsonl --shard 0/2

These solutions are written the way the model already reasons, so training on them protects its general ability."""
import argparse
import json
import re
import time

from official_scorer import extract_answer, normalize_answer
from solve import HF, VLLM, chat


def usable(text, row):
    """Correct, finished, and with real reasoning before the answer."""
    a = normalize_answer(extract_answer(text), row["answer_type"])
    return bool(a) and a == normalize_answer(row["answer"], row["answer_type"]) and len(text) > 60 and len(re.findall(r"ANSWER", text)) == 1 and text.strip().splitlines()[-1].strip("*` ").startswith("ANSWER")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights-dir", required=True)
    ap.add_argument("--pool", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=6000, help="puzzles per shard")
    ap.add_argument("--samples", type=int, default=2)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--max-min", type=float, default=90)
    ap.add_argument("--engine", choices=["vllm", "hf"], default="vllm")
    a = ap.parse_args()
    k, m = map(int, a.shard.split("/"))
    rows = [json.loads(l) for l in open(a.pool)][k::m][:a.n]
    eng = (VLLM if a.engine == "vllm" else HF)(f"{a.weights_dir}/base")
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(f"{a.weights_dir}/base")
    prompts, end = [chat(tok, r["question"]) for r in rows], time.time() + 60 * a.max_min
    best = {}
    for s in range(a.samples):
        for i, g in enumerate(eng.run(prompts, 0.7, 100 + s, end)):
            if g and usable(g[0], rows[i]) and (i not in best or len(g[0]) < len(best[i])):
                best[i] = g[0]  # the shorter correct solution
        print(f"sample {s}: {len(best)}/{len(rows)} puzzles solved", flush=True)
    with open(a.out, "w") as f:
        for i, t in sorted(best.items()):
            f.write(json.dumps({"id": rows[i]["id"], "solution": t.strip()}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
