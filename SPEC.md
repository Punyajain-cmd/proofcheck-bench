# ProofCheck-Bench v1: specification

Built 3–5 Dec 2026 (IST) by the AI Evals Agent for Punya Malaiya Jain. v1 = v0 (20 synthetic items) + 22 items with **real** model errors.

## Task
Each item gives a problem or theorem and a numbered solution or proof. The model outputs
`{"verdict": "correct"|"flawed", "first_error_step": <1-indexed int>|null}`. The prompt is in `prompt.py` (zero-shot, JSON only). This is the earliest-error protocol of ProcessBench (Zheng et al., ACL 2025, arXiv:2412.06559). **We reuse the protocol idea only. No ProcessBench data is included** (see Licences).

## Composition (42 items: 20 correct, 22 flawed)
| Tier | n | correct / flawed | Ground truth | Licence of item text |
|---|---|---|---|---|
| `A_prm800k` | 20 | 10 / 10 | PRM800K phase-2 human step ratings. The earliest step rated −1 is the label. Correct items have no −1 step and reach the MATH ground-truth answer. Flawed items also have a wrong final answer. | MIT (openai/prm800k; the problems come from MATH, MIT) |
| `C_openai_math_official` | 2 | 0 / 2 | OpenAI's own withdrawal notice or correction note in openai/math (head `3344da59`) | Apache-2.0 (openai/math) |
| `V0_synthetic_injected` | 20 | 10 / 10 | Flaws injected on purpose into textbook proofs of mathlib4-anchored statements. `verify_claims.py` checks the quoted counterexamples. | CC-BY-4.0 (written by us) |

- **PRM800K sampling** (`build_v1.py`, seed 20261203):
  - Source: `phase2_train.jsonl` at commit `7ecc7947`, sha256 `1110237f…1dc1089`.
  - Filters: 4–12 steps, ≤ 2,200 characters, no `[asy]`, one item per problem.
  - Flawed items are stratified by first-error position (steps 1–2 / 3–4 / ≥5).
  - **No problem is in the MATH-500 holdout** (`math_splits/test.jsonl`). Every problem in PRM800K's own phase1/phase2 *test* files is in that holdout, so we sample from *train*.
- **openai/math items:**
  - (1) *Algebraicity of Weil classes on split abelian eightfolds*, withdrawn 6 Oct 2026. The notice names the sign assigned to reverse stabilization traces (eq. 3.6). We excerpt the proof of Lemma 3.6 verbatim from the pre-withdrawal TeX at `adc7f124`, with light macro normalisation. The gold label is step 3. The step segmentation is ours, and step 4 is the immediate consequence.
  - (2) *Taming implies compatibility on four-manifolds* (23 Sep version), Corollary 1.2. history.md says the "cone-equality claim" was corrected, and the 6 Oct version says the inclusion can be strict (Example 8.6). The gold label is step 2. Upstream gives only the **claim-level** location; the step is our reading.
  - Two other withdrawn manuscripts (Kuga–Satake; products of K3) are excluded: their notices give no location inside those papers.

## Item fields
- `id`, `tier`, `pair_id`: v0 items come in correct/flawed pairs; other tiers have null.
- `domain`, `theorem`, `proof_steps`, `proof_text`, `label`, `first_error_step`.
- `error_type`: the v0 taxonomy. Tier A is "unannotated", because upstream gives no taxonomy.
- `error_type_note`, `error_explanation`, `ground_truth_note`.
- `source`: dataset, commit or revision, file, upstream labeler/time/ratings, `upstream_sha256` or `upstream_record_sha256`, licence, flaw origin.
- `license`: SPDX-style, per row.
- `item_sha256`: sha256 of the canonical JSON of the item without this field.

## Metrics (`score.py`, 95% Wilson intervals)
- detection accuracy;
- flaw recall;
- **false-alarm rate** on correct items;
- first-error-step accuracy: strict (over all flawed items) and conditional (over flagged items);
- pair accuracy (v0 pairs);
- per-tier and per-error-type counts.

Unparsed output counts as wrong, but not as a false alarm.

Trivial reference baselines are scored too: always-correct, always-flawed with step 1, and always-flawed with step 2 (the most common gold step).

## Checks (all must pass before release)
- `python3 verify_claims.py` (25 numeric checks behind the v0 flaw explanations)
- `python3 verify_items.py` (schema, label conversion, holdout exclusion, sha recomputation, licence whitelist, v0 identity, and the PRM800K items re-located in the upstream file when it is present)
- `python3 -m pytest -q tests/` (Wilson values, scorer, parser, and every saved score reproduced from the saved predictions)
- `python3 check_release.py` (the above, plus scans for secrets and banned strings)

## Licences
- Code: Apache-2.0 (`LICENSE`).
- Data: per row (`license` field). The texts are in `LICENSES/`: CC-BY-4.0, MIT (PRM800K, © 2023 OpenAI), MIT (MATH, © 2021 Dan Hendrycks), Apache-2.0 (openai/math).
- No CC BY-SA or StackExchange content.
- **ProcessBench is excluded.** Its HF card declares apache-2.0, but the GitHub repo has no LICENSE file, and the rows derive from GSM8K, MATH, OlympiadBench and Omni-MATH, whose licences we did not audit.
