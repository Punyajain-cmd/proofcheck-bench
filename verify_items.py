#!/usr/bin/env python3
"""Re-checks items.jsonl against the raw upstream files in src/ (schema, label conversion, holdout exclusion, text identity)."""
import json, re, sys, collections
norm = lambda s: re.sub(r"\s+", " ", s.strip())
R = [json.loads(l) for l in open("items.jsonl")]
import hashlib as _h, os as _os
_hh = lambda t: _h.sha256(norm(t).encode()).hexdigest()
if _os.path.exists("src/prm_data/test.jsonl"):
    hold = {_hh(json.loads(l)["problem"]) for l in open("src/prm_data/test.jsonl")}
else:  # release tree: hashed holdout list
    hold = {x.strip() for x in open("data_sources/math500_holdout_problem_sha256.txt") if x.strip() and not x.startswith("#")}
assert len(hold) == 500
ok = collections.Counter(); bad = []
def chk(name, cond, it=None):
    ok[name] += bool(cond)
    if not cond: bad.append((name, it["id"] if it else None))
import hashlib, os
v0 = {norm(json.loads(l)["proof_text"]): json.loads(l) for l in open("v0/items.jsonl")} if os.path.exists("v0/items.jsonl") else None
prm_needed = {}
for it in R:
    chk("schema", all(k in it for k in ["id","theorem","proof_steps","proof_text","label","first_error_step","source","tier"]), it)
    chk("label/step consistency", (it["label"] == "flawed") == (it["first_error_step"] is not None), it)
    if it["first_error_step"] is not None: chk("step in range", 1 <= it["first_error_step"] <= len(it["proof_steps"]), it)
    chk("proof_text matches steps", it["proof_text"] == "\n".join(f"Step {i+1}: {s}" for i, s in enumerate(it["proof_steps"])), it)
    chk("not in MATH-500 holdout", _hh(it["theorem"]) not in hold, it)
    chk("licence recorded", bool(it["source"].get("license")), it)
    chk("licence whitelisted (no CC BY-SA)", it["license"] in ("MIT", "Apache-2.0", "CC-BY-4.0"), it)
    chk("no ProcessBench / StackExchange rows", it["tier"] in ("A_prm800k", "C_openai_math_official", "V0_synthetic_injected") and "stackexchange" not in json.dumps(it).lower(), it)
    chk("item_sha256 recomputes", it["item_sha256"] == hashlib.sha256(json.dumps({k: v for k, v in it.items() if k != "item_sha256"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest(), it)
    chk("upstream sha recorded", bool(it["source"].get("upstream_sha256") or it["source"].get("upstream_record_sha256")), it)
    if it["tier"] == "V0_synthetic_injected" and v0 is not None:
        u = v0.get(norm(it["proof_text"]))
        chk("V0 item identical to v0 file", u is not None and u["label"] == it["label"] and u["first_error_step"] == it["first_error_step"] and u["theorem"] == it["theorem"], it)
    if it["tier"] == "A_prm800k": prm_needed[norm(it["theorem"])] = it
if "--skip-prm" not in sys.argv and os.path.exists("src/prm_data/phase2_train.jsonl"):
    for l in open("src/prm_data/phase2_train.jsonl"):
        if not prm_needed: break
        r = json.loads(l); p = norm(r["question"]["problem"])
        if p in prm_needed and r["label"]["finish_reason"] in ("found_error", "solution"):
            it = prm_needed[p]
            if it["source"]["upstream_labeler"] != r["labeler"] or it["source"]["upstream_timestamp"] != r["timestamp"]: continue
            steps = r["question"]["pre_generated_steps"]; st = r["label"]["steps"]
            chk("PRM steps identical", steps == it["proof_steps"], it)
            if r["label"]["finish_reason"] == "found_error":
                chk("PRM earliest -1 = last labelled step", len(st) == it["first_error_step"] and st[-1]["completions"][0]["rating"] == -1 and all(s["completions"][0]["rating"] != -1 for s in st[:-1]), it)
            else:
                chk("PRM correct: no -1", all(s["completions"][0]["rating"] != -1 for s in st) and it["first_error_step"] is None, it)
            del prm_needed[p]
    chk("all PRM items located upstream", not prm_needed)
for k, v in ok.items(): print(f"{k}: {v}")
print("FAILURES:", bad if bad else "none")
sys.exit(1 if bad else 0)
