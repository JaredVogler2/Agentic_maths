# PS-A01 red-team replication (conjecture (2.34), Lin/Con/k/n:F, Birnbaum importance at p = 1/2)

Written on 2026-09-27 by the red-team agent from the problem statement only, before reading any project code or the
proof draft. Python 3.11, standard library plus `mpmath` (only in the two exploratory scripts marked below). All
verdicts about (2.34) use exact integer or `fractions.Fraction` arithmetic.

## How I(i) is computed (three independent ways)

Components 1..n, x_j = 1 working. The F system fails iff some k consecutive x_j = 0. I_n(i) = dR/dp_i at p = 1/2.

| method | where | idea | used for |
|---|---|---|---|
| A. definition | `rt_bi.py: bi_bruteforce_general`, `bi_bruteforce_half` | enumerate all 2^n states; R is affine in p_i, so the exact symmetric difference quotient is the derivative (checked with two step sizes); integer form sum phi(x)(2x_i - 1) at p = 1/2 | n <= 16 |
| B. counting DP | `rt_bi.py: bi_dp_numerator` | transfer-matrix DP over the current run of failures, with x_i forced to 1 and to 0; no product formula | all five claimed witnesses, n_min scans for k = 3, 4, 5, ceil-reading witnesses |
| C. closed form | `rt_bi.py: bi_closed_numerator` | 2^(n-1) I_n(i) = 2 N(i-1) N(n-i) - N(n), N(m) = number of 0/1 strings of length m with no k zeros in a row | large scans (k = 3..40) |

A = B = C was checked on 680 cases (k = 2..6, n <= 16, all i); A = weighted DP for general p on 405 cases; B = C on
670 larger cases; the G system has the same BI at p = 1/2 (k = 2..4, n <= 13).

## Files

| file | purpose | runtime |
|---|---|---|
| `rt_bi.py` | library: the three BI methods, (2.34) violation search (`half="floor"`: n >= 2i; `half="ceil"`: i <= ceil(n/2)), witness checker | – |
| `rt_run_checks.py` → `rt_run_checks.log` | cross-validation; the five witnesses (closed form and DP); k = 3, n = 71 exhaustive; mutation tests; DP-only n_min for k = 3, 4, 5; ceil-reading witnesses; G system | ~10 s |
| `rt_scan.py` → `rt_scan_k2_12.log`, `rt_scan_k3_12_long.log`, `rt_scan_k13_40.log`, `rt_scan_ceil_k2_40.log` | smallest failing n per k and the n above it that do NOT fail | ~30 s each |
| `rt_scan_selected.py` → `rt_scan_selected.log` | hole scan up to n_min + 3000 for k = 13, 20, 30, 40 | ~2 min |
| `rt_nmin_table.py` → `rt_nmin_table.log` | n_min for k = 3..40 under both first-half readings, compared with the project certificates (read-only) | ~40 s |
| `rt_attack_project_verifiers.py` → `rt_attack_project_verifiers.log` | runs the project's `certify.py`, `certify.mjs`, `certify.gp` on 14 mutated certificates and one mixed file, in a temporary directory (project files are not modified) | ~10 s |
| `rt_float_detectability.py` → `rt_float_detectability.log` | would double precision have seen the violations in the range Chang et al. reportedly computed (k = 3..8, n = 60, 70, ..., 200)? | ~5 s |
| `rt_interpretation_checks.py` → `rt_interpretation_checks.log` | (A) narrow reading (i in the same k-interval as tk+1); (B) explicit Binet coefficients C_j = y_j^k / psi'(y_j) (mpmath, exploratory); (C) signs of e(3t) (mpmath, 200 digits, exploratory); (D) exact onsets and exceptions of I_n(floor(n/2)) < I_n(3t+1), k = 3, n <= 600 | ~1 min |
| `rt_binet_explore.py` → `rt_binet_explore.log` | exploratory (mpmath, not a certificate): subdominant root, k·arg mod 2π, signs of the Binet error at N-index tk | ~5 s |
| `rt_min_t.py` → `rt_min_t.log` | smallest t occurring in any violation, k = 3..12, n <= 1200 (answer: t >= 9 always) | ~2 min |

Run everything from this directory: `python3 rt_run_checks.py && python3 rt_scan.py 2 40 300 floor && python3
rt_scan.py 2 40 300 ceil && python3 rt_nmin_table.py && python3 rt_attack_project_verifiers.py` (the last one needs
`node` and `gp`).

## Results in one paragraph

All five claimed witnesses are strict reversals I_n(i) < I_n(j) (closed form and DP agree): log10 of the relative gap
(I(j) − I(i))/I(j) is −13.71 (k = 3), −13.83 (4), −15.97 (5), −44.19 (12), −463.53 (40). Under the reading n >= 2i,
k = 3 has no violation for n <= 71 (145 pairs checked at n = 71) and the smallest failing n for every k = 3..40
equals the project's certificates. Under the reading i <= ceil(n/2), which Yao 2011 states in the same paragraph, the
smallest failing n is smaller for 14 of the 38 values of k (k = 3: n = 65, witness (i, j) = (33, 31); n = 71 also fails
with (36, 34)). For k = 11 the failing set is not an interval: n = 257..269 have no violation (reading n >= 2i).
k = 2 has no violation for n <= 4000 under both readings. All mutants are rejected by our checker and by the three
project verifiers.
