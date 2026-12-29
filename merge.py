"""Merge the adapter into the base model with a strength dial.

    python merge.py --model <base folder> --adapter runs/voices/adapter --strength 0.7 --out weights

merged = base + strength x (what training changed). 1.0 is the usual merge, 0 is the untouched base model."""
import argparse
import json
import os

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from solve import count_params, sha256, weight_files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--logs", help="also record the final hashes in this logs folder")
    a = ap.parse_args()
    m = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.float32, device_map={"": "cuda:0" if torch.cuda.is_available() else "cpu"}), a.adapter)
    k = 0
    for mod in m.modules():
        if isinstance(getattr(mod, "scaling", None), dict) and "default" in mod.scaling:
            mod.scaling["default"] *= a.strength
            k += 1
    assert k, "no LoRA layers found"
    m = m.merge_and_unload().to(torch.float16)
    m.config.use_cache = True
    out = os.path.join(a.out, "base")
    m.save_pretrained(out)
    AutoTokenizer.from_pretrained(a.model).save_pretrained(out)
    info = {"strength": a.strength, "n_params": count_params(out), "final_weight_sha256": {os.path.relpath(p, a.out): sha256(p) for p in weight_files(out)}}
    if a.logs:
        json.dump(info, open(os.path.join(a.logs, "final_weights.json"), "w"), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
