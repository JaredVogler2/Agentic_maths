# F06 Goldberg–Coxeter transforms GC_{2,0} and GC_{1,1} of all fullerenes with v ≤ 40 (and of the 8 F01 graphs) satisfy the bound, except C80 = GC_{2,0}(C20)

Opportunity: PS-L077 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` (196 exact values with witness + exact-rational upper-bound certificate, and witness lower bounds for all 208) · Track(s): P, O

## Claim
Computationally certified. Let S be the 92 fullerenes with 20 ≤ v ≤ 40 (all isomers, buckygen 1.1) together with the
8 F01 counterexamples.
1. For every G ∈ S with v(G) ≤ 40: GC_{1,1}(G) (leapfrog, 3v vertices) satisfies C ≥ (v'−20)/10 with margin ≥ 19/5.
   GC_{2,0}(G) (4v vertices) satisfies C ≥ (v'−20)/10 with margin ≥ 2/5, except GC_{2,0}(C20) = C80 Ih (C = 4 < 6).
2. For the 8 F01 counterexamples, GC_{2,0}, GC_{1,1} and GC_{2,1} all satisfy the bound with margin ≥ 22/5. The
   transforms destroy the deficit: for example 44:38 (C = 2) → GC_{2,0}: v = 176, C = 20 > 15.6.
3. Exact values: 196 of the 208 transforms have certified exact C. Of these, 171 are LP_EXACT and 25 are BB_EXACT:
   witness plus an exact-rational upper-bound certificate, both re-checked by the independent `verify_certs.py`.
   The 12 GC_{2,1}/GC_{2,0} images of F01 graphs with v > 200 have a witness, a HiGHS "Optimal" value and a certified LP upper
   bound (ONE_SOLVER).

Summary by source size (minimum C over all isomers of that size; the full 208-row table is in
`work/A4_families/results/gc_table.md`):

| transform | source v | # sources | v' | min C (graph) | max C | (v'−20)/10 | max deficit (v'−20)/10 − C | certificates |
|---|---|---|---|---|---|---|---|---|
| GC_{2,0} | 20 | 1 | 80 | 4 (C80 Ih) | 4 | 6 | **+2** | LP_EXACT 1 |
| GC_{2,0} | 24 | 1 | 96 | 8 | 8 | 38/5 | −2/5 | LP_EXACT 1 |
| GC_{2,0} | 26 | 1 | 104 | 10 | 10 | 42/5 | −8/5 | LP_EXACT 1 |
| GC_{2,0} | 28 | 2 | 112 | 12 | 12 | 46/5 | −14/5 | LP_EXACT 2 |
| GC_{2,0} | 30 | 3 | 120 | 12 | 13 | 10 | −2 | BB 1, LP 2 |
| GC_{2,0} | 32 | 6 | 128 | 12 | 14 | 54/5 | −6/5 | BB 1, LP 5 |
| GC_{2,0} | 34 | 6 | 136 | 14 | 16 | 58/5 | −12/5 | BB 1, LP 5 |
| GC_{2,0} | 36 | 15 | 144 | 16 | 20 | 62/5 | −18/5 | BB 1, LP 14 |
| GC_{2,0} | 38 | 17 | 152 | 16 | 20 | 66/5 | −14/5 | BB 2, LP 15 |
| GC_{2,0} | 40 | 40 | 160 | 16 | 20 | 14 | −2 | BB 10, LP 30 |
| GC_{1,1} | 20 | 1 | 60 | 8 | 8 | 4 | −4 | LP 1 |
| GC_{1,1} | 24 | 1 | 72 | 9 | 9 | 26/5 | −19/5 | BB 1 |
| GC_{1,1} | 26 | 1 | 78 | 11 | 11 | 29/5 | −26/5 | LP 1 |
| GC_{1,1} | 28 | 2 | 84 | 11 | 12 | 32/5 | −23/5 | BB 1, LP 1 |
| GC_{1,1} | 30 | 3 | 90 | 12 | 13 | 7 | −5 | LP 3 |
| GC_{1,1} | 32 | 6 | 96 | 13 | 14 | 38/5 | −27/5 | BB 1, LP 5 |
| GC_{1,1} | 34 | 6 | 102 | 14 | 15 | 41/5 | −29/5 | LP 6 |
| GC_{1,1} | 36 | 15 | 108 | 15 | 16 | 44/5 | −31/5 | BB 1, LP 14 |
| GC_{1,1} | 38 | 17 | 114 | 16 | 17 | 47/5 | −33/5 | LP 17 |
| GC_{1,1} | 40 | 40 | 120 | 16 | 18 | 10 | −6 | BB 4, LP 36 |

| F01 source (C) | GC_{1,1}: v, C, cert | GC_{2,0}: v, C, cert | GC_{2,1}: v, C (witness), LP UB |
|---|---|---|---|
| 44:38 (2) | 132, 19, LP | 176, 20, BB | 308, 38, ≤ 42 |
| 62:1824 (4) | 186, 28, LP | 248, 32, LP | 434, 58, ≤ 61 |
| 68:6331 (4) | 204, 32, LP | 272, 32, ONE_SOLVER (LP ≤ 36) | 476, 62, ≤ 68 |
| 72:10482 (5) | 216, 32, LP | 288, 40, LP | 504, 68, ≤ 72 |
| 74:13295 (5) | 222, 33, LP | 296, 40, ONE_SOLVER (LP ≤ 41) | 518, 69, ≤ 74 |
| 74:13492 (5) | 222, 34, LP | 296, 39, LP | 518, 69, ≤ 74 |
| 78:22010 (5) | 234, 35, LP | 312, 40, ONE_SOLVER (LP ≤ 42) | 546, 73, ≤ 79 |
| 80:31924 (4) | 240, 36, LP | 320, 40, BB in F05 (= GC_{4,0}(C20)) | 560, 72, ≤ 80 |

Observed pattern (EXPERIMENTAL_SIGNAL, not a claim): among GC_{2,0} images the minimum Clar number stays close to
the bound for small v (margins 2/5, 6/5, 2 at v' = 96, 128, 160). Spot checks of longer GC_{2,0} sequences
(GC_{2,0} of the (5,0) nanotubes, v' = 80..320, and of the C24-based d = 6 spiral family, v' = 96..432; HiGHS values,
`work/A4_families/logs`, not certified) show the margin growing: C = 4, 12, 16, 24, 28, 36, 40 against bounds
6, 10, 14, 18, 22, 26, 30. So GC_{2,0} does not appear to generate an infinite counterexample family.

## Evidence
`work/A4_families/run_gc.py` → `results/gc.jsonl` (one record per transform: source, spiral, Aut order, solver
statuses, witness size, certified UB, certificate type). Graphs and witnesses `graphs/gc*.json`, certificates
`certs/gc*.json.gz`. Construction and controls as in F05 (`goldberg.py`, `controls_gc.out`: GC_{1,1}, GC_{2,0} and
GC_{2,1} of every isomer with v ≤ 30 give fullerenes of the right size with consistent Aut orders).

## Verification
Witness check (networkx faces, edge by edge) and an exact-rational upper-bound certificate for each LP/BB value; both
were re-checked by the independent `verify_certs.py` (`verify_certs_round1.out`). Solver agreement (HiGHS and CP-SAT,
v ≤ 200) is a third, weaker, check. Correlated-evidence caveat: one agent wrote the transform, the solvers and the
checker. The transform itself is validated by the controls, not by an external implementation.

## Novelty
Not searched. GC transforms are standard (Dutour Sikirić–Deza). Clar numbers of leapfrogs are studied in the
literature (UNVERIFIED_FROM_MEMORY). Novelty class: stronger or certified verification at most. Negative result for
the "infinite family" question.

## Caveats and open questions
Only GC_{2,0}, GC_{1,1} (and GC_{2,1} for F01) were tested, with sources v ≤ 40.

## Provenance
PS-L077 A4 discovery agent, 2026-10-03, AI-core. Reproduce: `cd work/A4_families && python3 run_gc.py` (about 1 CPU-h).
Private.

## Promotion
Not promoted.
