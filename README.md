# ProofCheck-Bench

Can a model find the **first wrong step** in a math solution or proof that another AI wrote? ProofCheck-Bench v1 has 42 items (20 correct, 22 flawed) in three tiers:

| Tier | n | Errors | Ground truth | Licence |
|---|---|---|---|---|
| PRM800K | 20 (10 correct / 10 flawed) | real model errors on MATH problems | human step ratings (earliest −1) | MIT |
| openai/math official | 2 flawed | real errors in AI-written research manuscripts | OpenAI withdrawal / correction notices | Apache-2.0 |
| v0 synthetic | 20 (10 / 10) | flaws injected into proofs of mathlib4-anchored theorems | by construction, with numeric facts machine-checked | CC-BY-4.0 |

The protocol follows ProcessBench (Zheng et al., ACL 2025), but **this repo contains no ProcessBench data**. No item comes from the MATH-500 holdout.

- Data: `items.jsonl`, one JSON object per line. Each row has a `license`, a `source` with commit and sha256, and an `item_sha256`.
- Dataset on Hugging Face: https://huggingface.co/datasets/punyajain/proofcheck-bench

## Quick start
```bash
pip install pytest
python3 verify_claims.py && python3 verify_items.py && python3 -m pytest -q tests/
python3 score.py --items items.jsonl --preds preds/qwen2.5-1.5b-instruct_zeroshot_run1.jsonl
```
Predictions format: `{"id": "pcb1_001", "verdict": "correct"|"flawed", "first_error_step": 3}`. The scorer reports detection accuracy, flaw recall, false-alarm rate, strict and conditional first-error-step accuracy, and per-tier results, all with Wilson 95% CIs.

## Baseline (Qwen2.5-1.5B-Instruct, zero-shot, 3 CPU runs)
Detection accuracy is 24/42, 23/42 and 23/42 across the three runs. Strict first-error step accuracy is 6/22, 6/22 and 5/22. The false-alarm rate is 15/20, 15/20 and 17/20.

For comparison, "always flawed, step 2" scores 22/42 detection and 9/22 step. In short, the baseline shows no skill beyond simple priors. Details are in `REPORT.md`.

## Files
- `SPEC.md`, `REPORT.md`, `DATASET_CARD.md`
- `build_v1.py`, `v0/`: builders
- `verify_claims.py`, `verify_items.py`, `tests/`, `check_release.py`: checks
- `score.py`, `prompt.py`, `rescore_all.sh`: scoring
- `run_baseline_qwen.py`, `run_qwen.sh`: baseline runner
- `preds/`, `baselines/`: saved predictions, raw outputs, logs and scores
- `data_sources/`: sha256 list of the MATH-500 holdout problems, used for the exclusion check
- `LICENSE` (code, Apache-2.0) and `LICENSES/` (data licences)

## Licences
- Code is Apache-2.0.
- Data licences are set per row:
  - items we wrote: CC-BY-4.0;
  - PRM800K-derived items: MIT (© 2023 OpenAI; the problems come from MATH, MIT, © 2021 Dan Hendrycks);
  - openai/math excerpts: Apache-2.0 (© OpenAI, verbatim excerpts with light LaTeX-macro normalisation).

## Citation
If you use this, please also cite PRM800K (Lightman et al., 2023), MATH (Hendrycks et al., 2021), ProcessBench (Zheng et al., 2025, protocol) and openai/math.

Maintainer: Punya Malaiya Jain (GitHub Punyajain-cmd, HF punyajain). Built with the help of an AI evals agent.
