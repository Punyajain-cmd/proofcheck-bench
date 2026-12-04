#!/usr/bin/env python3
"""ProofCheck-Bench v1 scorer (copied from v0; changes marked "v1:").
usage: score.py --items items.jsonl --preds preds.jsonl [--out scores.json] [--allow-missing]
preds.jsonl rows: {"id": ..., "verdict": "correct"|"flawed", "first_error_step": int|null}
(unparseable rows may use verdict null/"unparsed").
Metrics (all with 95% Wilson CIs):
  detection_accuracy   verdict == label, over all items (unparsed = wrong)
  flaw_recall          verdict=="flawed" over flawed items
  false_alarm_rate     verdict=="flawed" over correct items (unparsed NOT counted as a false alarm)
  first_error_step_acc_strict       verdict flawed AND step == gold, over all flawed items
  first_error_step_acc_conditional  step == gold, over flawed items the model flagged as flawed
  pair_accuracy        both items of a pair judged correctly (paired design)
  by_error_type        strict step accuracy + recall per error type (n=2 each: descriptive only)
"""
import argparse, json, math, sys, collections

def wilson(k, n, z=1.959964):
    if n == 0: return None
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return [round(max(0.0, c-h), 4), round(min(1.0, c+h), 4)]

def rate(k, n):
    return {"k": k, "n": n, "rate": (round(k/n, 4) if n else None), "wilson95": wilson(k, n)}

def norm_verdict(v):
    if isinstance(v, str):
        v = v.strip().lower()
        if v in ("correct", "flawed"): return v
    return None

def score(items, preds, allow_missing=False):
    P = {}
    for r in preds:
        P[r["id"]] = r
    missing = [it["id"] for it in items if it["id"] not in P]
    if missing and not allow_missing:
        raise SystemExit(f"missing predictions for {len(missing)} ids: {missing[:5]}...")
    extra = [k for k in P if k not in {it['id'] for it in items}]
    if extra: raise SystemExit(f"predictions for unknown ids: {extra[:5]}")
    det = flaw_hit = fa = step_strict = step_flagged_ok = flagged = unparsed = 0
    n_flawed = n_correct = 0
    by_type = collections.defaultdict(lambda: {"n": 0, "flagged": 0, "step_ok": 0})
    pair = collections.defaultdict(list)
    tier = collections.defaultdict(lambda: {"n": 0, "n_flawed": 0, "n_correct": 0, "det": 0, "flagged": 0, "fa": 0, "step_ok": 0})  # v1: per-tier
    for it in items:
        p = P.get(it["id"])
        v = norm_verdict(p.get("verdict")) if p else None
        if v is None: unparsed += 1
        ok = (v == it["label"])
        det += ok
        if it.get("pair_id") is not None: pair[it["pair_id"]].append(ok)   # v1: pairs optional
        T = tier[it.get("tier", "all")]; T["n"] += 1; T["det"] += ok
        if it["label"] == "flawed":
            n_flawed += 1; T["n_flawed"] += 1
            t = by_type[str(it["error_type"])]; t["n"] += 1
            if v == "flawed":
                flagged += 1; t["flagged"] += 1; T["flagged"] += 1
                s = p.get("first_error_step")
                if isinstance(s, str) and s.strip().isdigit(): s = int(s)
                if s == it["first_error_step"]:
                    step_strict += 1; t["step_ok"] += 1; T["step_ok"] += 1
        else:
            n_correct += 1; T["n_correct"] += 1
            if v == "flawed": fa += 1; T["fa"] += 1
    n = len(items)
    pairs_ok = sum(1 for v in pair.values() if len(v) == 2 and all(v))
    out = {
        "n_items": n, "n_flawed": n_flawed, "n_correct": n_correct, "n_unparsed_or_missing": unparsed,
        "detection_accuracy": rate(det, n),
        "flaw_recall": rate(flagged, n_flawed),
        "false_alarm_rate": rate(fa, n_correct),
        "first_error_step_acc_strict": rate(step_strict, n_flawed),
        "first_error_step_acc_conditional": rate(step_strict, flagged),
        "pair_accuracy": (rate(pairs_ok, len(pair)) if pair else None),
        "by_tier": {k: {"n": v["n"], "n_flawed": v["n_flawed"], "n_correct": v["n_correct"],
                        "detection_accuracy": rate(v["det"], v["n"]),
                        "flaw_recall": rate(v["flagged"], v["n_flawed"]),
                        "false_alarm_rate": rate(v["fa"], v["n_correct"]),
                        "first_error_step_acc_strict": rate(v["step_ok"], v["n_flawed"])} for k, v in sorted(tier.items())},
        "by_error_type": {k: {"n": v["n"], "flagged": v["flagged"], "step_correct": v["step_ok"]} for k, v in sorted(by_type.items())},
    }
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", default="items.jsonl"); ap.add_argument("--preds", required=True)
    ap.add_argument("--out"); ap.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args()
    items = [json.loads(l) for l in open(a.items) if l.strip()]
    preds = [json.loads(l) for l in open(a.preds) if l.strip()]
    res = score(items, preds, a.allow_missing)
    print(json.dumps(res, indent=2))
    if a.out: json.dump(res, open(a.out, "w"), indent=2)

if __name__ == "__main__":
    main()
