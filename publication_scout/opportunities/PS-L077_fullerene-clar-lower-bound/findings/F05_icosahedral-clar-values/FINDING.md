# F05 Clar numbers of the icosahedral fullerenes GC_{h,k}(C20) for v ≤ 1040: C80 is the only icosahedral counterexample

Opportunity: PS-L077 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` for the exact values with v ≤ 380 and for the lower bounds; `OBSERVED_PATTERN` for the trend · Track(s): P, O

## Claim
Computationally certified. Take the 21 icosahedral fullerenes GC_{h,k}(C20), h ≥ k ≥ 0, T = h²+hk+k² ≤ 52 (v = 20T ≤ 1040).
1. **Lower bounds (all 21):** C(G) ≥ C_wit, where C_wit is given by a Clar cover that an independent checker verified
   edge by edge. For every graph except C20 and C80, C_wit > (v−20)/10, and the margin grows with v (from 2 at v = 140 to
   about 46 at v = 1040). So **no icosahedral fullerene with 140 ≤ v ≤ 1040 is a counterexample.** The icosahedral
   counterexample C80 (deficit 2) is isolated.
2. **Exact values (v ≤ 380 and v = 540):** C = 0, 8, 4, 14, 24, 36, 28, 40, 48, 84 for (h,k) = (1,0), (1,1), (2,0), (2,1),
   (3,0), (2,2), (3,1), (4,0), (3,2), (3,3). Each upper bound is a certificate in exact rational arithmetic: an LP dual
   (LP_EXACT) or a branch-and-bound tree whose leaves are all exact dual or Farkas certificates (BB_EXACT).
3. **A short proof for C80:** C(C80 Ih) ≤ 4 follows from the 12 pentagon parity constraints alone. The LP dual is
   π = +1/2 on the 20 vertices that lie on no pentagon, π = −1/2 on the 60 pentagon vertices, and multiplier 1 on each
   pentagon cut. In words: every hexagon of C80 contains exactly 2 of the 20 non-pentagon vertices. Each pentagon has
   5 vertices, and a hexagon meets it in 0 or 2 of them, so a Clar cover matches at least one spoke edge per pentagon
   (12 spokes in all). Each spoke uses one non-pentagon vertex. Hence 2k + 12 ≤ 20, so k ≤ 4.

| (h,k) | T | v | Aut order | C (witness) | certified UB | (v−20)/10 | (v−20)/10 − C | certificate | solvers |
|---|---|---|---|---|---|---|---|---|---|
| (1,0) | 1 | 20 | 120 | 0 | 0 | 0 | 0 | LP_EXACT | HiGHS 0, CP-SAT 0 |
| (1,1) | 3 | 60 | 120 | 8 | 8 | 4 | −4 | LP_EXACT | HiGHS 8, CP-SAT 8 |
| (2,0) | 4 | 80 | 120 | **4** | 4 | 6 | **+2** | LP_EXACT | HiGHS 4, CP-SAT 4 |
| (2,1) | 7 | 140 | 60 | 14 | 14 | 12 | −2 | LP_EXACT | HiGHS 14, CP-SAT 14 |
| (3,0) | 9 | 180 | 120 | 24 | 24 | 16 | −8 | LP_EXACT | HiGHS 24, CP-SAT 24 |
| (2,2) | 12 | 240 | 120 | 36 | 36 | 22 | −14 | LP_EXACT | HiGHS 36, CP-SAT 36 |
| (3,1) | 13 | 260 | 60 | 28 | 28 | 24 | −4 | BB_EXACT (31 259 nodes) | HiGHS 28 opt; CP-SAT 28 feasible |
| (4,0) | 16 | 320 | 120 | 40 | 40 | 30 | −10 | BB_EXACT (2 371 nodes) | HiGHS 40 opt; CP-SAT 40 feasible |
| (3,2) | 19 | 380 | 60 | 48 | 48 | 36 | −12 | BB_EXACT (2 957 nodes) | HiGHS 48 opt; CP-SAT 48 feasible |
| (4,1) | 21 | 420 | 60 | 62 | ≤ 64 (LP) | 40 | −22 | ONE_SOLVER | HiGHS 62 opt |
| (5,0) | 25 | 500 | 120 | 62 | ≤ 70 (LP) | 48 | −14 | ONE_SOLVER | HiGHS 62 opt |
| (3,3) | 27 | 540 | 120 | 84 | 84 | 52 | −32 | LP_EXACT | HiGHS 84 |
| (4,2) | 28 | 560 | 60 | 72 | ≤ 80 (LP) | 54 | −18 | ONE_SOLVER | HiGHS 72 opt |
| (5,1) | 31 | 620 | 60 | 84 | ≤ 90 (LP) | 60 | −24 | ONE_SOLVER | HiGHS 84 opt |
| (6,0) | 36 | 720 | 120 | 108 | ≤ 114 (LP) | 70 | −38 | ONE_SOLVER | HiGHS 108 opt |
| (4,3) | 37 | 740 | 60 | 102 | ≤ 110 (LP) | 72 | −30 | ONE_SOLVER | HiGHS 102 opt |
| (5,2) | 39 | 780 | 60 | 120 | ≤ 124 (LP) | 76 | −44 | ONE_SOLVER | HiGHS 120 opt |
| (6,1) | 43 | 860 | 60 | ≥ 116 | ≤ 130 (LP) | 84 | ≤ −32 | LOWER_ONLY | HiGHS time limit, bound 122 |
| (4,4) | 48 | 960 | 120 | 152 | ≤ 154 (LP) | 94 | −58 | ONE_SOLVER | HiGHS 152 opt |
| (5,3) | 49 | 980 | 60 | ≥ 136 | ≤ 150 (LP) | 96 | ≤ −40 | LOWER_ONLY | HiGHS time limit, bound 143 |
| (7,0) | 49 | 980 | 120 | ≥ 140 | ≤ 150 (LP) | 96 | ≤ −44 | LOWER_ONLY | HiGHS time limit, bound 146 |
| (6,2) | 52 | 1040 | 60 | ≥ 148 | ≤ 160 (LP) | 102 | ≤ −46 | LOWER_ONLY | HiGHS time limit, bound 154 |

"≤ n (LP)" is the certified exact-rational LP bound (with cuts) when it is not tight. "ONE_SOLVER" means that HiGHS
reports "Optimal", which is not a certificate. Full machine table: `work/A4_families/results/ico_table.md`; raw records
`results/ico.jsonl`.

Observed pattern (not proved): the (h,0) chamfer family has deficits +2, −8, −10, −14, −38, ? for h = 2..7. The
deficit (v−20)/10 − C decreases roughly like −v/15 over the whole icosahedral series. Non-leapfrog, chiral members
have the lowest Clar numbers for their size (for example (3,1), v = 260, has C = 28, below C = 36 of (2,2) at v = 240).

## Evidence
* Construction: `work/A4_families/goldberg.py` (Goldberg–Coxeter transform written from scratch: Eisenstein-lattice
  triangles glued along the dual triangulation, exact integer arithmetic). Validation for every graph: cubic,
  Euler characteristic 2, 12 pentagons, v/2 − 10 hexagons, map-automorphism count (120 for achiral, 60 for chiral, as
  expected for all 21).
* Controls (`work/A4_families/controls_gc.out`, 33 checks, all pass): GC_{1,1}(C20) has the C60-Ih spiral. GC_{2,0}(C20)
  has the canonical spiral of 80:31924 (1 8 10 12 14 16 28 30 32 34 36 42) and is VF2-isomorphic to the F01
  certificate graph. C180 = GC_{3,0} equals the leapfrog of C60, and C240 = GC_{2,2} equals the leapfrog of C80. GC_{2,0}
  applied twice equals GC_{4,0}. The Aut orders are right for (3,1), (3,2), (4,1), (5,0).
* Solvers: HiGHS MIP (`clar_mip.py`) and CP-SAT (`clar_tools.py`, in a subprocess) on the Hansen–Zheng exact-cover model
  with pentagon odd-set rows.
* Upper-bound certificates: `lp_cert.py` (LP with {0,1/2}-Chvátal–Gomory cuts from unions of ≤ 3 faces; duals
  rationalised; bound evaluated with `fractions.Fraction`). `bb_cert.py` (own LP branch-and-bound; every leaf an exact
  dual or Farkas certificate). Stored in `work/A4_families/certs/ico_*.{lp,bb}.json.gz`. Graphs and witnesses:
  `work/A4_families/graphs/ico_*.json`.

## Verification
* Witnesses: checked by `clar_tools.check_witness` (networkx faces) at run time, and again by `verify_certs.py`.
* Upper bounds: re-checked by `work/A4_families/verify_certs.py`. It imports none of the solver or certificate code. It
  recomputes faces with networkx, recomputes every cut coefficient from its vertex set, checks that the tree's
  branching covers {0,1}^N, and re-evaluates every leaf bound exactly (`verify_certs_round1.out`). All checked
  certificates pass. The large BB trees ((3,1), (4,0), (3,2)) were re-checked last; see that file for the final
  count.
* For v ≤ 240, three solvers agree as well (LP certificate, HiGHS, CP-SAT). C(C60) = 8 matches the literature value
  already used as a control in F01. C(C80) = 4 matches F01 (three solvers, from buckygen's copy of the graph).
* Correlated-evidence caveat: one agent built every tool. The LP/BB certificates make the upper bounds independent of
  solver trust, but not of the shared Clar-cover model (the checker re-derives that model from the definition).

## Novelty
Not searched specifically in this session. Clar numbers of small icosahedral fullerenes (C60, C80, C140, C180, C240)
are UNVERIFIED_FROM_MEMORY: they probably appear in chemistry papers on Clar/Fries structures of icosahedral
fullerenes (for example work by Fowler, Myrvold et al. and by Ahmadi et al.). Exact certified values up to v = 380,
and the 3-line pentagon-parity proof of C(C80) ≤ 4, were not seen in the sources read for F01. Novelty class:
stronger or certified verification (values), possibly new result (v ≥ 260). Needs a literature check before any claim.

## Caveats and open questions
* (4,1), (5,0), (4,2), (5,1), (6,0), (4,3), (5,2), (4,4): the values are HiGHS "Optimal" only. (6,1), (5,3), (7,0),
  (6,2): lower bounds only. None of this affects the conjecture conclusion, which needs only the lower bounds.
* Pentagon-only LP duals certify every case with v ≤ 240 (12 cuts). Which icosahedral families have tight
  pentagon-LP bounds is open.

## Provenance
PS-L077 A4 discovery agent, 2026-10-03 (branch claude/jolly-faraday-9dbplb), AI-core. Reproduce:
`cd work/A4_families && python3 run_ico.py 52 && python3 verify_certs.py` (about 2 CPU-h). Private.

## Promotion
Not promoted. It supports the "C80 is an isolated small-size effect" paragraph of the PS-L077 note.
