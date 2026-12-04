---
pretty_name: ProofCheck-Bench
license: other
license_name: mixed-per-row
license_details: "Per-row `license` field: CC-BY-4.0 (items written by the maintainers), MIT (derived from openai/prm800k; problems from MATH, MIT), Apache-2.0 (verbatim excerpts from openai/math). Full texts in LICENSES/."
language:
- en
size_categories:
- n<1K
task_categories:
- text-classification
tags:
- math
- process-supervision
- error-detection
- proof-checking
- evaluation
configs:
- config_name: default
  data_files:
  - split: test
    path: items.jsonl
---

# ProofCheck-Bench (v1)

**Task.** Each item gives a problem or theorem and a numbered solution or proof. Decide whether it is correct. If it is not, give the **first wrong step** (1-indexed). This is an evaluation set only: 42 items (20 correct, 22 flawed), with one `test` split.

| Tier (`tier`) | n | Errors | Ground truth | `license` |
|---|---|---|---|---|
| `A_prm800k` | 20 (10 correct / 10 flawed) | real model errors on MATH problems | human PRM800K step ratings (earliest step rated −1) | MIT |
| `C_openai_math_official` | 2 flawed | real errors in AI-written research manuscripts | OpenAI's withdrawal notice / correction note | Apache-2.0 |
| `V0_synthetic_injected` | 20 (10 / 10, paired) | flaws injected on purpose into proofs of mathlib4-anchored theorems | by construction, with numeric facts machine-checked | CC-BY-4.0 |

## Fields
- `id`, `tier`, `pair_id`, `domain`
- `theorem` (problem or statement), `proof_steps`, `proof_text`
- `label` (`correct` or `flawed`), `first_error_step`
- `error_type` (v0 taxonomy; `unannotated` for PRM800K), `error_type_note`, `error_explanation`, `ground_truth_note`
- `source` (dataset, commit or revision, file, upstream sha256, labeler metadata, licence)
- `license`, `item_sha256`

## Provenance and licences
- **PRM800K** (openai/prm800k @ `7ecc7947`, `phase2_train.jsonl`, sha256 `1110237feeb51d1bc200cb37b8f965cfdc1036eac7d506094049366fe7dc1089`), MIT © 2023 OpenAI. The problems are from MATH, MIT © 2021 Dan Hendrycks. No problem from the MATH-500 holdout (`math_splits/test.jsonl`) is included.
- **openai/math** (head `3344da59991ed94f9ba711217b29c1d760badfa6`; pre-withdrawal text at `adc7f1241b42e322a6451854ab7e4b4c146bf78a`), Apache-2.0. Two verbatim excerpts, with light LaTeX-macro normalisation:
  - (1) the Weil-classes manuscript, withdrawn 6 Oct 2026 for a sign error at eq. 3.6;
  - (2) "Taming implies compatibility", 23 Sep version, Corollary 1.2, whose cone-equality claim was officially corrected.

  Step segmentation is ours, and item (2) has only a claim-level official location.
- **v0 items**: written by the maintainers with an AI agent, CC-BY-4.0. The statement anchors are mathlib4 declarations (Apache-2.0) at commit `4631dfb8`.
- **Not included:** any ProcessBench data (we use only its earliest-error protocol), StackExchange or other CC BY-SA content, and the MATH-500 holdout.

## Baseline
Qwen2.5-1.5B-Instruct, zero-shot, on CPU, over three runs:

| Metric | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Detection | 24/42 | 23/42 | 23/42 |
| Strict first-error step | 6/22 | 6/22 | 5/22 |
| False alarms | 15/20 | 15/20 | 17/20 |

For comparison, "always flawed, step 2" scores 9/22 on the step metric. See REPORT.md in https://github.com/Punyajain-cmd/proofcheck-bench.

## Limitations
- The set is small (n=42), so the CIs are wide.
- Human labels are noisy.
- PRM800K problems come from MATH *train*, so there is a contamination risk.
- The research tier has n=2.
- The v0 flaws are synthetic.

## Citation
Please cite PRM800K (Lightman et al., 2023, "Let's Verify Step by Step"), MATH (Hendrycks et al., 2021), ProcessBench (Zheng et al., 2025), and openai/math together with this dataset.
