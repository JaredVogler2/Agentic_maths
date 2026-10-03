# REPRODUCTION — PS-L032 / PS-A01 (Birnbaum-importance patterns of Lin/Con/k/n:F systems)

**Label:** `REPRODUCED_BASELINE`. **Date:** 2026-09-27. Nothing here is peer reviewed; no human has checked it.

| field | value |
|---|---|
| source | Q. Yao, *Birnbaum Importance Patterns and Their Applications in the Component Assignment Problem*, PhD dissertation, University of Tennessee, Knoxville, 2011 (TRACE repository; text bitstream sha256 `6fcd0b43…c47b6`; full text read on 2026-09-27; a dissertation, not peer reviewed as such) |
| related, not read | W. Zhu, Q. Yao, W. Kuo, IIE Transactions 44(4) (2012) (journal version); H.W. Chang, R.J. Chen, F.K. Hwang, J. Combin. Optim. 6 (2002) 183–197 (origin of (2.32)–(2.36), (2.38)); W. Kuo, X. Zhu, *Importance Measures in Reliability, Risk, and Optimization*, Wiley 2012 |
| results reproduced | R1: thesis Example 1 (k = 4, n = 11, p = 0.01): I(k+1) = 0.0006810248 < I(n−2k) = 0.0008673900; R2: thesis Example 3 (k = 14, n = 92, p = 0.03), I(3k) and I(3k+1); R3: the thesis' finding that none of (2.32)–(2.39) fails for 3 ≤ k ≤ 20, 2k+1 ≤ n ≤ 10k+1 (their check used a p-grid; ours is exact for all p ∈ (0,1)); R4: positive controls (the published disproofs of patterns (2.18), (2.21), (2.28), (2.29), (2.31) are detected by our uniform test) |
| implementation | `DEEP_DIVES/pilots/birnbaum/bi.py` (exact integer polynomials, python-flint; ≻c by exact evaluation at 1/2; ≻u by exact real-root counting on (0,1)); `bi_count.py` (independent run-length counting DP at p = 1/2); `test_conjectures.py` (range driver) |
| hardware | 4 vCPU Intel Xeon @ 2.10 GHz, 15 GB RAM |
| software | Python 3.11.15, python-flint 0.9.0, mpmath (for printing Examples 1 and 3 at 15 digits); verifiers of PS-A01 use PARI/GP 2.15.4 and Node v22.22.2 |
| seeds | none (deterministic, exhaustive) |
| tolerances | none: all comparisons are exact (integers / rationals / exact root counting) |
| runtime | R3: 125,934 checks in about 1 minute (`run_k3-8.log`: k = 3..8; `run_k9-20_f10.log`: k = 9..20, 47 s) |

## Results

* **R1.** `python3 bi.py` prints I(5) = 0.000681024823548003 and I(3) = 0.000867389958418203 for k = 4, n = 11, p = 0.01.
  These agree with the thesis' printed 0.0006810248 and 0.0008673900 to every printed digit.
* **R2.** For k = 14, n = 92, p = 0.03, `bi.py` gives I(42) = 4.92933311635455e−5 and I(43) = 4.93310049193217e−5.
  When checked on 2026-09-27 (before 11:00 UTC) these agreed with the thesis' printed values; see the deep dive.
  The printed digits are to be re-quoted from the thesis in the manuscript.
* **R3.** 125,934 exact checks, 0 failures. This reproduces "no counterexample in the tested range". Our checks are
  exact for every p ∈ (0,1), which is stronger than a 0.01 grid.
* **R4.** All five published disproofs are flagged: each has 1–2 roots of I(i) − I(j) in (0,1). The disproofs had been
  obtained by the original authors, and flagging them shows the uniform test can detect a failure. The run was
  interactive on 2026-09-27 and is recorded in the deep dive. A committed script that re-runs these controls from the
  pattern statements is an open item (`ATTACK_PLAN.md`).

## Cross-implementation agreement

* `bi.py` against `bi_count.py`: 8,815 (n, k, i) cases at p = 1/2, 0 disagreements.
* `bi.py` against brute-force enumeration of all 2^n states for small n: agreement.
* All 24,476 failures of (2.34) found for k ≤ 12 were re-checked by a third method (the rational recursion at p = 1/2,
  `verify_fail_strict.py`): all are strict.
* The 38 smallest-n certificates for k = 3..40 were re-checked by three standalone verifiers in Python, PARI/GP and
  Node. They use three different formulas for the counting sequence. See `ACTIVE_PROJECTS/PS-A01_birnbaum_234/`.

## Discrepancies

None in the reproduced quantities.

One caution for the manuscript: our range convention (the first half, n ≥ 2i, strict inequality at p = 1/2) is taken
from the thesis §2.1. The original 2002 paper, which we have not read, must be checked for the same convention.

## Trust assessment

High. The exact machinery reproduces the published values and the published "no counterexample" finding in the
published range, and it detects the published disproofs.

The failures of (2.34) lie entirely outside Yao's range (n ≤ 10k+1). They do **not** lie outside the range Yao
attributes to Chang et al. (3 ≤ k ≤ 8, n = 60, 70, …, 200). For every k = 3..8 some failing n is a multiple of 10 in
that set:
* k = 3: 80, 90;
* k = 4: 80–120;
* k = 5: 100–150;
* k = 6: 120–180;
* k = 7: 140–200;
* k = 8: 170–200.

At those n the relative BI gaps are at most 2.4e−14 for k = 3, 4 and far smaller for k ≥ 5. That is at or below the
resolution of double precision, so a floating-point computation would plausibly not see them. Whether Chang et al.
evaluated (2.34) at those n, and in what arithmetic, can only be settled by reading their paper. The manuscript must
not guess.
