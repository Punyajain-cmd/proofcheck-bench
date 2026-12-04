"""Run: python3 -m pytest -q tests/   (from the repo root)"""
import json, os, subprocess, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from score import wilson, score
from prompt import parse

ITEMS = [json.loads(l) for l in open(os.path.join(ROOT, "items.jsonl"))]

def test_wilson_known_values():
    assert wilson(10, 20) == [0.2993, 0.7007]
    assert wilson(0, 10) == [0.0, 0.2775]
    assert wilson(10, 10) == [0.7225, 1.0]
    assert wilson(0, 0) is None

def test_oracle_is_perfect():
    preds = [{"id": it["id"], "verdict": it["label"], "first_error_step": it["first_error_step"]} for it in ITEMS]
    r = score(ITEMS, preds)
    assert r["detection_accuracy"]["k"] == len(ITEMS)
    assert r["false_alarm_rate"]["k"] == 0
    assert r["first_error_step_acc_strict"]["k"] == r["n_flawed"]

def test_unparsed_is_wrong_but_not_false_alarm():
    preds = [{"id": it["id"], "verdict": None, "first_error_step": None} for it in ITEMS]
    r = score(ITEMS, preds)
    assert r["detection_accuracy"]["k"] == 0 and r["false_alarm_rate"]["k"] == 0
    assert r["n_unparsed_or_missing"] == len(ITEMS)

def test_parse():
    assert parse('{"verdict": "flawed", "first_error_step": 3}') == ("flawed", 3)
    assert parse('blah {"verdict": "Correct", "first_error_step": null}') == ("correct", None)
    assert parse("no json") == (None, None)

def test_items_schema_and_balance():
    assert len(ITEMS) == 42
    assert sum(i["label"] == "flawed" for i in ITEMS) == 22
    assert all(i["license"] in ("MIT", "Apache-2.0", "CC-BY-4.0") for i in ITEMS)
    for i in ITEMS:
        if i["label"] == "flawed":
            assert 1 <= i["first_error_step"] <= len(i["proof_steps"])
        else:
            assert i["first_error_step"] is None

def test_claim_checks_pass():
    assert subprocess.run([sys.executable, "verify_claims.py"], cwd=ROOT, capture_output=True).returncode == 0

def test_saved_scores_reproduce():
    for f in os.listdir(os.path.join(ROOT, "preds")):
        name = f[:-6]
        preds = [json.loads(l) for l in open(os.path.join(ROOT, "preds", f))]
        saved = json.load(open(os.path.join(ROOT, "baselines", f"score_{name}.json")))
        assert score(ITEMS, preds) == saved, name
