# ATTACK_PLAN — PS-A02 (Chen–Whitt display (1), k ≥ 2)

| # | strategy | method | status / outcome |
|---|---|---|---|
| A | Random exact search | random 3-point laws on rational lattices; float lattice screening; exact re-check (`cw_search.py`, `cw_verify.py`, `cw_breakdown.py`) | done: violations of (a) and (b) on both sides for every n = 2..8, none at n = 1 |
| B | First-order optimality test (LP) | exact lattice gradients of E[W_n^k] in F and in G at the conjectured extremal pairs; moment-constrained LP (HiGHS proposes, rationals certify); exact confirmation at a finite step (`cw_stationarity.py`, `cw_certificates.py`) | done: (F_0, G_u) is not stationary in 90 of 2,088 configurations and (F_u, G_0) in 394 of 2,226; all six inequalities fail at finite n; 15 curated certificates |
| C | Rigorous steady state | Wiener–Hopf root formula for lattice random walks with Arb root isolation (`cw_steady_exact.py`); screening with large-n gradients (`cw_steady_stationarity.py`); GP polroots cross-check | **done for all six inequalities** at n = ∞ (k = 2, 3). Certified cases: 124 for (a)-upper with G = G_0; 73 for the upper pair and 32 for the lower pair (searches stopped once sufficient); Table 2 laws re-derived exactly (`cw_steady_targeted.py`) |
| D | Mechanism / analytic family | n = 2: E[W_2^k] is a quadratic form in each law; explicit piecewise-polynomial formula for two- and three-point laws; aim: an explicit parametric family of counterexamples (e.g. the "matched atom" family, where G shares the lower atom of F_u) with a symbolic sign proof | **done** for (b)-lower: exact heavy-traffic violation intervals, e.g. ρ ∈ (251/343, 1) (`mechanism/`); other inequalities not attempted |
| E | Continuous (density) versions | smooth the lattice counterexamples (mix with narrow uniform kernels) and re-check with a quadrature- or simulation-free method (discretisation bounds) | not started; needed only if a referee argues the theorems meant densities |
| F | Independent replication | GP brute-force transient and GP polroots steady state (`verify/verify_cw.gp`) | done: 17/17 finite (exact brute force) and 132/132 steady-state certificates verified |

## Kill / reframe criteria

1. The exact hypotheses of Theorems 1 and 3 in Chen & Whitt (2021a) exclude our laws. Examples: densities required, the
   same M for F and G, or a restriction on (c_a², c_s², ρ). If so, reframe the result as "the natural extension is
   false" or rebuild the counterexamples inside the hypotheses (strategy E).
2. Yan Chen's dissertation (2022) or a later paper already gives counterexamples. Then the result is at best a note
   with certified steady-state examples; decide with a human.
3. A disagreement between independent implementations. None so far.
