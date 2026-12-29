"""Error analysis: what kind of mistake is made, per family, with examples to read.

    python errors.py results/voices_s0.7_v1 data/eval.jsonl"""
import json
import sys
from collections import Counter, defaultdict

from official_scorer import extract_answer, normalize_answer


def main():
    lab = {r["id"]: r for r in map(json.loads, open(sys.argv[2]))}
    kinds, ex = defaultdict(Counter), defaultdict(list)
    for g in map(json.loads, open(f"{sys.argv[1]}/generations.jsonl")):
        if g["sample"]:
            continue
        r = lab[g["id"]]
        raw = extract_answer(g["text"])
        a = normalize_answer(raw, r["answer_type"])
        k = ("right" if a == normalize_answer(r["answer"], r["answer_type"]) and a else "ran out of tokens" if g["n_tokens"] >= 1024 else
             "no answer line" if not raw else "wrong format" if not a else "wrong reasoning")
        kinds[r["split"], r["family"]][k] += 1
        if k != "right" and len(ex[k]) < 5:
            ex[k].append((r, g))
    cols = ["right", "wrong reasoning", "wrong format", "no answer line", "ran out of tokens"]
    print("| split | family | " + " | ".join(cols) + " |\n|" + "---|" * 7)
    for (s, f), c in sorted(kinds.items()):
        print(f"| {s} | {f} | " + " | ".join(str(c[k]) for k in cols) + " |")
    for k, v in ex.items():
        print(f"\n## Examples: {k}")
        for r, g in v:
            print(f"\n### {r['id']} (correct: {r['answer']})\n{r['question']}\n--- model ---\n{g['text'][-900:]}")


if __name__ == "__main__":
    main()
