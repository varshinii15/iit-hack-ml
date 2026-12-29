"""LoRA fine-tuning on one or two GPUs, with the logs the rules require.

    torchrun --nproc_per_node 2 train.py --model <base folder> --train data/train_voices.jsonl --out runs/voices

Loss is computed on the solution only. The log files follow the starter kit's train_sft.py."""
import argparse
import glob
import json
import os
import platform
import random
import sys
import time

import torch
import transformers
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments

from solve import chat, sha256


class InOrder(Trainer):
    """Batches are prepared beforehand (similar lengths together), so keep their order."""

    def _get_train_sampler(self, *a, **k):
        return torch.utils.data.SequentialSampler(self.train_dataset)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--train", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=1.5e-4)
    ap.add_argument("--rank", type=int, default=32)
    ap.add_argument("--bs", type=int, default=2, help="per GPU")
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--max-len", type=int, default=1792)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    t0, world, rank = time.time(), int(os.environ.get("WORLD_SIZE", 1)), int(os.environ.get("LOCAL_RANK", 0))
    gpu = torch.cuda.is_available()
    transformers.set_seed(a.seed)
    os.makedirs(a.out, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(a.model)
    tok.pad_token = tok.pad_token or tok.eos_token

    rows = [json.loads(l) for l in open(a.train, encoding="utf-8")]
    rows = rows[:a.limit] if a.limit else rows
    enc = []
    for r in rows:
        p = tok(chat(tok, r["question"]), add_special_tokens=False)["input_ids"]
        s = tok(r["solution"] + tok.eos_token, add_special_tokens=False)["input_ids"]
        if len(p) + len(s) <= a.max_len:  # never train on a solution that is cut off before its answer
            enc.append({"input_ids": p + s, "labels": [-100] * len(p) + s})
    dropped = len(rows) - len(enc)
    step, order, rng = a.bs * world, [], random.Random(a.seed)
    for _ in range(a.epochs):  # shuffle, sort inside large blocks, shuffle the batches
        ids = list(range(len(enc)))
        rng.shuffle(ids)
        batches = []
        for i in range(0, len(ids), step * 50):
            block = sorted(ids[i:i + step * 50], key=lambda j: len(enc[j]["input_ids"]))
            batches += [block[j:j + step] for j in range(0, len(block), step)]
        batches = [b for b in batches if len(b) == step]
        rng.shuffle(batches)
        order += [j for b in batches for j in b]
    data = [enc[j] for j in order]
    if rank == 0:
        print(f"{len(enc)} examples, {dropped} too long, {sum(len(e['input_ids']) for e in enc) / len(enc):.0f} tokens on average", flush=True)

    def collate(b):
        m = max(len(x["input_ids"]) for x in b)
        pad = lambda v, fill: torch.tensor([x + [fill] * (m - len(x)) for x in v])
        return {"input_ids": pad([x["input_ids"] for x in b], tok.pad_token_id), "labels": pad([x["labels"] for x in b], -100),
                "attention_mask": pad([[1] * len(x["input_ids"]) for x in b], 0)}

    model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.float16 if gpu else torch.float32, device_map={"": rank} if gpu else None)
    model.config.use_cache = False
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.0, task_type="CAUSAL_LM",
                                             target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    for p in model.parameters():
        if p.requires_grad:
            p.data = p.data.float()  # the T4 has no bf16; keep the trained weights in fp32
    steps = len(data) // (step * a.accum)
    args = TrainingArguments(output_dir=f"{a.out}/ckpt", per_device_train_batch_size=a.bs, gradient_accumulation_steps=a.accum,
                             learning_rate=a.lr, num_train_epochs=1, lr_scheduler_type="cosine", warmup_steps=max(1, steps // 30),
                             logging_steps=10, save_strategy="steps", save_steps=250, save_total_limit=1, fp16=gpu, use_cpu=not gpu,
                             gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False},
                             ddp_find_unused_parameters=False if world > 1 else None, report_to=[], remove_unused_columns=False, seed=a.seed)
    tr = InOrder(model=model, args=args, train_dataset=data, data_collator=collate)
    last = sorted(glob.glob(f"{a.out}/ckpt/checkpoint-*"), key=lambda p: int(p.rsplit("-", 1)[1]))
    res = tr.train(resume_from_checkpoint=last[-1] if last else None)
    if not tr.is_world_process_zero():
        return
    tr.model.save_pretrained(f"{a.out}/adapter")
    os.makedirs(f"{a.out}/logs", exist_ok=True)
    save = lambda name, x: json.dump(x, open(f"{a.out}/logs/{name}", "w"), indent=1, default=str)
    save("train_config.json", {"command": " ".join(sys.argv), "args": vars(a), "trainer_args": args.to_dict(), "train_file_sha256": sha256(a.train),
                               "versions": {"python": platform.python_version(), "torch": torch.__version__, "transformers": transformers.__version__, "peft": __import__("peft").__version__}})
    with open(f"{a.out}/logs/log_history.jsonl", "w") as f:
        f.writelines(json.dumps(x) + "\n" for x in tr.state.log_history)
    wall = time.time() - t0
    save("run_summary.json", {"gpus": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())], "processes": world, "wall_seconds": round(wall),
                              "gpu_hours": round(wall / 3600 * world, 3), "steps": tr.state.global_step, "train_loss": res.training_loss, "examples": len(enc), "dropped_too_long": dropped,
                              "adapter_sha256": sha256(f"{a.out}/adapter/adapter_model.safetensors")})
    print(f"done in {wall / 60:.0f} min, loss {res.training_loss:.4f}")


if __name__ == "__main__":
    main()
