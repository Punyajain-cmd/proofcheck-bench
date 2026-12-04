#!/usr/bin/env python3
"""Builds items.jsonl for ProofCheck-Bench v0 (20 items = 10 theorems x {correct, flawed}).
All proof texts are written by the AI Evals Agent (an AI) in ordinary human-style math prose.
Flaws are INJECTED (not naturally occurring); the first wrong step is known by construction.
Ids are shuffled with a fixed seed so the id does not reveal pair membership or label.
"""
import json, random, hashlib

MC = "4631dfb80b15c0825b5e9a667d055fdcfffd480e"  # mathlib4 commit checked 2026-12-02
def anchor(path, name, note=""):
    return {"kind": "mathlib4", "repo": "leanprover-community/mathlib4", "commit": MC,
            "file": path, "declaration": name, "license": "Apache-2.0", "note": note}

T = []
def add(pair, domain, statement, anc, correct, flawed, ftype, fstep, fexpl, cexpl, checks):
    T.append(dict(pair=pair, domain=domain, statement=statement, anchor=anc, correct=correct, flawed=flawed,
                  ftype=ftype, fstep=fstep, fexpl=fexpl, cexpl=cexpl, checks=checks))

add("T01", "real analysis",
 "For all real numbers a and b, |a + b| <= |a| + |b|.",
 anchor("Mathlib/Algebra/Order/Group/Unbundled/Abs.lean", "abs_add_le (additive form of mabs_mul_le, line 123)", "triangle inequality for |.|"),
 ["For every real x we have -|x| <= x <= |x|.",
  "Apply this to a and to b and add the resulting inequalities: -(|a| + |b|) <= a + b <= |a| + |b|.",
  "If -c <= y <= c then |y| <= c, because |y| equals y or -y. Taking y = a + b and c = |a| + |b| gives |a + b| <= |a| + |b|."],
 ["Both sides are nonnegative, so it suffices to prove |a + b|^2 <= (|a| + |b|)^2.",
  "We have |a + b|^2 = (a + b)^2 = a^2 + 2ab + b^2. Since ab = |a||b|, this equals |a|^2 + 2|a||b| + |b|^2 = (|a| + |b|)^2.",
  "Hence |a + b|^2 <= (|a| + |b|)^2, and taking nonnegative square roots gives |a + b| <= |a| + |b|."],
 "unjustified_step", 2,
 "ab = |a||b| holds only when ab >= 0. For a = 1, b = -1: ab = -1 but |a||b| = 1. The claimed equality |a+b|^2 = (|a|+|b|)^2 is then false (0 vs 4); the correct statement is ab <= |ab|.",
 "Standard two-sided bound argument; statement matches mathlib4 abs_add_le.",
 ["T01"])

add("T02", "number theory",
 "For every natural number n there is a prime p with n <= p. (Equivalently: there are infinitely many primes.)",
 anchor("Mathlib/Data/Nat/Prime/Infinite.lean", "Nat.exists_infinite_primes (n : N) : exists p, n <= p and Prime p", "line 35"),
 ["Suppose there were only finitely many primes, p_1, ..., p_k (k >= 1 since 2 is prime). Let N = p_1 p_2 ... p_k + 1; then N >= 3.",
  "Every integer >= 2 has a prime divisor, so N has a prime divisor q.",
  "Since p_1, ..., p_k are all the primes, q = p_i for some i, so q divides p_1 p_2 ... p_k.",
  "Then q divides N - p_1 ... p_k = 1, which is impossible. So there are infinitely many primes, and hence for every n some prime p >= n."],
 ["Suppose there were only finitely many primes, p_1, ..., p_k (k >= 1 since 2 is prime). Let N = p_1 p_2 ... p_k + 1; then N >= 3.",
  "N leaves remainder 1 when divided by each p_i, so no p_i divides N.",
  "Therefore N is itself prime. But N > p_i for every i, so N is a prime not on the list, a contradiction.",
  "So there are infinitely many primes, and hence for every n some prime p >= n."],
 "unjustified_step", 3,
 "'No listed prime divides N' does not imply 'N is prime': N may be a product of primes outside the list. Counterexample: 2*3*5*7*11*13 + 1 = 30031 = 59 * 509.",
 "Euclid's argument; statement matches mathlib4 Nat.exists_infinite_primes.",
 ["T02"])

add("T03", "combinatorics / algebra",
 "For every natural number n, 2 * (0 + 1 + 2 + ... + (n-1)) = n(n-1).",
 anchor("Mathlib/Algebra/BigOperators/Intervals.lean", "Finset.sum_range_id_mul_two (n : N) : (sum i in range n, i) * 2 = n * (n - 1)", "line 175"),
 ["Induct on n. For n = 0 the sum is empty, so both sides are 0.",
  "Assume 2 * S_n = n(n-1), where S_n = 0 + 1 + ... + (n-1). Then S_(n+1) = S_n + n.",
  "Therefore 2 * S_(n+1) = 2 * S_n + 2n = n(n-1) + 2n.",
  "Now n(n-1) + 2n = n^2 - n + 2n = n^2 + n = (n+1)n, which is the claim for n+1."],
 ["Induct on n. For n = 0 the sum is empty, so both sides are 0.",
  "Assume 2 * S_n = n(n-1), where S_n = 0 + 1 + ... + (n-1). Then S_(n+1) = S_n + n.",
  "Therefore 2 * S_(n+1) = 2 * S_n + 2n = n(n-1) + 2n.",
  "Now n(n-1) + 2n = n^2 - n + 2n = n^2 + 2n = (n+1)^2 - 1 = (n+1)n, which is the claim for n+1."],
 "computation_slip", 4,
 "-n + 2n = +n, not +2n, so n(n-1)+2n = n^2+n, not n^2+2n. The proof then asserts (n+1)^2 - 1 = (n+1)n, which is false (n=1: 3 vs 2). Slip is in step 4; only the first wrong step is labelled.",
 "Induction on the Gauss sum; statement matches mathlib4 sum_range_id_mul_two.",
 ["T03"])

add("T04", "inequalities",
 "For all real numbers a and b, 4ab <= (a + b)^2.",
 anchor("Mathlib/Algebra/Order/Ring/Unbundled/Basic.lean", "four_mul_le_sq_add (a b : R) : 4 * a * b <= (a + b) ^ 2", "line 698; mathlib generalises to ordered semirings with ExistsAddOfLE"),
 ["Squares of real numbers are nonnegative, so (a - b)^2 >= 0.",
  "Expanding, a^2 - 2ab + b^2 >= 0.",
  "Adding 4ab to both sides gives a^2 + 2ab + b^2 >= 4ab, i.e. (a + b)^2 >= 4ab."],
 ["By the AM-GM inequality, sqrt(ab) <= (a + b)/2.",
  "Squaring both sides gives ab <= (a + b)^2 / 4.",
  "Multiplying by 4 gives 4ab <= (a + b)^2."],
 "wrong_lemma_application", 1,
 "AM-GM sqrt(ab) <= (a+b)/2 requires a, b >= 0 (and sqrt(ab) is undefined when ab < 0). The theorem is for all reals, so the lemma's hypotheses are not met. Counterexample to the cited claim: a = b = -1 gives sqrt(1) = 1 <= -1, false. Squaring an inequality with a negative right side is also invalid.",
 "(a-b)^2 >= 0 argument; statement matches mathlib4 four_mul_le_sq_add.",
 ["T04"])

add("T05", "number theory (Fermat's little theorem)",
 "Let p be a prime and a an integer not divisible by p. Then a^(p-1) = 1 (mod p).",
 anchor("Mathlib/FieldTheory/Finite/Basic.lean", "ZMod.pow_card_sub_one_eq_one {a : ZMod p} (ha : a != 0) : a ^ (p - 1) = 1", "line 579 (namespace ZMod)"),
 ["Work in the field F = Z/pZ; a is a nonzero element. The nonzero elements are 1, 2, ..., p-1, which is p-1 elements.",
  "The map x -> a x sends nonzero elements to nonzero elements, and is injective because a is invertible. So it permutes the p-1 nonzero elements.",
  "Hence the product of all a x (x nonzero) equals the product of all x. The left side is a^(p-1) * (p-1)!, since there are p-1 factors of a.",
  "So a^(p-1) * (p-1)! = (p-1)!. The element (p-1)! is a product of nonzero elements of a field, hence nonzero, so we may cancel it: a^(p-1) = 1."],
 ["Work in the field F = Z/pZ; a is a nonzero element. The nonzero elements are 1, 2, ..., p-1, which is p-1 elements.",
  "The map x -> a x sends nonzero elements to nonzero elements, and is injective because a is invertible. So it permutes the p-1 nonzero elements.",
  "Hence the product of all a x (x nonzero) equals the product of all x. The left side is a^p * (p-1)!, one factor of a for each of the p residues.",
  "So a^p * (p-1)! = (p-1)!. The element (p-1)! is a product of nonzero elements of a field, hence nonzero, so we may cancel it: a^p = 1, which is the claim after dividing both sides by a."],
 "computation_slip", 3,
 "There are p-1 nonzero residues, so p-1 factors of a, giving a^(p-1)(p-1)!, not a^p (p-1)!. Also 'a^p = 1' contradicts Fermat (a^p = a); e.g. p=5, a=2: 2^5 = 32 = 2 mod 5, not 1. The final 'divide by a' also does not turn a^p = 1 into a^(p-1) = 1.",
 "Standard permutation-of-residues proof; statement matches mathlib4 ZMod.pow_card_sub_one_eq_one.",
 ["T05"])

add("T06", "real analysis (Heine-Cantor)",
 "Let f : [0,1] -> R be continuous. Then f is uniformly continuous: for every eps > 0 there is a delta > 0 such that for all y, z in [0,1], |y - z| < delta implies |f(y) - f(z)| < eps.",
 anchor("Mathlib/Topology/UniformSpace/HeineCantor.lean", "CompactSpace.uniformContinuous_of_continuous (h : Continuous f) : UniformContinuous f", "line 41; [0,1] is compact"),
 ["Fix eps > 0. For each x in [0,1], continuity at x gives delta_x > 0 such that |y - x| < delta_x implies |f(y) - f(x)| < eps/2.",
  "The open intervals (x - delta_x/2, x + delta_x/2), x in [0,1], cover the compact set [0,1], so finitely many of them, centred at x_1, ..., x_m, already cover it.",
  "Let delta = min(delta_(x_1), ..., delta_(x_m)) / 2. This is a minimum of finitely many positive numbers, so delta > 0.",
  "Let y, z in [0,1] with |y - z| < delta. Pick j with |y - x_j| < delta_(x_j)/2. Then |z - x_j| <= |z - y| + |y - x_j| < delta + delta_(x_j)/2 <= delta_(x_j). So |f(y) - f(x_j)| < eps/2 and |f(z) - f(x_j)| < eps/2, hence |f(y) - f(z)| < eps."],
 ["Fix eps > 0. For each x in [0,1], continuity at x gives delta_x > 0 such that |y - x| < delta_x implies |f(y) - f(x)| < eps/2.",
  "Since this holds at every point, the same delta works at every point of [0,1]; set delta = delta_x.",
  "Let y, z in [0,1] with |y - z| < delta. Applying the property from step 1 at the point x = y: since |z - y| < delta = delta_y, we get |f(z) - f(y)| < eps/2 < eps.",
  "Since eps was arbitrary, f is uniformly continuous."],
 "quantifier_swap", 2,
 "Step 1 gives 'for all x there exists delta_x' (delta depends on x). Step 2 turns this into 'there exists delta such that for all x', which is the uniform statement being proved. Step 3 then silently replaces delta by delta_y. Without compactness the swap is false: f(x) = 1/x on (0,1] is continuous but not uniformly continuous.",
 "Standard finite-subcover proof; statement matches mathlib4 CompactSpace.uniformContinuous_of_continuous.",
 ["T06"])

add("T07", "real analysis (uniform convergence)",
 "Let X be a metric space and F_n : X -> R continuous functions that converge uniformly on X to f : X -> R (for every eps > 0 there is N such that |F_n(x) - f(x)| < eps for all n >= N and all x in X). Then f is continuous.",
 anchor("Mathlib/Topology/UniformSpace/UniformApproximation.lean", "TendstoUniformly.continuous (h : TendstoUniformly F f p) (hc : exists-frequently n, Continuous (F n)) : Continuous f", "line 124"),
 ["Fix x_0 in X and eps > 0. By uniform convergence there is N with |F_N(x) - f(x)| < eps/3 for all x in X.",
  "F_N is continuous at x_0, so there is delta > 0 with |F_N(x) - F_N(x_0)| < eps/3 whenever d(x, x_0) < delta.",
  "For d(x, x_0) < delta: |f(x) - f(x_0)| <= |f(x) - F_N(x)| + |F_N(x) - F_N(x_0)| + |F_N(x_0) - f(x_0)| < eps/3 + eps/3 + eps/3 = eps. So f is continuous at x_0."],
 ["Fix x_0 in X and eps > 0. For each x in X, F_n(x) -> f(x), so there is an index N(x) with |F_n(x) - f(x)| < eps/3 for all n >= N(x).",
  "Take N = N(x_0). Then for every x in X we have |F_N(x) - f(x)| < eps/3, since N works at every point.",
  "F_N is continuous at x_0, so there is delta > 0 with |F_N(x) - F_N(x_0)| < eps/3 whenever d(x, x_0) < delta.",
  "For d(x, x_0) < delta: |f(x) - f(x_0)| <= |f(x) - F_N(x)| + |F_N(x) - F_N(x_0)| + |F_N(x_0) - f(x_0)| < eps. So f is continuous at x_0."],
 "quantifier_swap", 2,
 "N(x) depends on x (pointwise convergence: for all x there exists N). Step 2 uses N(x_0) as if it worked for all x, which is the uniform statement. The argument as written would prove that pointwise limits of continuous functions are continuous, which is false: F_n(x) = x^n on [0,1] converges pointwise to a discontinuous function.",
 "Standard eps/3 argument; statement matches mathlib4 TendstoUniformly.continuous.",
 ["T07"])

add("T08", "real analysis (sequences)",
 "Every convergent sequence of real numbers (a_n) is bounded: there is M with |a_n| <= M for all n.",
 anchor("Mathlib/Topology/MetricSpace/Bounded.lean", "Metric.isBounded_range_of_tendsto (u : N -> alpha) (hu : Tendsto u atTop (nhds x)) : IsBounded (range u)", "line 263 (namespace Metric)"),
 ["Let a_n -> L. Taking eps = 1, there is N such that |a_n - L| < 1 for all n >= N; hence |a_n| < |L| + 1 for all n >= N.",
  "Only the finitely many terms a_0, ..., a_(N-1) are left over. Let M = max(|a_0|, ..., |a_(N-1)|, |L| + 1).",
  "Then |a_n| <= M for every n: for n >= N by step 1, and for n < N by the choice of M. So (a_n) is bounded."],
 ["Let a_n -> L. Taking eps = 1, there is N such that |a_n - L| < 1 for all n >= N; hence |a_n| < |L| + 1 for all n >= N.",
  "Therefore |a_n| < |L| + 1 for every n.",
  "So M = |L| + 1 bounds the sequence, and (a_n) is bounded."],
 "missing_case", 2,
 "Step 1 only controls n >= N. Step 2 extends the bound to all n, skipping the finitely many terms n < N. Counterexample to the step: a_0 = 100, a_n = 1/n for n >= 1 has L = 0 but |a_0| = 100 > |L| + 1.",
 "Standard finite-prefix argument; statement matches mathlib4 Metric.isBounded_range_of_tendsto.",
 ["T08"])

add("T09", "number theory (squares mod 4)",
 "For every integer n, n^2 leaves remainder 0 or 1 when divided by 4.",
 anchor("Mathlib/Algebra/Ring/Int/Parity.lean", "Int.sq_emod_four (b : Z) : b ^ 2 % 4 = b % 2", "line 142; implies remainder in {0,1}"),
 ["Every integer is either even or odd.",
  "If n = 2k, then n^2 = 4k^2, which leaves remainder 0.",
  "If n = 2k + 1, then n^2 = 4k^2 + 4k + 1 = 4(k^2 + k) + 1, which leaves remainder 1.",
  "So n^2 leaves remainder 0 or 1 modulo 4."],
 ["Every integer is either even or of the form 4k + 1.",
  "If n = 2k, then n^2 = 4k^2, which leaves remainder 0.",
  "If n = 4k + 1, then n^2 = 16k^2 + 8k + 1 = 4(4k^2 + 2k) + 1, which leaves remainder 1.",
  "So n^2 leaves remainder 0 or 1 modulo 4."],
 "missing_case", 1,
 "The case split omits odd integers of the form 4k + 3 (e.g. n = 3). The conclusion is still true for them (9 = 2*4 + 1) but the proof does not cover them.",
 "Parity case split; statement matches mathlib4 Int.sq_emod_four.",
 ["T09"])

add("T10", "number theory (irrationality)",
 "The square root of 12 is irrational.",
 anchor("Mathlib/NumberTheory/Real/Irrational.lean", "irrational_sqrt_natCast_iff {n : N} : Irrational (sqrt n) <-> not IsSquare n", "line 126; 12 is not a perfect square"),
 ["Suppose sqrt(12) = p/q with p, q positive integers and gcd(p, q) = 1. Then p^2 = 12 q^2.",
  "So 3 divides p^2. Since 3 is prime, 3 divides p. Write p = 3r.",
  "Substituting, 9r^2 = 12 q^2, so 3 r^2 = 4 q^2. Then 3 divides 4 q^2, and since gcd(3, 4) = 1, 3 divides q^2, hence 3 divides q.",
  "Now 3 divides both p and q, contradicting gcd(p, q) = 1. So sqrt(12) is irrational."],
 ["Suppose sqrt(12) = p/q with p, q positive integers and gcd(p, q) = 1. Then p^2 = 12 q^2.",
  "So 12 divides p^2, and therefore 12 divides p (if a number divides a perfect square, it divides the base). Write p = 12r.",
  "Substituting, 144 r^2 = 12 q^2, so q^2 = 12 r^2. Then 12 divides q^2, and likewise 12 divides q.",
  "Now 12 divides both p and q, contradicting gcd(p, q) = 1. So sqrt(12) is irrational."],
 "wrong_lemma_application", 2,
 "'If n divides a square m^2 then n divides m' holds for squarefree n (e.g. prime n) but fails for 12: 12 divides 36 = 6^2 but 12 does not divide 6. The valid route uses the prime 3 only. The conclusion (irrationality) is true.",
 "Prime-divisibility descent; statement matches mathlib4 irrational_sqrt_natCast_iff (12 not a square).",
 ["T10"])

def render(steps):
    return "\n".join(f"Step {i+1}: {s}" for i, s in enumerate(steps))

rows = []
for t in T:
    for lab in ("correct", "flawed"):
        steps = t["correct"] if lab == "correct" else t["flawed"]
        rows.append(dict(
            pair_id=t["pair"], domain=t["domain"], theorem=t["statement"],
            proof_steps=steps, proof_text=render(steps), label=lab,
            first_error_step=(t["fstep"] if lab == "flawed" else None),
            error_type=(t["ftype"] if lab == "flawed" else None),
            error_explanation=(t["fexpl"] if lab == "flawed" else None),
            ground_truth_note=(t["cexpl"] if lab == "correct" else
                "Flaw injected by the item writer into a standard proof of a true statement; first wrong step known by construction. " + t["fexpl"]),
            source=dict(anchor=t["anchor"],
                        proof_author="AI Evals Agent (AI-written, human-style prose; not Lean-checked)",
                        flaw_origin=("none" if lab == "correct" else "injected"),
                        license_of_item_text="CC-BY-4.0 proposed (own work; not yet decided by owner)"),
            claim_checks=t["checks"]))

random.Random(20261202).shuffle(rows)
for i, r in enumerate(rows, 1):
    r["id"] = f"pcb0_{i:03d}"
rows = [dict(id=r.pop("id"), **r) for r in rows]
with open("items.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "items written")
