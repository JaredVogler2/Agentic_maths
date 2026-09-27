# PS-A01 — Conjecture (2.34) on Birnbaum-importance patterns of Lin/Con/k/n:F systems

**Promoted from lead:** PS-L032 (deep dive `DEEP_DIVES/PS-L032_birnbaum_importance_patterns.md`).
**Field:** reliability engineering / IE (importance measures, component assignment); the mathematics is combinatorics
of k-bonacci numbers.
**Status (2026-09-27):** `INDEPENDENTLY_VERIFIED_CANDIDATE` for the finite counterexamples (38 certificates,
k = 3..40, verified by three independent programs in three languages); `PROOF_DRAFT` for the full resolution
(true for k = 2, false for every k ≥ 3). Nothing here is peer reviewed and no human has checked it.

## 1. Frozen statement (do not edit without logging the change here)

Source: Q. Yao, *Birnbaum Importance Patterns and Their Applications in the Component Assignment Problem*, PhD
dissertation, University of Tennessee, 2011, §2.3.2 (full text read; TRACE repository). There the conjecture is
attributed to H.W. Chang, R.J. Chen, F.K. Hwang, *The structural Birnbaum importance of consecutive-k systems*,
J. Combinatorial Optimization 6 (2002) 183–197, which we have **not** read.

* System: linear consecutive-k-out-of-n:F; components 1..n are i.i.d. with reliability p (q = 1 − p); the system fails
  iff at least k consecutive components fail.
* Birnbaum importance: I_n(i) = ∂R_n/∂p_i.
* Relation: i ≻c j iff I_n(i) > I_n(j) at p = 1/2 (strict).
* Range convention (Yao §2.1): every component involved is in the first half of the system, n ≥ 2i.
* **Conjecture (2.34):** i ≻c tk + 1 for i > tk + 1 and t ≥ 2.
* Yao 2011 on (2.32)–(2.39): "We neither prove nor find counterexamples to disprove them". The tested ranges are
  3 ≤ k ≤ 20 and 2k+1 ≤ n ≤ 10k+1 on a p-grid; Chang et al. reportedly used 3 ≤ k ≤ 8, n ≤ 50, and
  n = 60, 70, …, 200 (as reported by Yao).

## 2. Claims (with evidence level)

| claim | level | evidence |
|---|---|---|
| (2.34) fails for every k = 3..40; the smallest failing n is 72, 78, 96, 114, 134, 166, 188, 227, 256, 298, … (full list in `certificates/first_counterexamples.json`) | `INDEPENDENTLY_VERIFIED_CANDIDATE` | exhaustive exact search (`verify/find_first.py`, suffix-minima algorithm); for k = 3..12 it agrees with the independent polynomial-based run in `DEEP_DIVES/pilots/birnbaum/`; certificates re-verified by `verify/certify.py` (order-(k+1) recursion plus exact Birnbaum importance from Lemma 0), `verify/certify.gp` (PARI/GP transfer matrix) and `verify/certify.mjs` (Node BigInt, k-term recursion) |
| (2.34) holds for k = 2 (all n) | `PROOF_DRAFT` | Proposition 1 in `PROOF_DRAFT.md` (Vajda-type Fibonacci identity); exact check n ≤ 600 (4.3 M comparisons, 0 failures, `notes/k2_and_extension_probe.py`) |
| (2.34) fails for every k ≥ 3, for all sufficiently large n | `PROOF_DRAFT` | Theorem 1 in `PROOF_DRAFT.md`; ingredients checked in interval arithmetic for k = 3..60 (`verify/lemma_checks.py`) |
| the first failing t equals the first t ≥ 2 with e(tk) > 0 (the k-bonacci Binet relative error) | `OBSERVED_PATTERN` | holds for k = 3..40 except k = 11; for k ≥ 13 this t is k − 1, so the smallest counterexample has n ≈ 2k² |
| violations are exponentially small: relative BI gap 10^−13.7 (k = 3) down to 10^−463.5 (k = 40) | `VERIFIED_FINITE_RESULT` | exact values in the certificates |

## 3. Files

| path | purpose |
|---|---|
| `PROOF_DRAFT.md` | theorem statements and proofs |
| `ATTACK_PLAN.md` | the attack strategies and their outcomes |
| `certificates/first_counterexamples.json` (`.gpvec`) | smallest-n counterexample for each k = 3..40 |
| `verify/find_first.py` | discovery: exhaustive smallest-n search |
| `verify/certify.py`, `verify/certify.gp`, `verify/certify.mjs` | standalone verifiers (three languages, three formulas for N) |
| `verify/lemma_checks.py` | rigorous interval checks of Lemmas 2–5 for k ≤ 60, certified signs of e(tk) |
| `notes/k2_and_extension_probe.py` | exact checks for k = 2 (n ≤ 600) and failure persistence for k = 3 (n ≤ 600) |

Reproduce: `python3 verify/find_first.py 3 40 && python3 verify/certify.py certificates/first_counterexamples.json &&
gp -q -f verify/certify.gp < /dev/null && node verify/certify.mjs certificates/first_counterexamples.json &&
python3 verify/lemma_checks.py 60 40` (about 1 minute on one CPU; needs python-flint for the last step only).
