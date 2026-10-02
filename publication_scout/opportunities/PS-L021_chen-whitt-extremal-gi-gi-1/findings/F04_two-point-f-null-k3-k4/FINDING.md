# F04 Null searches: no k = 3, 4 violation with two-point F at n = 2, 3; no steady-state upper violation with two-point F on a small grid

Opportunity: PS-L021 · Date found: 2026-10-02 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Documented null results over stated parametric classes (exact unless noted):
1. **Upper side, two-point F, k = 3, 4, n = 2, 3 (exact).** Class: c² ∈ {1/20, 1/10, 1/4, 1/2, 1, 2}; ρ ∈ {1/2, 4/5,
   9/10, 19/20}; G two-point with atoms g1 = ρ·{0, 1/10, 1/4, 1/2} and g2 = ρ·{21/20, 11/10, 5/4, 3/2, 2, 4} (mean ρ);
   F the two-point law in P_2(1,c²) with lower atom a ∈ {1/10, …, 9/10} (upper atom 1 + c²/(1−a)). 0 cases with
   E[W_n(F,G)^k] > E[W_n(F_0,G)^k] (`search_k34.txt`, script `work/A1_exact_lindley/search_k.py`).
   In contrast the same kind of grid gives many k = 2 violations (both sides), and 3-point F gives k = 3, 4 violations
   (F01). So for k >= 3 the violations found need a three-point F (or three-point G).
2. **Steady state, two-point F (float screen, stopped early).** 64 completed cases of the grid in
   `work/A2_steady_state/ss_screen.py` (c² ∈ {1/10, 1/4, 1/2, 1, 2}, first part of the M, ρ, G grid; F two-point with
   lower atom t·(1 − c²/(M−1)), t ∈ {1/2, 1}): 0 upper-side violations for k = 2, 3 (max relative excess over F_0:
   −8.96e−4); 12/64 show the known k = 1 failure (`ss_screen_log.txt`). Float only, partial grid.

## Evidence
Files in this folder and the scripts named above.

## Verification
Item 1 is exact (Fractions, implementation A). Item 2 is a float screen without certificates.

## Novelty
Not a novelty claim; recorded so later searches do not repeat these classes.

## Caveats and open questions
A null over a finite grid proves nothing outside it.

## Provenance
Agent session 2026-10-02 (PS-L021).

## Promotion
Not promoted.
