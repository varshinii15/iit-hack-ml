"""Inference for the hidden test. Self-contained and offline.

    python solve.py --input test_inputs.jsonl --output-dir out/ --weights-dir weights/

weights/base holds one merged model (no separate adapter). The puzzle text is only ever passed to the model.
Round 0 is greedy; later rounds are sampled, and the answers the model itself wrote on its ANSWER lines are put to a
vote. A puzzle whose leading answer is 3 votes ahead gets no more samples. A new round starts only when it would still
fit into the time budget, so a slow machine gives fewer votes, never a late run. vLLM is used when it works; otherwise plain transformers.

The file layout and the ANSWER pattern follow the organisers' starter kit (solve.py, evaluate.py)."""
import argparse
import csv
import glob
import hashlib
import json
import os
import platform
import re
import struct
import time
from collections import Counter

SYSTEM = ("You solve reasoning puzzles. Work through the puzzle in short, clear steps and check each step against the "
          "given facts. End with one line 'ANSWER: <answer>' that holds only the answer.")
MAX_NEW = 1024
ANSWER = re.compile(r"ANSWER[*_`]*\s*[:：]\s*(.+)", re.IGNORECASE)
NESTED = re.compile(r"[*_`#\s]*(?:final\s+)?ANSWER[*_`]*\s*[:：]\s*(.+)", re.IGNORECASE)


def chat(tok, question):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)


def extract(text):
    m = ANSWER.findall(text or "")
    a = m[-1].strip() if m else ""
    n = NESTED.match(a)
    while n:
        a = n.group(1).strip()
        n = NESTED.match(a)
    return re.sub(r"^[*_`\"'\s]+|[*_`\"'\s.]+$", "", a)[:64]


def vote_key(a):
    """Answers that differ only in spelling details count as the same vote. Uses the model's answer only."""
    k = re.sub(r"[\s,_]+", "", a.lower().replace("\u2212", "-"))
    k = re.sub(r"(?<=[a-z])-|-(?=[a-z])", "", k)  # north-east = northeast, but -5 is not 5
    if re.fullmatch(r"[+-]?\d+\.\d+", k):
        k = k.rstrip("0").rstrip(".")
    return k


def vote(answers):
    """answers: in round order, the greedy one first. Most votes wins; ties go to the earliest."""
    a = [x for x in answers if x]
    if not a:
        return ""
    c = Counter(map(vote_key, a))
    return next(x for x in a if c[vote_key(x)] == max(c.values()))


def settled(answers, lead=3):
    """True when one answer is `lead` votes ahead: more samples would hardly change it, so the time goes elsewhere."""
    c = [n for _, n in Counter(vote_key(x) for x in answers if x).most_common(2)] + [0, 0]
    return c[0] - c[1] >= lead


class VLLM:
    name = "vllm"

    def __init__(self, path):
        from vllm import LLM
        from transformers import AutoTokenizer
        self.tok = AutoTokenizer.from_pretrained(path)
        self.llm = LLM(model=path, dtype="float16", max_model_len=3072, gpu_memory_utilization=0.88, seed=0)

    def run(self, prompts, temperature, seed, deadline):
        from vllm import SamplingParams
        sp = SamplingParams(temperature=temperature, top_p=1.0 if temperature == 0 else 0.95, max_tokens=MAX_NEW, seed=seed)
        # vLLM stops with an error on a prompt that is longer than its window; such a puzzle is left out instead.
        fits = [i for i, p in enumerate(prompts) if len(self.tok(p, add_special_tokens=False)["input_ids"]) <= 3000]
        out = [None] * len(prompts)
        for b in range(0, len(fits), 512):
            if time.time() > deadline:
                break
            idx = fits[b:b + 512]
            for i, r in zip(idx, self.llm.generate([prompts[i] for i in idx], sp, use_tqdm=False)):
                out[i] = (r.outputs[0].text, len(r.outputs[0].token_ids))
        return out


class HF:
    name = "transformers"

    def __init__(self, path):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch = torch
        self.dev = "cuda" if torch.cuda.is_available() else "cpu"
        self.tok = AutoTokenizer.from_pretrained(path, padding_side="left")
        self.tok.pad_token = self.tok.pad_token or self.tok.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.float16 if self.dev == "cuda" else torch.float32).to(self.dev).eval()
        self.bs = 48

    def _stop(self, plen):
        """Stop a sequence that repeats one long line four times (idea from the starter kit)."""
        from transformers import StoppingCriteria, StoppingCriteriaList
        tok, torch = self.tok, self.torch

        class Loop(StoppingCriteria):
            def __call__(self, ids, scores, **kw):
                n = ids.shape[1] - plen
                done = torch.zeros(ids.shape[0], dtype=torch.bool, device=ids.device)
                if n >= 128 and n % 32 == 0:
                    for i, t in enumerate(tok.batch_decode(ids[:, plen:], skip_special_tokens=True)):
                        c = Counter(l for l in t.splitlines()[:-1] if len(l) > 20)
                        done[i] = bool(c) and max(c.values()) >= 4
                return done
        return StoppingCriteriaList([Loop()])

    def run(self, prompts, temperature, seed, deadline):
        torch = self.torch
        torch.manual_seed(seed)
        enc = [self.tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
        order = sorted(range(len(enc)), key=lambda i: len(enc[i]))
        out, b = [None] * len(prompts), 0
        kw = dict(do_sample=False) if temperature == 0 else dict(do_sample=True, temperature=temperature, top_p=0.95, top_k=0)
        while b < len(order) and time.time() < deadline:
            idx = order[b:b + self.bs]
            x = self.tok.pad({"input_ids": [enc[i] for i in idx]}, return_tensors="pt").to(self.dev)
            try:
                with torch.no_grad():
                    g = self.model.generate(**x, max_new_tokens=MAX_NEW, pad_token_id=self.tok.pad_token_id,
                                            stopping_criteria=self._stop(x["input_ids"].shape[1]), **kw)
            except torch.cuda.OutOfMemoryError:
                torch.cuda.empty_cache()
                if self.bs == 1:
                    raise
                self.bs //= 2
                continue
            g = g[:, x["input_ids"].shape[1]:]
            for i, s in zip(idx, g):
                out[i] = (self.tok.decode(s, skip_special_tokens=True), int((s != self.tok.pad_token_id).sum()))
            b += len(idx)
        return out


def weight_files(root):
    return sorted(glob.glob(os.path.join(root, "**", "*.safetensors"), recursive=True))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 24):
            h.update(chunk)
    return h.hexdigest()


def count_params(root):
    """Read the tensor shapes from the file headers; tied embeddings are stored, and counted, once."""
    tied = json.load(open(os.path.join(root, "config.json"))).get("tie_word_embeddings")
    n = 0
    for p in weight_files(root):
        with open(p, "rb") as f:
            head = json.loads(f.read(struct.unpack("<Q", f.read(8))[0]))
        for k, v in head.items():
            if k != "__metadata__" and not (tied and k == "lm_head.weight"):
                size = 1
                for d in v["shape"]:
                    size *= d
                n += size
    return n


def write(out_dir, rows, rounds, info):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "predictions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "answer"])
        for i, r in enumerate(rows):
            w.writerow([r["id"], vote([extract(g[i][0]) for g in rounds if g[i]])])
    with open(os.path.join(out_dir, "generations.jsonl"), "w", encoding="utf-8") as f:
        for i, r in enumerate(rows):
            for s, g in enumerate(rounds):
                if g[i]:
                    f.write(json.dumps({"id": r["id"], "sample": s, "n_tokens": g[i][1], "text": g[i][0]}, ensure_ascii=False) + "\n")
    json.dump(info, open(os.path.join(out_dir, "run_info.json"), "w"), indent=1)


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--weights-dir", required=True)
    ap.add_argument("--votes", type=int, default=12, help="most samples per puzzle; 1 = greedy only")
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--budget-min", type=float, default=95, help="no new round starts if it would end after this")
    ap.add_argument("--engine", choices=["auto", "vllm", "hf"], default="auto")
    a = ap.parse_args()
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    base = os.path.join(a.weights_dir, "base")
    rows = [json.loads(l) for l in open(a.input, encoding="utf-8-sig") if l.strip()]
    params = count_params(base)
    assert params <= 2_000_000_000, f"{params:,} parameters: over the limit"
    engine = None
    if a.engine != "hf":
        try:
            engine = VLLM(base)
        except Exception as e:
            if a.engine == "vllm":
                raise
            print(f"vLLM not usable ({type(e).__name__}: {e}); using transformers", flush=True)
    engine = engine or HF(base)
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(base)
    prompts = [chat(tok, r["question"]) for r in rows]
    info = {"n_params": params, "base_model": "base", "adapter": None, "engine": engine.name, "n_puzzles": len(rows),
            "weight_sha256": {os.path.relpath(p, a.weights_dir): sha256(p) for p in weight_files(base)},
            "temperature": a.temperature, "python": platform.python_version()}
    rounds, rate, active = [], 0, list(range(len(rows)))
    for k in range(a.votes):
        used = time.time() - t0
        if k and used + 1.15 * rate * len(active) + 30 > a.budget_min * 60:
            print("time budget reached, no further round", flush=True)
            break
        ts = time.time()
        try:
            part = engine.run([prompts[i] for i in active], 0.0 if k == 0 else a.temperature, k, deadline=t0 + 105 * 60)
        except Exception as e:
            if not rounds:
                raise
            print(f"round {k} failed ({type(e).__name__}: {e}); keeping the results of the earlier rounds", flush=True)
            break
        got = [None] * len(rows)
        for i, g in zip(active, part):
            got[i] = g
        rounds.append(got)
        rate = max(rate, (time.time() - ts) / len(active))
        info.update(rounds=len(rounds), wall_seconds=round(time.time() - t0, 1),
                    n_answered=sum(any(g[i] for g in rounds) for i in range(len(rows))),
                    mean_generated_tokens=sum(x[1] for g in rounds for x in g if x) / max(1, len(rows)))
        write(a.output_dir, rows, rounds, info)  # results are safe after every round
        print(f"round {k}: {len(active)} puzzles, {time.time() - ts:.0f}s, {info['mean_generated_tokens']:.0f} tokens per puzzle so far", flush=True)
        active = [i for i in active if not settled([extract(g[i][0]) for g in rounds if g[i]])]
        if not active:
            break
    print(f"{len(rows)} puzzles, {params:,} parameters, {time.time() - t0:.0f}s, engine {engine.name}")


if __name__ == "__main__":
    main()
