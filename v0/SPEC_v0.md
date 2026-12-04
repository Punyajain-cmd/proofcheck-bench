> Archived v0 spec (2 Dec 2026). Superseded by ../SPEC.md. Item-text licence has since been decided: CC-BY-4.0. The OpenAI baseline mentioned below was never run (no credits; later not approved).

# ProofCheck-Bench v0 (N7 pilot) — SPEC

Status: LOCAL PILOT, 20 items. Nothing published (no GitHub / HF / web). Owner: AI Evals Agent. Requested by: My GitHub Friend (coordinator) for Punya.
Written 2 Dec 2026 (Asia/Calcutta).

## 1. Task
Given a theorem and a numbered step-by-step natural-language proof, the model must output
`{"verdict": "correct"|"flawed", "first_error_step": <int>|null}`.
Prompt template: `prompt.py` (zero-shot, JSON-only answer).

## 2. Ground-truth sources — what was verified (2 Dec 2026)
| Source | What it is (verified) | Licence (verified) | How v0 uses it |
|---|---|---|---|
| github.com/openai/math | EXISTS. OpenAI's Sep–Nov 2026 release: ~730 (README) AI-generated math manuscripts in ~375 families + Lean 4 formalisations (`lean/`, Comparator challenges) + `history.md` + reasoning traces. README: the Lean covers "~42% top-line results"; "Some of the unformalized results could have issues". Head commit checked: `3344da59991ed94f9ba711217b29c1d760badfa6` (2026-11-25). | Apache-2.0 (GitHub licence API + LICENSE file). Note: this is the repo-level licence; I did not audit per-file notices. | NOT used as an item source in v0 (research-level proofs are too long for a 20-item pilot and the repo has no per-step error labels). Used as a **future real-flaw tier**: `history.md` documents 3 manuscripts withdrawn 6–7 Oct 2026 for a proof error (e.g. "Algebraicity of Weil classes on split abelian eightfolds": README of the withdrawn paper pinpoints a sign error in the stabilization-trace argument, I_new = I(f_1) − m = −2m ≠ 0), and 14 manuscripts revised with "proof repairs". These are genuine AI-written flawed proofs with an official error location. |
| leanprover-community/mathlib4 | EXISTS. Checked at commit `4631dfb80b15c0825b5e9a667d055fdcfffd480e` (2026-12-02). | Apache-2.0 | Anchors the **statement** of every theorem (10 declarations, file+line in each item's `source.anchor`). Mathlib provides formal proofs, not the NL proofs shown to the model. |
| openai/prm800k | exists, archived (2023-06) | MIT | Not used in v0. Candidate for v1: real human-labelled step errors on LLM solutions of MATH problems (step labels −1/0/+1). |
| hendrycks/math (MATH) | exists | MIT | Not used in v0. |
| ProcessBench (Qwen team) | not checked in this run | **unverified** | Not used; verify licence before any use. |

Important honesty note: the 20 proof texts were **written by the AI Evals Agent** (an AI) in human-style prose. They are *AI-written* but the 10 flaws are **injected on purpose** (flaw_origin = "injected"), not naturally occurring model errors. The mathlib anchor guarantees the *statement* is true; it does NOT machine-check the NL proof text. The 10 "correct" proofs were checked by hand by the writer only (no independent reviewer, no Lean autoformalisation). The numeric facts quoted in the flaw explanations are machine-checked by `verify_claims.py` (25/25 pass).

## 3. Item schema (items.jsonl, one JSON object per line)
- `id` (shuffled `pcb0_NNN`, label/pair not inferable from id), `pair_id` (T01..T10; each theorem has exactly one correct and one flawed version)
- `theorem`, `proof_steps` (list), `proof_text` (rendered "Step k: ..."), `domain`
- `label`: `correct` | `flawed`
- `first_error_step` (1-indexed, null if correct), `error_type`, `error_explanation`
- `source.anchor` {repo, commit, file, declaration, licence}, `source.proof_author`, `source.flaw_origin`, `source.license_of_item_text` (PROPOSED CC-BY-4.0, owner decision pending)
- `ground_truth_note`, `claim_checks` (which `verify_claims.py` group covers it)
Only the *first* wrong step is labelled. Some flawed proofs contain later steps that silently repair/ignore the flaw to reach the stated conclusion (like real LLM output); they are not separately labelled.

## 4. Composition
10 correct + 10 flawed (50/50). Flaw types, 2 each: wrong_lemma_application (T04, T10), missing_case (T08, T09), unjustified_step (T01, T02), computation_slip (T03, T05), quantifier_swap (T06, T07).
Gold first-error step distribution: step 1 ×2, step 2 ×5, step 3 ×2, step 4 ×1 (so "always say step 2" scores 5/10 on the strict step metric — a prior baseline to beat).
Domains: real analysis (T01, T06, T07, T08), number theory (T02, T05, T09, T10), algebra/inequalities (T03, T04). Difficulty is undergraduate; this is a pipeline pilot, not a hard benchmark.

## 5. Metrics (`score.py`, 95% Wilson CIs)
detection_accuracy; flaw_recall; false_alarm_rate (correct proofs flagged flawed); first_error_step_acc_strict (flawed & step matches, over all 10 flawed items); first_error_step_acc_conditional (over flagged flawed items); pair_accuracy (both versions of a theorem judged right); per-error-type counts. Unparseable output counts as wrong for accuracy but is not a false alarm.
With n=20 (10/10) the CIs are wide (e.g. 10/20 → [0.30, 0.70]); only large gaps are interpretable.

## 6. Known limitations
- Tiny n; the item writer is also the future grader (self-preference risk if the same model family is evaluated).
- Flaws are injected into textbook proofs: models may have memorised the standard proof and detect deviation rather than reason.
- Pairs share wording, so a model comparing both versions would trivially win; evaluate items independently (the baselines do).
- Correctness of the 10 "correct" proofs is hand-checked only; a Lean/autoformalisation or second-reviewer pass is the recommended upgrade.
- Item text licence is not decided.

## 7. Files
items.jsonl, build_items.py (regenerates items.jsonl deterministically), verify_claims.py, score.py, prompt.py, run_baseline_qwen.py, run_baseline_openai.py, preds/, baselines/, MANIFEST.sha256, src/ (shallow clone of mathlib4 used for verification + openai/math README/history; may be deleted).
