#!/usr/bin/env python3
"""Zero-shot Qwen2.5-1.5B-Instruct on CPU, greedy decoding. Local only; nothing leaves the box."""
import json, os, sys, time, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from prompt import SYSTEM, build_prompt, parse
MP = os.environ.get("QWEN_PATH", "/workspace/models/Qwen2.5-1.5B-Instruct")  # local copy of Qwen/Qwen2.5-1.5B-Instruct
tok = AutoTokenizer.from_pretrained(MP)
model = AutoModelForCausalLM.from_pretrained(MP, torch_dtype=torch.bfloat16); model.eval()
torch.set_num_threads(6)
items = [json.loads(l) for l in open("items.jsonl")]
import os
TAG=os.environ.get("RUN_TAG","run1")
PF=f"preds/qwen2.5-1.5b-instruct_zeroshot_{TAG}.partial.jsonl"; RF=f"baselines/qwen2.5-1.5b-instruct_raw_{TAG}.partial.jsonl"
out, raw = [], []
done=set()
if os.path.exists(PF):
    out=[json.loads(l) for l in open(PF)]; raw=[json.loads(l) for l in open(RF)]; done={r["id"] for r in out}
for it in items:
    if it["id"] in done: continue
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": build_prompt(it)}]
    ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt")
    if not hasattr(ids, "shape"): ids = ids["input_ids"]
    t = time.time()
    with torch.no_grad():
        g = model.generate(ids, max_new_tokens=40, do_sample=False)
    txt = tok.decode(g[0, ids.shape[1]:], skip_special_tokens=True)
    v, s = parse(txt)
    out.append({"id": it["id"], "verdict": v, "first_error_step": s})
    raw.append({"id": it["id"], "raw": txt})
    open(PF,"a").write(json.dumps(out[-1])+"\n"); open(RF,"a").write(json.dumps(raw[-1])+"\n")
    print(it["id"], v, s, f"{time.time()-t:.1f}s", flush=True)
with open(f"preds/qwen2.5-1.5b-instruct_zeroshot_{TAG}.jsonl", "w") as f:
    for r in out: f.write(json.dumps(r) + "\n")
with open(f"baselines/qwen2.5-1.5b-instruct_raw_{TAG}.jsonl", "w") as f:
    for r in raw: f.write(json.dumps(r) + "\n")
