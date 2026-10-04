# PS-L017 reproduction (§9.1)

**Source and version.** S1: S. Gawiejnowicz, W. Kurc, "New results for an open time-dependent scheduling problem",
J. Scheduling 23(6):733-744 (2020), doi:10.1007/s10951-020-00662-7, CC BY 4.0. PDF from https://d-nb.info/1217407707/34,
sha256 fe98043878512626089ffe7e2fb9824418903eda48e3fe896f24c8f8d02137ee (copy: `literature/gk2020_CC-BY.pdf`).

**What was reproduced.**
1. Examples 1-5 (S1 Sec. 6), in full: the optimal total completion times (exact for Examples 1-3; Examples 4-5 are
   printed to 7 significant digits and agree at that precision, exact values 802,256,260,296,011,006,014 and
   23,112,226,885,971,486,920,103,464), both printed optimal sequences, the claim that these two (a mirror pair) are the
   optimal sequences (we find exactly two optimal V-shapes in each example, and by brute force over all 9! orders
   exactly two optimal orders in Example 1), |V_I| (128; 8,192; 16,384; 8,192; 16,384) and |V_II| (20; 1,066; 2,060;
   1,214; 3,380). All 5 x 5 numbers agree.
2. Properties 1-3 and Theorem 1(i) (1 < m < n) on 430 random instances by brute force over all orders (N <= 9 jobs),
   Theorem 3(i) bounds for every V_II member and every optimum on 990 instances (exact integer comparison of
   u^(n-m) < v^m and u^(m-1) < v^(n-m+1)); no violation.
3. Table 1 (average r_II over random instances) can only be checked in distribution, since S1's instances are not
   published: 21 of 22 cells are consistent with uniform sampling from {1..99} or {2..99}; the cell n = 12, k = 15
   (12.51) is not (finding F03).

**Implementations.**
- `verification/pdef.py` (Python 3.11, exact int/Fraction; definition level: recurrence (1) of S1; brute force over all
  permutations; V_II via the printed formulas (17)/(18), literally).
- `work/A1_exact_enum/venum.c` (C, gcc 13.3 -O2, unsigned __int128 with a pre-flight overflow guard
  N^2 * prod b_j < 2^125.5; scaled integers K_j = D^j C_j for rational a = b/D; V_II via direct re-evaluation of the
  two swaps of the minimum with its neighbours - a different test from the printed formulas).
- Cross-check driver `work/A1_exact_enum/crosscheck.py`; outputs `crosscheck_small.txt`, `crosscheck_large.txt`.
- Example re-check from the definition only: `verification/verify_examples.py` -> `verify_examples_output.txt`.

**Hardware / runtime.** Shared 4-CPU container, at most 2 cores used. Examples: < 0.1 s in C, 2.2 s in Python.
Cross-checks: about 10 CPU-minutes in total (dominated by the Python brute force).

**Seeds.** crosscheck seeds 1, 2, 3 (N = 4..8, brute force), 11 (N = 9, brute force), 12-16 (N = 10..16);
Table 1 seeds 20261004, 777, 4242, 4343.

**Exact-arithmetic policy.** Every acceptance (optimal value, optimality, |V_II|, Theorem 3 bounds, P4) is decided in
exact integers or Fractions. Floating point appears only in reported ratios (gaps, r_II percentages) and Monte Carlo
p-values, which are not acceptance tests for exact claims.

**Discrepancies.**
- Example 2 prints "a◦ = (15, 13, . . . , 2)"; read as (15, 14, ..., 2) (|P(a◦)| = 14! is printed). Typo.
- The examples' "n" counts all coefficients including a_0 (Example 1: n = 9, |P(a◦)| = 8!), unlike Sec. 1 (jobs
  J0..Jn). Table 1 uses the examples' convention (row parity pattern reproduced).
- Theorem 3 is stated for any V-shaped schedule, but the bounds hold only under (17)/(18) (V_II); e.g. the increasing
  order (2, 3, ..., 9) behind a_0 = 10 is V-shaped with m = 1 < d_n = 1.92. Statement-level imprecision; the proof is
  for V_II and we found no V_II member violating the bounds.
- Table 1 components are drawn from {1, ..., 99}, which allows a = 1 (alpha = 0), outside the model; both pools tested.
- Table 1, n = 12, k = 15 (finding F03).

**Strength.** Strong enough to trust extensions: two independent implementations agree on 990 instances (0
disagreements), on all five published examples, and on the regular family up to N = 23 (Python) / 27 (C).
Correlated-verification caveat: both implementations were written by the same agent in one session.
