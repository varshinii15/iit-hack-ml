"""Score models on eval.jsonl and add one line per result to results.csv.

    python experiment.py --name voices --model <base> --adapter runs/voices/adapter --strengths 0.5 0.7 0.85 1.0
    python experiment.py --name base --model <base>          (untrained model)"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys

from official_scorer import load_predictions, score


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter")
    ap.add_argument("--strengths", type=float, nargs="+", default=[1.0])
    ap.add_argument("--votes", type=int, default=1)
    ap.add_argument("--data", default="data")
    ap.add_argument("--tmp", default="/tmp/exp")
    ap.add_argument("--results", default="results")
    ap.add_argument("--train-python", default=sys.executable, help="python that has peft installed")
    ap.add_argument("--engine", default="auto")
    a = ap.parse_args()
    labels = [json.loads(l) for l in open(f"{a.data}/eval.jsonl")]
    os.makedirs(a.results, exist_ok=True)
    for s in a.strengths if a.adapter else [0.0]:
        tag = f"{a.name}_s{s:g}_v{a.votes}"
        w = f"{a.tmp}/w"
        shutil.rmtree(w, ignore_errors=True)
        os.makedirs(w)
        if a.adapter:
            subprocess.run([a.train_python, "merge.py", "--model", a.model, "--adapter", a.adapter, "--strength", str(s), "--out", w], check=True)
        else:
            os.symlink(os.path.abspath(a.model), f"{w}/base")
        out = f"{a.results}/{tag}"
        subprocess.run([sys.executable, "solve.py", "--input", f"{a.data}/eval_inputs.jsonl", "--output-dir", out, "--weights-dir", w, "--votes", str(a.votes), "--engine", a.engine], check=True)
        obj, acc, per = score(load_predictions(f"{out}/predictions.csv"), labels)
        info = json.load(open(f"{out}/run_info.json"))
        row = {"run": a.name, "strength": s, "votes": a.votes, "objective": round(obj, 4), **{k: round(acc[k], 4) for k in ("seen", "harder", "unseen")},
               "tokens": round(info["mean_generated_tokens"]), "seconds": info["wall_seconds"]}
        f = f"{a.results}/results.csv"
        new = not os.path.exists(f)
        with open(f, "a", newline="") as h:
            wr = csv.DictWriter(h, row)
            if new:
                wr.writeheader()
            wr.writerow(row)
        json.dump({sp: {fam: v for fam, v in d.items()} for sp, d in per.items()}, open(f"{out}/per_family.json", "w"), indent=1)
        print(row, flush=True)
        shutil.rmtree(w, ignore_errors=True)


if __name__ == "__main__":
    main()
