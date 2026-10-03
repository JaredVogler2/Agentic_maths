# F01 Exact-rational counterexamples to the transient orderings (display (1), line 1) for k = 2, 3, 4

Opportunity: PS-L021 · Date found: 2026-10-02 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
Setting (Chen & Whitt, preprint "Applying optimization theory…", 4 Apr 2021, Sect. 2): GI/GI/1, W_0 = 0, Lindley
recursion; F in P_2(1, c², [0, M]); F_0 = {0: c²/(1+c²), 1+c²: 1/(1+c²)}; F_u = {1 − c²/(M−1): (M−1)²/(c²+(M−1)²),
M: c²/(c²+(M−1)²)}. Display (1), line 1, asserts E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k] for all G, all
1 <= n <= ∞ and all k >= 2. **Computationally certified (exact rational arithmetic): both inequalities fail at finite n.**

| id | side violated | n | k | c² | M | ρ | G (service pmf) | F (interarrival pmf) | exact values |
|---|---|---|---|---|---|---|---|---|---|
| C1 | upper | 2 | 2 | 1/10 | 6/5 | 9/10 | {0: 1/5, 9/8: 4/5} | F_A = {2/5: 5/23, 7/6: 18/23} | E[W_2(F_A)^2] = 50453/264500 > E[W_2(F_0)^2] = 22771/121000 (gap 163767/64009000 ≈ 2.56e−3, 1.36 %) |
| C2 | lower | 2 | 2 | 1/10 | 6/5 | 9/10 | {0: 1/5, 9/8: 4/5} | F_B = {1/5: 5/37, 9/8: 32/37} | E[W_2(F_B)^2] = 257421/1369000 < E[W_2(F_u)^2] = 9321/49000 (gap 7341/3354050 ≈ 2.19e−3, 1.15 %) |
| C3a | upper | 2 | 3 | 1/10 | 7/5 | 9/10 | {27/50: 19/55, 109/100: 36/55} | F_C = {0: 511/5661, 51/50: 50/459, 111/100: 800/999} | 1926546038567/10771326225000 > 409097853/2287656250 (rel. 1.7e−4) |
| C3b | upper | 3 | 4 | 1/10 | 7/5 | 9/10 | as C3a | F_C | 176140975801063605109/402444753214185000000 > 19338100179071/44289025000000 (rel. 2.4e−3) |
| C4 | lower | 3 | 3 | 1/10 | 7/5 | 19/20 | {77/100: 39463/44250, 39/20: 43/500, 431/100: 1963/88500} | {6/25: 5/754, 19/25: 255/416, 7/5: 353/928} | 3.24423… < E[W_3(F_u)^3] = 3.24562… (exact fractions in `verify_transient.out`) |

Side remarks (exact, same files):
* In C1/C2 the two extremal laws themselves are out of order: E[W_n(F_u,G)^2] > E[W_n(F_0,G)^2] for n = 2..6
  (`work/A1_exact_lindley/table_n6.txt`), so no F can satisfy both sides' intended roles.
* F_C (C3) violates the upper side for k = 2, 3, 4 at every n = 3..6 and the violation grows with n (table_n6.txt);
  see F02 for n = ∞.
* Robustness: C1 and C2 still violate after replacing F and G by laws with **continuous densities** that keep all
  constraints (G' positive on (0, 9/5), F' in P_2(1,1/10,[0,6/5])), by an exact perturbation bound
  (`smoothing_bound.out`). So the failure is not an artefact of atoms.

## Evidence
`certificates.json` (the five instances), `verify_transient.out` (exact values), `cross_impl_ABC.out`.
Search provenance: float screens `work/A1_exact_lindley/screen.py` (seeds 1, 2, 3; 3000/3000/6000 random instances
with 3-point F and 1–3-point G, n <= 4, k = 2..4), exact two-point grid searches `search2pt.py`, `search_lower.py`,
rationalisation `rationalize.py`. Mechanism: `work/A3_theory/NOTES.md` §2 and `stationarity.py` (F_0 is not even a
first-order stationary point in instance C1).

## Verification
* Three exact implementations agree on all 15 numbers (5 certificates × F, F_0, F_u): A = distributional Lindley
  recursion (Fractions), B = pathwise Lindley over the joint support (Fractions), C = reversed max-of-partial-sums over
  the joint support (sympy Rationals, separate file written from the definitions) — `cross_impl_ABC.out`.
* Negative controls: n = 1 versions show no violation (n = 1 is a theorem, F03); mutated F fails P_2 membership.
* Monte Carlo (2e7 paths per law, PCG64 seeds documented): C1 gap z = 17.7, C2 gap z = 16.7; all MC estimates within
  2.4 SE of the exact values; C3a/C3b/C4 gaps are too small for MC to resolve (z = 2.1, 1.0, −0.1) — consistent but
  not confirming (`monte_carlo_results.json`).
* Caveat: all checks were written by the same agent session (correlated verification); no human has checked them.

## Novelty
The 2022 correction (read in full) gives a counterexample only to Lemma 5 (a two-variable ordering), not to
Theorems 1–3, and calls the theorems conjectures. Semantic Scholar lists 15 citing records of the 2021 paper; no title
or available abstract claims a counterexample (2026-10-02). NOT read: the published 2021 paper (exact hypotheses of
Theorems 1–3), the 2022 "extremal cumulants" working paper, the 2021b working paper, Yan Chen's thesis, van Eekelen &
van Leeuwaarden (2022). Until those are read this is not a novelty claim. See `../../literature/SOURCES.md`.

## Caveats and open questions
* The test is against display (1) as restated in the 2021 preprint (W_0 = 0, bounded support). If the published
  Theorems 1–3 carry extra hypotheses (e.g. on G's density shape, or only n = ∞), C1–C4 may fall outside them; the
  smoothing bound and F02 cover the two most likely restrictions (densities; steady state).
* Lines 2 (G-extremals) and 3 (joint) of display (1) were not tested.
* Theorem 2 of 2021a (k = 1, n = ∞, G completely monotone) was not tested.

## Provenance
Found 2026-10-02 by an agent session (Daily Autonomous Discovery Program, PS-L021). Reproduce:
`python3 verification/verify_transient.py` (seconds). Owner direction: none beyond the program brief.

## Promotion
Not promoted.
