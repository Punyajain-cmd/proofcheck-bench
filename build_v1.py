#!/usr/bin/env python3
"""Builds items.jsonl for ProofCheck-Bench v1 (real model errors, human earliest-error labels).
Tiers: (A) PRM800K phase2_train sample (MIT), (B) ProcessBench sample (HF card: Apache-2.0), (C) openai/math withdrawn/corrected excerpts (Apache-2.0).
Deterministic: seed 20261203. Inputs live in src/ (downloaded 3 Dec 2026)."""
import json, random, re, hashlib, collections
SEED = 20261203
rng = random.Random(SEED)
norm = lambda s: re.sub(r"\s+", " ", s.strip())
SRC = "src/"
PRM_COMMIT = "7ecc794703b2877f63226f2477a49b34f9b25163"
PB_REV = "3bdcd5371ed567559a78f559c01c13a6deee7604"
OM_HEAD = "3344da59991ed94f9ba711217b29c1d760badfa6"
OM_ARCH = "adc7f1241b42e322a6451854ab7e4b4c146bf78a"

holdout = {norm(json.loads(l)["problem"]) for l in open(SRC + "prm_data/test.jsonl")}  # MATH-500 holdout (math_splits/test.jsonl)

def render(steps): return "\n".join(f"Step {i+1}: {s}" for i, s in enumerate(steps))

def okshape(problem, steps):
    tot = sum(len(s) for s in steps)
    return 4 <= len(steps) <= 12 and tot <= 2200 and len(problem) <= 600 and "[asy]" not in problem and all(s.strip() for s in steps)

# ---------- Tier A: PRM800K phase2_train ----------
cand_flawed, cand_correct = [], []
seen = set()
for l in open(SRC + "prm_data/phase2_train.jsonl"):
    r = json.loads(l); q = r["question"]; lab = r["label"]
    fr = lab["finish_reason"]
    if fr not in ("found_error", "solution") or q["problem"].strip() in holdout or norm(q["problem"]) in holdout: continue
    pre = q.get("pre_generated_steps")
    if not pre: continue
    st = lab["steps"]
    if fr == "found_error":
        # steps before the last: single chosen completion; last step: several candidate completions, completion 0 is the model's own step
        if not st or len(st) > len(pre): continue
        if any(len(x["completions"]) != 1 or x["chosen_completion"] != 0 or x["human_completion"] is not None for x in st[:-1]): continue
        last = st[-1]["completions"]
        if last[0]["rating"] != -1: continue
        texts = [x["completions"][0]["text"] for x in st[:-1]] + [last[0]["text"]]
        if any(norm(t) != norm(pre[i]) for i, t in enumerate(texts)): continue
        ratings = [x["completions"][0]["rating"] for x in st[:-1]] + [-1]
        if -1 in ratings[:-1] or None in ratings: continue
        steps = pre
        if not okshape(q["problem"], steps): continue
        if norm(str(q["pre_generated_answer"])) == norm(str(q["ground_truth_answer"])): continue   # flawed items must also have a wrong final answer
        cand_flawed.append((r, len(ratings), ratings, steps))   # 1-based earliest error step
    else:
        if any(len(x["completions"]) != 1 or x["chosen_completion"] != 0 or x["human_completion"] is not None for x in st): continue
        ratings = [x["completions"][0]["rating"] for x in st]
        if -1 in ratings or None in ratings or len(st) != len(pre): continue
        if any(norm(x["completions"][0]["text"]) != norm(pre[i]) for i, x in enumerate(st)): continue
        steps = pre
        if not okshape(q["problem"], steps): continue
        cand_correct.append((r, None, ratings, steps))
print("PRM candidates: flawed", len(cand_flawed), "correct", len(cand_correct))

def pick_prm(cands, n, buckets=None):
    rng2 = random.Random(SEED + (1 if buckets else 2)); rng2.shuffle(cands)
    out, used = [], set()
    if buckets:
        for lo, hi, k in buckets:
            c = 0
            for x in cands:
                p = norm(x[0]["question"]["problem"])
                if p in used or not (lo <= x[1] <= hi): continue
                out.append(x); used.add(p); c += 1
                if c == k: break
    else:
        for x in cands:
            p = norm(x[0]["question"]["problem"])
            if p in used: continue
            out.append(x); used.add(p)
            if len(out) == n: break
    return out

prm_f = pick_prm(cand_flawed, 10, [(1, 2, 3), (3, 4, 4), (5, 12, 3)])   # spread of first-error position
prm_c = pick_prm(cand_correct, 10)
# make sure no problem is used both ways
assert not ({norm(x[0]["question"]["problem"]) for x in prm_f} & {norm(x[0]["question"]["problem"]) for x in prm_c})

rows = []
def prm_row(x, label):
    r, fstep, ratings, steps = x; q = r["question"]
    return dict(
        pair_id=None, tier="A_prm800k", domain="competition math (MATH train-side problems)",
        theorem=q["problem"], proof_steps=steps, proof_text=render(steps), label=label,
        first_error_step=fstep, error_type="unannotated",
        error_explanation=None,
        ground_truth_note=("Human labelers (OpenAI PRM800K phase 2, generation %s) rated every step; earliest step rated -1 is the label. "
                           "No free-text explanation is provided upstream. Ground-truth MATH answer: %s; model's final answer: %s." % (r["generation"], q["ground_truth_answer"], q["pre_generated_answer"]))
                          if label == "flawed" else
                          ("Human labelers rated all steps >= 0 (no step rated -1) and the solution reached the ground-truth answer %s (finish_reason=solution)." % q["ground_truth_answer"]),
        source=dict(dataset="openai/prm800k", file="prm800k/data/phase2_train.jsonl", repo_commit=PRM_COMMIT, license="MIT",
                    upstream_labeler=r["labeler"], upstream_timestamp=r["timestamp"], generation=r["generation"],
                    step_ratings=ratings, ground_truth_answer=q["ground_truth_answer"], model_answer=q["pre_generated_answer"],
                    flaw_origin=("real_model_error_human_labelled" if label == "flawed" else "none"),
                    holdout_check="problem text not in math_splits/test.jsonl (MATH-500 holdout)",
                    upstream_record_sha256=hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest(),
                    upstream_file_sha256="1110237feeb51d1bc200cb37b8f965cfdc1036eac7d506094049366fe7dc1089",
                    problem_origin="MATH dataset (Hendrycks et al. 2021), MIT"),
        )
rows += [prm_row(x, "flawed") for x in prm_f] + [prm_row(x, "correct") for x in prm_c]

# ---------- Tier B (ProcessBench) intentionally NOT included ----------
# ProcessBench: HF card says apache-2.0 but the GitHub repo has no LICENSE file and the rows derive from
# GSM8K/MATH/OlympiadBench/Omni-MATH whose licences were not audited -> we cite the earliest-error protocol only and copy no data.

# ---------- Tier V0: our own synthetic items (CC-BY-4.0) ----------
V0 = "v0/items.jsonl"
V0_SHA = hashlib.sha256(open(V0, "rb").read()).hexdigest()
for l in open(V0):
    x = json.loads(l)
    x.pop("id"); x.pop("claim_checks", None)
    x["tier"] = "V0_synthetic_injected"
    x["v0_id_and_checks"] = {"v0_items_sha256": V0_SHA, "verify": "verify_claims.py (numeric facts in flaw explanations)"}
    x["source"]["license"] = "CC-BY-4.0 (item text written by the AI Evals Agent for Punya Malaiya Jain); statement anchors from mathlib4 (Apache-2.0)"
    x["source"]["upstream_sha256"] = V0_SHA
    x["source"].pop("license_of_item_text", None)
    rows.append(x)

# ---------- Tier C: openai/math official withdrawn / corrected ----------
OM_LIC = "Apache-2.0 (repo LICENSE; GitHub licence API). Excerpt reproduced verbatim from the repo at the pinned revision."
weil_steps = [
 r"Complete $P$ by its positive cylindrical end and extend the immersed disk by its cylinder. Remove the center of the single-sheet radial ball supplied by Lemma 3.5. The punctured ball is a negative Liouville end. The source becomes an annulus $S^7\times\mathbb{R}$, with standard real-plane Legendrian link $\phi_0\subset S^{15}$ at the negative end.",
 r"The punctured completion is simply connected, since removing a point from a sixteen-manifold does not affect $\pi_1$.",
 r"We use the stabilization traces of [EEMS, Lemma 3.2 and proof of Lemma 3.4]. In source dimension $2k$, a trace going outward from a Legendrian link $\phi$ to its loose stabilization $\phi_1$ has one double point of sign $(-1)^{k-1}$; the reverse trace has sign $(-1)^k$. For $k=4$ the signs are therefore $\phi\to\phi_1: -1$, $\phi_1\to\phi: +1$. (3.6)",
 r"Put $m=-I(f_1)>0$. Insert $m$ reverse traces in separated radial collars near the puncture, ordered from the $m$-fold stabilization $\phi_m$ at the innermost end to $\phi_0$ outward. The negative link is now loose and the total signed double count is $I(f_1)+m=0$.",
 r"Apply Eliashberg--Murphy's exact cancellation theorem [EM, Theorem 2.3]. Its hypotheses here are as follows: the target is a simply connected Liouville manifold with a negative end; the immersion is proper, self-transverse, and has finitely many double points; its connected source has dimension eight; the negative asymptote has one loose component; and its signed double count is zero. The immersion is exact because $H^1(S^7\times\mathbb{R};\mathbb{R})=0$. The additional width assumption of that theorem applies only in source dimension three. Its conclusion is a compactly supported Hamiltonian regular homotopy to an embedding.",
]
rows.append(dict(
    pair_id=None, tier="C_openai_math_official", domain="symplectic topology (research manuscript excerpt)",
    theorem=("[Context paraphrased by the benchmark builder, not verbatim:] f_1 is a self-transverse Lagrangian immersion of an oriented 8-manifold into a 16-dimensional symplectic manifold, with algebraic (signed) double-point count I(f_1) < 0 (eq. 3.4 of the manuscript). "
             "Lemma 3.6 (verbatim): The immersion can be replaced on the disk W by an oriented spin Lagrangian immersion with only negative transverse double points. It retains the boundary collar, its fundamental class, its integral Maslov grading, and the homology-map properties in Lemma 3.3."),
    proof_steps=weil_steps, proof_text=render(weil_steps), label="flawed", first_error_step=3, error_type="computation_slip", error_type_note="builder's taxonomy mapping; official wording: 'sign error'",
    error_explanation=("Official OpenAI withdrawal notice (6 Oct 2026): 'The proof contains a sign error in the stabilization-trace argument used to obtain negative double points. In the manuscript's signed double-point convention, write I(f_1)=-m with m>0. The proof assigns each reverse stabilization trace sign +1 and therefore claims that inserting m such traces makes the signed count zero. Accounting for the opposite source orientations of the two branches of the standard cusp gives sign -1 for each reverse trace in this convention. The resulting count is therefore I_new = I(f_1) - m = -2m != 0. The Eliashberg-Murphy cancellation theorem invoked at this step requires zero signed double-point count, so its hypothesis is not met.'"),
    ground_truth_note=("Official location is the sign assigned to reverse stabilization traces (+1, eq. 3.6) and the resulting claim I(f_1)+m = 0. The mapping to 'Step 3' (the sentence assigning the sign) is the benchmark builder's segmentation of the excerpt; Step 4 (the count claim) is the immediate consequence. A grader may reasonably accept 3 or 4; the strict label is 3. "
                       "Notice: preprints/Algebraicity-of-Weil-classes-on-split-abelian-eightfolds-September-18-2026/README.md at main (head %s); manuscript text from LaTeX build/sections/03-topology.tex at pre-withdrawal revision %s." % (OM_HEAD, OM_ARCH)),
    source=dict(dataset="openai/math", file="preprints/Algebraicity-of-Weil-classes-on-split-abelian-eightfolds-September-18-2026 (paper.pdf; build/sections/03-topology.tex @ archived revision)", repo_commit=OM_ARCH, notice_commit=OM_HEAD,
                license=OM_LIC, generator="unnamed internal OpenAI model (per repo README)", flaw_origin="real_model_error_official_withdrawal",
                official_notice="Withdrawn 6 Oct 2026; also recorded in history.md (7 Oct 2026 'Withdrawals').", location_precision="passage-level (sign assignment named explicitly)",
                upstream_sha256=hashlib.sha256(open(SRC + "om/weil_03.tex", "rb").read()).hexdigest(),
                upstream_sha256_of="build/sections/03-topology.tex @ adc7f124",
                notice_sha256=hashlib.sha256(open(SRC + "om/Algebraicity-of-Weil-classes-on-split-abelian-eightfolds-September-18-2026.README.md", "rb").read()).hexdigest())))

tam_steps = [
 r"Theorem 1.1 makes $K^c_J$ nonempty.",
 r"Li and Zhang's four-dimensional cone comparison [12, Corollary 1.1] therefore gives the cone identity and, when $b_2^+=1$, equality of the two cones.",
 r"This equality gives the claimed representative.",
]
rows.append(dict(
    pair_id=None, tier="C_openai_math_official", domain="symplectic geometry (research manuscript excerpt)",
    theorem=(r"Corollary 1.2 (Taming and compatible cones), verbatim from the 23 Sep 2026 version: Let $X,J$ satisfy the hypotheses of Theorem 1.1 (a smooth almost complex structure $J$ on a closed connected smooth real four-manifold $X$ is tamed by a symplectic form; Theorem 1.1 then gives a smooth symplectic form compatible with $J$), and give $X$ the orientation induced by $J$. Let $K^t_J, K^c_J\subset H^2(X;\mathbb{R})$ be the real de Rham classes represented by $J$-taming and $J$-compatible symplectic forms, respectively. Let $H^-_J$ be the subspace represented by smooth closed real two-forms $\alpha$ satisfying $\alpha(Ju,Jv)=-\alpha(u,v)$. Then $K^t_J = K^c_J + H^-_J$, where the right side is a Minkowski sum. Write $b_2^+(X)$ for the positive index of the intersection form. If $b_2^+(X)=1$, then $K^t_J=K^c_J$. In that case, every $J$-taming symplectic form $\omega$ has a smooth $J$-compatible symplectic representative $\eta$ with $[\eta]=[\omega]$ in $H^2(X;\mathbb{R})$."),
    proof_steps=tam_steps, proof_text=render(tam_steps), label="flawed", first_error_step=2, error_type="wrong_lemma_application", error_type_note="builder's reading; official wording: 'corrected the cone-equality claim'",
    error_explanation=("Official sources: openai/math history.md (7 Oct 2026, Fixes): 'corrected the cone-equality claim in Taming implies compatibility, added a strict-inclusion example'. The 6 Oct version note: 'restricts the cone-sum equality to h_J^- = b_2^+ - 1 and adds a four-torus example of strict inclusion'. The 6 Oct text states that K^c_J + H^-_J (subset of) K^t_J can be strict when h_J^- < b_2^+ - 1 (Example 8.6). So the general identity K^t_J = K^c_J + H^-_J asserted here, and proved by citing Li-Zhang's comparison, is not valid as stated."),
    ground_truth_note=("CLAIM-LEVEL official location only: the upstream notes identify the cone-sum equality claim as corrected, not a specific proof step. The mapping to 'Step 2' (the step that invokes the cited cone comparison to obtain the unrestricted identity) is the benchmark builder's reading. Lower label confidence than the Weil item. "
                       "Old text: preprints/Taming-implies-compatibility-on-four-manifolds-September-23-2026/paper.pdf; corrected text: ...-October-6-2026/paper.pdf (both at main head %s)." % OM_HEAD),
    source=dict(dataset="openai/math", file="preprints/Taming-implies-compatibility-on-four-manifolds-September-23-2026/paper.pdf (Corollary 1.2 and proof, p.1)", repo_commit=OM_HEAD,
                license=OM_LIC, generator="unnamed internal OpenAI model (per repo README)", flaw_origin="real_model_error_official_correction",
                official_notice="history.md 7 Oct 2026 'Fixes'; README version note of the 6 Oct 2026 version.", location_precision="claim-level (step mapping by builder)",
                upstream_sha256=hashlib.sha256(open(SRC + "om/taming_old.pdf", "rb").read()).hexdigest(),
                upstream_sha256_of="Sept-23 paper.pdf @ 3344da59",
                corrected_version_sha256=hashlib.sha256(open(SRC + "om/taming_new.pdf", "rb").read()).hexdigest())))

for r in rows:
    r["license"] = r["source"]["license"].split(" ")[0].rstrip(";,")
    r["license"] = {"MIT": "MIT", "Apache-2.0": "Apache-2.0", "CC-BY-4.0": "CC-BY-4.0"}[r["license"]]
rng.shuffle(rows)
for i, r in enumerate(rows, 1): r["id"] = f"pcb1_{i:03d}"
rows = [dict(id=r.pop("id"), **r) for r in rows]
for r in rows:
    r["item_sha256"] = hashlib.sha256(json.dumps({k: v for k, v in r.items() if k != "item_sha256"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
with open("items.jsonl", "w") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
cnt = collections.Counter((r["tier"], r["label"], r["license"]) for r in rows)
print(len(rows), dict(cnt))
