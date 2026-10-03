# F03 Naive McCormick + HiGHS cannot close the gap even on the 5-atom P1 SrTiO3 instance (negative)

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
On SrTiO3_1 (P1, g=4: 192 binaries, ~18k product variables), HiGHS 1.15.1 with the exact sign-aware McCormick
linearisation finds the optimal allocation (-158.41966621 eV) but after 500 s (1 thread, 1229 nodes) its dual bound
is only -397.18 eV (gap 151%). Gurobi 9.5 (nonconvex MIQP) certified this instance in 3.7 s (ipcsp summary).
Observed for one instance, one formulation, one seed.

## Evidence
`work/A3_highs_orbit_ip/run_P1_g4.out`, `result_P1_g4.json`.

## Verification
Primal value checked against F01 (exact match). Dual-bound weakness is a solver observation, not a theorem.

## Novelty
Novelty class (§10): new result (minor, negative; consistent with arXiv:2604.23921 where even Gurobi fails on P1 at Z>=8).

## Caveats and open questions
Scope (red team 2026-10-03): this is a statement about one P1 formulation with one open solver. It does NOT show that
open tools cannot reach the published certification range in symmetric settings: exhaustive orbit enumeration
certifies the hardest symmetric published rows in seconds (F07). The original PARK reason that leaned on F03 was
withdrawn.
Not tried: translation symmetry breaking (fix one ion), RLT/clique cuts, CP-SAT with integerised objective, SCIP's
native quadratic handling. Any open-solver programme in P1 needs these; symmetry-constrained instances (F02) are easier.

## Provenance
Run claude/jolly-faraday-rc4neg, 2026-10-03. Private.

## Promotion
Not promoted.
