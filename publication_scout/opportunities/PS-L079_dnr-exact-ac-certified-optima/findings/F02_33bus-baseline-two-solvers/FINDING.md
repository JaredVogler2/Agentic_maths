# F02 33-bus baseline reproduced: 50,751 radial configurations, two independent load flows agree

Opportunity: PS-L079 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
On MATPOWER case33bw (37 branches, constant-power loads, slack 1.0 p.u.): (i) the graph has exactly 50,751 spanning
trees (all 435,897 5-subsets tested by union-find; equals the Kirchhoff matrix-tree determinant computed with exact
integer Bareiss elimination); (ii) a backward/forward sweep (pure-Python complex) and a polar Newton-Raphson on Ybus
(numpy) give the same ranking; the top-10 losses agree to 1e-6 kW, and over all 44,635 trees where both converge,
max |NR - BFS| = 2.1e-7 kW; (iii) float optimum {7,9,14,32,37} 139.551347 kW, runner-up {7,9,14,28,32} 139.978169 kW,
base {33..37} 202.677126 kW. Empirical (floating point) reproduction of known values.

## Evidence
`work/A1_enum33/enumerate.log`, `bfs33.log`, `nr33.log`, result files `bfs33.json`, `nr33.json`, `trees33.json`.
50-digit mpmath BFS for 6 configurations: `verification/published_configs33.log`.

## Verification
Two implementations with different algorithms and code paths (they share only the case parser
`work/common/mpcase.py`); a third (mpmath 50-digit BFS, `verification/hp_bfs.py`) for spot checks. Comparison convention
(corrected after red team): `verification/lb_vs_nr.py` counts a tree only if LB > NR + 1e-9 kW, which gives 3,226 trees;
a direct comparison of the stored floats (LB > NR) gives 12,613 trees. Both conventions give the same maximum excess,
3.48e-7 kW (relative <= 2e-10). These trees, where the
float NR loss lies below the rigorous lower bound, were arbitrated with the
50-digit BFS: the NR float value is the inaccurate one (for example {9,19,21,22,26}: NR 2207.912048681, 50-digit 2207.912049052,
LB 2207.912049052). The red team's independently written LB agrees with the 50-digit sweep to about 20 significant
digits on the two worst trees (`red_team/replication/rt_hp_vs_lb.log`). Blind red-team replication
(`red_team/replication/rt_replicate33.log`): same tree set (435,897 subsets, 50,751 trees, exact Fraction determinant),
44,635 sweep-converged trees, and the same top 10 and base case to 6 decimals. Agent-only checks: correlated
verification caveat.

## Novelty
Reproduces S1 Table 1 values to 2-3 decimals. Novelty class (§10): rediscovery (baseline reproduction).

## Caveats and open questions
Third-decimal differences from S1 (base 202.670 vs 202.677) unexplained (data variant?).

## Provenance
PS-L079 deep-dive agent, run claude/jolly-faraday-03q2px, 2026-10-03. Reproduce: see `reproduction/REPRODUCTION.md`.
Disclosure status: private.

## Promotion
Not promoted.
