# PS-A01 — Conjecture (2.34) on Birnbaum-importance patterns of Lin/Con/k/n:F systems

**Promoted from lead:** PS-L032 (deep dive `DEEP_DIVES/PS-L032_birnbaum_importance_patterns.md`).
**Field:** reliability engineering / IE (importance measures, component assignment); the mathematics is combinatorics
of k-bonacci numbers.
**Status (2026-09-27, after the red team):**
* `INDEPENDENTLY_VERIFIED_CANDIDATE` for the finite counterexamples and the sharp thresholds. They were replicated from
  scratch by the red-team agent (`RED_TEAM/PS-A01_RED_TEAM.md`, no fatal findings), and verified by three programs in
  three languages under two conventions.
* `PROOF_DRAFT` for the all-k theorems (red-team reviewed; not checked by a human).
* Novelty: `OPENNESS_UNCONFIRMED`. The 2002 original, the 2012 journal version and the 2012 book chapter could not be
  read (`NOVELTY_AUDIT.md`).

Nothing here is peer reviewed.

## 1. Frozen statement (do not edit without logging the change here)

Source: Q. Yao, *Birnbaum Importance Patterns and Their Applications in the Component Assignment Problem*, PhD
dissertation, University of Tennessee, 2011 (read in full). The conjecture is attributed there to H.W. Chang,
R.J. Chen, F.K. Hwang, *The structural Birnbaum importance of consecutive-k systems*, J. Combin. Optim. 6(2) (2002)
183–197 (**not read**). The journal version of the thesis chapter is X. Zhu, Q. Yao, W. Kuo, *Patterns of the
Birnbaum importance in linear consecutive-k-out-of-n systems*, IIE Transactions 44(4) (2012) 277–290 (**not read**).

* System: Lin/Con/k/n:F, i.i.d. components with reliability p; the system fails iff at least k consecutive components
  fail.
* BI: I_n(i) = ∂R_n/∂p_i. Relation: i ≻c j iff I_n(i) > I_n(j) at p = 1/2 (Yao §1.1, p. 3).
* Scope: 2 < k < n/2 (Yao p. 15).
* First half (Yao Ch. 2 preamble, p. 10): "i ≤ ⌈n/2⌉ … i.e., n ≥ 2i". The two readings differ for odd n:
  * **(F)** n ≥ 2i;
  * **(C)** i ≤ ⌈n/2⌉.
  Both readings are reported.
* **Conjecture (2.34):** i ≻c tk + 1 for i > tk + 1 and t ≥ 2. The t range is unbounded (Yao p. 39).

## 2. Claims (with evidence level)

| claim | level | evidence |
|---|---|---|
| **(2.34) fails for every k ≥ 3**: for infinitely many t, I_n(⌊n/2⌋) < I_n(tk+1) for all large n (both readings) | `PROOF_DRAFT` (Theorem 1) | `PROOF_DRAFT.md`; ingredients checked in interval arithmetic for k ≤ 60 (`verify/lemma_checks.py`) |
| **Narrow reading also fails**: for infinitely many t, I_n(tk+2) < I_n(tk+1) for all large n | `PROOF_DRAFT` (Theorem 1′) | `PROOF_DRAFT.md` §3; certified sign patterns of e(tk+1) − e(tk); `verify/narrow_reading.py` (k = 3..40) |
| **Sharp thresholds, 3 ≤ k ≤ 40.** Reading (F): (2.34) fails iff n ≥ N_k, except k = 11: {256} ∪ [270, ∞). Reading (C): fails iff n ≥ N_k^C, except k = 3: {65} ∪ [71, ∞) and k = 11: {255, 256, 257} ∪ [270, ∞) | computer-assisted proof (exact scan + certified tail bound) | `verify/exact_threshold.py` (Arb); independent GP re-verification `verify/exact_threshold.gp` (all 76 rows) |
| Smallest counterexamples for k = 3..40 under both readings: (F) N_3 = 72 … N_40 = 3127; (C) N_3 = 65, …; the two differ for 14 values of k | `INDEPENDENTLY_VERIFIED_CANDIDATE` | `certificates/first_counterexamples.json`, `…_ceil.json`. Verified by `verify/certify.py`, `certify.gp` and `certify.mjs`; the Node verifier also recomputes BI with a Lemma-0-free counting DP. Minimality is re-checked independently in GP (`exact_threshold.gp`) and by the red team |
| k = 2: (2.34) holds | known (out of scope; follows from Yao's Lemma 1(ii)) | remark in `PROOF_DRAFT.md` §0; exact check to n = 4000 by the red team |
| First failing t = first t ≥ 2 with e(tk) > 0 | `OBSERVED_PATTERN` | reading F: all k = 3..40 except 11; it equals k − 1 for 16 ≤ k ≤ 41 |
| Violations are exponentially small: relative BI gap 10^−13.7 (k = 3) down to 10^−463.5 (k = 40), reading F | `VERIFIED_FINITE_RESULT` | certificates |
| Other conjectures (2.32), (2.33), (2.35)–(2.39): no failure in exact tests (k ≤ 20, n ≤ 10k+1; k ≤ 12, n ≤ min(30k+1, 400)) | `VERIFIED_FINITE_RESULT` (negative result) | `DEEP_DIVES/pilots/birnbaum/` |

**What is not claimed.**
* That floating-point computation explains why the failures were missed. For k = 3 and 4, double precision detects them
  (red-team finding 2).
* That the result is new: prior art is unconfirmed.

## 3. Files

| path | purpose |
|---|---|
| `PROOF_DRAFT.md` | theorems and proofs (revised after the red team) |
| `ATTACK_PLAN.md` | strategies and outcomes |
| `NOVELTY_AUDIT.md` | 13-step audit (red-team agent) |
| `certificates/` | first counterexamples (both readings), threshold certificates, narrow-reading pairs |
| `verify/find_first.py` | discovery: exhaustive smallest-n search (`floor` / `ceil`) |
| `verify/certify.py`, `certify.gp`, `certify.mjs` | standalone verifiers |
| `verify/exact_threshold.py`, `.gp` | Theorem 2 (sharp thresholds) and its independent re-verification |
| `verify/lemma_checks.py`, `verify/narrow_reading.py` | interval checks of the lemmas; narrow-reading certificates |
| `notes/` | exploratory probes (k = 2 check; n → ∞ probes of the other conjectures, including one numerical artifact found and fixed) |

**Reproduce.** First verify the committed certificates, then regenerate into a scratch path and compare:

```
python3 verify/certify.py certificates/first_counterexamples.json
python3 verify/certify.py certificates/first_counterexamples_ceil.json
node verify/certify.mjs certificates/first_counterexamples.json
node verify/certify.mjs certificates/first_counterexamples_ceil.json
gp -q -f verify/certify.gp < /dev/null
gp -q -f verify/exact_threshold.gp < /dev/null
python3 verify/find_first.py 3 40 floor /tmp/ff.json   # then compare with certificates/first_counterexamples.json
python3 verify/exact_threshold.py 3 12
python3 verify/lemma_checks.py 60 40
```
