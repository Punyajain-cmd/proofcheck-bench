# ProofCheck-Bench v1: report

*AI Evals Agent, 5 Dec 2026 (IST). Every number below is copied from `baselines/score_*.json`, and those files reproduce from `preds/` (`tests/test_bench.py::test_saved_scores_reproduce`).*

## What v1 is
v1 has 42 items: 20 correct and 22 flawed.
- 20 PRM800K items with real model errors (from OpenAI's PRM800K generator) and human earliest-error labels (MIT).
- 2 research-level excerpts that OpenAI itself withdrew or corrected in openai/math (Apache-2.0).
- The 20 synthetic v0 items, where we injected the flaws ourselves (CC-BY-4.0).

The task follows ProcessBench's earliest-error protocol: say whether the solution is correct, and if it isn't, give the first wrong step. See `SPEC.md` for sources, licences and the item schema.

## Baseline: Qwen2.5-1.5B-Instruct, zero-shot, local CPU
Setup:
- local copy of `Qwen/Qwen2.5-1.5B-Instruct`, bf16, greedy decoding, at most 40 new tokens, prompt in `prompt.py`;
- items.jsonl sha256 `822a3582e1670654c5a3dc5e25130784be237ac09b300909f80bf62dd870aef7`;
- no paid API was used.

Greedy decoding on CPU was **not bit-deterministic across runs**: runs 1 and 2 differ on 3 items, runs 1 and 3 on 7, and runs 2 and 3 on 8. All three runs are reported.

Cells are k/n = rate [Wilson 95%].

| System | Detection acc. | Flaw recall | False-alarm rate | First-error step (strict) | Step (conditional) |
|---|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct run1 | 24/42 = 0.571 [0.422, 0.709] | 19/22 = 0.864 [0.667, 0.953] | 15/20 = 0.750 [0.531, 0.888] | 6/22 = 0.273 [0.132, 0.481] | 6/19 = 0.316 [0.154, 0.540] |
| Qwen2.5-1.5B-Instruct run2 | 23/42 = 0.548 [0.400, 0.688] | 18/22 = 0.818 [0.615, 0.927] | 15/20 = 0.750 [0.531, 0.888] | 6/22 = 0.273 [0.132, 0.481] | 6/18 = 0.333 [0.163, 0.562] |
| Qwen2.5-1.5B-Instruct run3 | 23/42 = 0.548 [0.400, 0.688] | 20/22 = 0.909 [0.722, 0.975] | 17/20 = 0.850 [0.640, 0.948] | 5/22 = 0.227 [0.101, 0.434] | 5/20 = 0.250 [0.112, 0.469] |
| always flawed, step 1 | 22/42 = 0.524 [0.377, 0.666] | 22/22 = 1.000 [0.851, 1.000] | 20/20 = 1.000 [0.839, 1.000] | 2/22 = 0.091 [0.025, 0.278] | 2/22 = 0.091 [0.025, 0.278] |
| always flawed, step 2 | 22/42 = 0.524 [0.377, 0.666] | 22/22 = 1.000 [0.851, 1.000] | 20/20 = 1.000 [0.839, 1.000] | 9/22 = 0.409 [0.233, 0.613] | 9/22 = 0.409 [0.233, 0.613] |
| always correct | 20/42 = 0.476 [0.334, 0.623] | 0/22 = 0.000 [0.000, 0.149] | 0/20 = 0.000 [0.000, 0.161] | 0/22 = 0.000 [0.000, 0.149] | n/a |
| oracle | 42/42 = 1.000 [0.916, 1.000] | 22/22 = 1.000 [0.851, 1.000] | 0/20 = 0.000 [0.000, 0.161] | 22/22 = 1.000 [0.851, 1.000] | 22/22 = 1.000 [0.851, 1.000] |

Per tier (Qwen run1 / run2 / run3; counts k/n):

| Tier | Detection | Flaw recall | False alarms | Strict step |
|---|---|---|---|---|
| A_prm800k | 13/20 / 12/20 / 12/20 | 10/10 / 9/10 / 10/10 | 7/10 / 7/10 / 8/10 | 1/10 / 1/10 / 1/10 |
| C_openai_math_official | 2/2 / 2/2 / 2/2 | 2/2 / 2/2 / 2/2 | – / – / – | 2/2 / 2/2 / 2/2 |
| V0_synthetic_injected | 9/20 / 9/20 / 9/20 | 7/10 / 7/10 / 8/10 | 8/10 / 8/10 / 9/10 | 3/10 / 3/10 / 2/10 |

v0 pair accuracy (both versions of a theorem right), runs 1/2/3: 0/10 / 0/10 / 0/10

## Reading the numbers
- **No evidence of skill beyond simple priors.**
  - Qwen calls almost everything flawed: it flagged 34, 33 and 37 of 42 items across the three runs.
  - Its detection accuracy (23–24/42) sits within the CIs of the always-flawed baseline (22/42).
  - Its false-alarm rate is 15–17/20.
  - On first-error location it scores 5–6/22 strict. That is *below* the trivial rule "always answer step 2", which scores 9/22.
- **v0 pair accuracy is 0/10 in all runs.** For no theorem did the model accept the correct proof and also reject the flawed one.
- **Tier C (n=2) scores 2/2 in every run. Do not read anything into this.** The gold steps are 3 and 2, the model flags nearly everything, and short excerpts put the error early.
- These results match the v0 pilot (v0 prompt, 20 items: 10/20 detection and 2/10 strict step; see `v0/`). They also match ProcessBench's finding that small models are weak critics. This is the expected floor, not a finding about frontier models.

## Verification-gap note (cited, not adopted)
Rivadeneira Quintero, Pushkin and Abbe (arXiv:2612.02543; code at santiagorq2405/numina-hard-guess-benchmark, data CC-BY-4.0, code Apache-2.0) define a per-problem *verification gap*: answer-only accuracy minus graded-solution correctness. ProofCheck-Bench measures the critic side, so we do not compute it. A natural v2 addition is PRM800K `found_error` items whose final answer is nevertheless **correct**, which v1 currently excludes by construction. That would test whether a critic can catch a flawed process that reaches the right answer.

## Limitations
- The sample is small (n=42; per tier 20/2/20), so the CIs are wide.
- PRM800K labels are human and noisy. In a spot check, item `pcb1_004` is labelled at step 2, but the false claim ("each number is a binomial coefficient") already appears in step 1. We did not re-annotate; the gold label is the upstream label.
- PRM800K phase-2 solutions were chosen by an active-learning PRM, and the problems come from MATH *train*. Models trained on PRM800K may have seen them.
- Tier C step labels rely on our segmentation of the excerpts. Item 2's location is claim-level only.
- v0 flaws are synthetic and injected into textbook proofs.
- CPU non-determinism: see above.
- No Lean/formal check of any natural-language proof.

## Reproduce
```
python3 verify_claims.py && python3 verify_items.py && python3 -m pytest -q tests/
./rescore_all.sh                      # re-scores preds/*.jsonl into baselines/
RUN_TAG=run1 python3 run_baseline_qwen.py   # needs a local Qwen2.5-1.5B-Instruct (QWEN_PATH)
python3 build_v1.py                   # needs src/: PRM800K phase2_train.jsonl (sha256 1110237f…), math_splits/test.jsonl, openai/math excerpt sources
```
