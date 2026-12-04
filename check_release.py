#!/usr/bin/env python3
"""Pre-publication gate. Run from the release tree. Exit 0 only if every check passes. Never prints secret values."""
import os, re, subprocess, sys, json
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
fails = []
def run(name, cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(("PASS " if r.returncode == 0 else "FAIL ") + name)
    if r.returncode: fails.append(name); print(r.stdout[-1500:], r.stderr[-1500:])
run("verify_claims", [sys.executable, "verify_claims.py"])
run("verify_items", [sys.executable, "verify_items.py"])
run("pytest (incl. scores reproduce from saved preds)", [sys.executable, "-m", "pytest", "-q", "tests/"])
SECRET_PATTERNS = [r"sk-[A-Za-z0-9_\-]{20,}", r"hf_[A-Za-z0-9]{30,}", r"gh[pousr]_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{20,}",
                   r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"OPENAI_API_KEY\s*=\s*\S+", r"HF_TOKEN\s*=\s*\S+"]
BANNED = ["kf_000", "kf_001", "kf_002", "kf_003", "_retired_banned_names", "robolang"]
BANNED_DATA = ["stackexchange", "stack exchange", "cc by-sa", "cc-by-sa"]  # applied to data files only (docs state the exclusion)
live = []
for cmd in (["gh", "auth", "token"],):
    try:
        t = subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
        if t: live.append(t)
    except Exception: pass
try:
    from huggingface_hub import get_token
    t = get_token()
    if t: live.append(t)
except Exception: pass
hits_s, hits_b = [], []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in (".git", "__pycache__", ".pytest_cache")]
    for f in fn:
        p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
        if rel == "check_release.py": continue
        try: txt = open(p, encoding="utf-8", errors="ignore").read()
        except Exception: continue
        if any(re.search(pt, txt) for pt in SECRET_PATTERNS) or any(tok in txt for tok in live): hits_s.append(rel)
        low = txt.lower()
        if any(b in low for b in BANNED): hits_b.append(rel)
        if rel.endswith(".jsonl") and any(b in low for b in BANNED_DATA): hits_b.append(rel)
print(("PASS " if not hits_s else "FAIL ") + f"secret scan ({len(live)} live tokens compared, values not printed)"); 
if hits_s: fails.append("secrets"); print("  files:", hits_s)
print(("PASS " if not hits_b else "FAIL ") + "banned-content scan (RoboLang kf_000-kf_003, _retired_banned_names, CC BY-SA/StackExchange)")
if hits_b: fails.append("banned"); print("  files:", hits_b)
lic = {json.loads(l)["license"] for l in open("items.jsonl")}
ok = lic <= {"MIT", "Apache-2.0", "CC-BY-4.0"} and all(os.path.exists(f"LICENSES/{f}") for f in ["CC-BY-4.0.txt", "MIT-openai-prm800k.txt", "MIT-hendrycks-math.txt", "Apache-2.0-openai-math.txt"]) and os.path.exists("LICENSE")
print(("PASS " if ok else "FAIL ") + f"licences clean {sorted(lic)} + licence texts present")
if not ok: fails.append("licences")
print("ALL CHECKS PASSED" if not fails else f"FAILED: {fails}")
sys.exit(1 if fails else 0)
