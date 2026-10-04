# F03 Nondegenerate 4 x 6 bimatrix games have at most 29 Nash equilibria, and 29 is attained

Opportunity: PS-L037 · Date found: 2026-10-04 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
Every nondegenerate 4 x 6 (equivalently 6 x 4) bimatrix game has at most 29 Nash equilibria, and an explicit
nondegenerate 4 x 6 game with exactly 29 Nash equilibria exists. Hence the maximum is 29, which equals the value
predicted by Conjecture 16 of arXiv:2609.24878 for (d, n) = (4, 6) (dual cyclic polytopes, swap labelling).
Status: computer-assisted proof, conditional on (i) the published stable-set bound (S2 Thm 3, MOR) and (ii) the
published completeness of Firsching's classification (S3: exactly 162,004 combinatorial types of simplicial
4-polytopes with 10 vertices). The data file itself is now certified by the red team (exact, simplicial, 162,004
pairwise distinct types). Red team 2026-10-04: SURVIVES (`red_team/RED_TEAM_2026-10-04.md`).

## Argument
1. Normalize payoffs to be positive (does not change equilibria); P = {x in R^4 : x >= 0, B^T x <= 1} is a bounded
   polytope with 10 inequalities. Nondegeneracy implies no point of P has more than 4 tight inequalities, so P is a
   simple 4-polytope and every inequality is either a facet or never tight (a valid inequality tight on a face of
   dimension <= 2 would give a vertex 5 tight inequalities). So P is a simple 4-polytope with f <= 10 facets.
2. f <= 9: by the Upper Bound Theorem P has at most g(4,5) = 27 vertices; total equilibria (incl. the artificial
   one) are at most the number of vertices, so <= 27, so <= 26 Nash equilibria.
3. f = 10: P is dual to a simplicial 4-polytope with 10 vertices, i.e. one of the 162,004 types of S3/S4. The vertex
   graph of P is the facet-ridge graph of the dual. By S2 Thm 3 the game has at most 2k equilibria (incl. the
   artificial one), k = max size of two disjoint equal-size stable sets of that graph.
   - Types with <= 31 facets (dual P with <= 31 vertices): 2k <= 31, hence 2k <= 30.
   - Types with 32-35 facets (30,911 types): computed k <= 15 for all (A2). Max 2k = 30, attained by 3 types.
   So total equilibria <= 30, i.e. at most 29 Nash equilibria.
4. Lower bound: `game_4x6_29eq.txt` (dual cyclic C4(10)^Δ / C6(10)^Δ, swap labelling of S1 Thm 8) has exactly 29
   Nash equilibria and is nondegenerate (exact, two implementations).

## Evidence
- Upper-bound computation: `work/A2_stable_set_4x6/` — hulls.py (facets via scipy hull, every facet of the 30,911
  types with >= 32 facets re-verified with exact Fraction determinants: 0 failures; ridge-in-exactly-two-facets
  asserted); stableset.py (CP-SAT, OPTIMAL status asserted, witness re-checked): `ssb_10facets_summary.out`,
  per-type list `ssb_10facets_per_polytope.txt`; facet-count histogram over all 162,004 types in `hulls.out`.
- Lower bound: `game_4x6_29eq.txt`, `verify_game.py` (prints 29/29, nondegenerate, 372 subsets).
- Reproduce: `bash findings/F03_4x6-maximum-29/verify_upper_bound.sh` (~10 min, 2 cores) and
  `python3 findings/F03_4x6-maximum-29/verify_game.py` (~1 s).

## Verification
- Second implementation of the computational step (`indep_sat_check.py`): graph built directly from facet
  intersections (|F∩G| = 3), SAT (CaDiCaL 1.5.3 via python-sat, sequential-counter cardinality) asks for two disjoint
  stable sets of size 16: UNSAT for all 30,911 types (`indep_sat_K16_all.out`). Positive control: size 15 SAT for
  the 3 types with bound 30 (`indep_sat_K15_positive_control.out`).
- Baseline control: the same pipeline reproduces S1's 4x5 statistics (max 20, 39 types) and 4x4 (max 16, 3 types) (F02).
- Completeness controls (discovery's own, still unfinished; superseded by the red-team check below): `check_all_hulls.py` (exact verification of every facet of all 162,004 hulls +
  closed-pseudomanifold check, certifying that types reported with <= 31 facets really have <= 31) and
  `distinct_types.py` (the 162,004 entries are pairwise non-isomorphic, so with S3's count the file contains every
  type) were written but killed unfinished after ~34 CPU-min each (time cap). Until they pass, F03 rests on float
  hull counts for the 131,093 types with < 32 facets and on the file containing no duplicate types.
- Facet-count histogram (int, all 162,004): 431 types with 35 facets = the 431 neighborly 4-polytopes with 10
  vertices on Firsching's page (consistency check).
- Red team 2026-10-04 (`red_team/`, no discovery code used): exact GMP chirotope facets for all 162,004 entries (0
  flagged, histogram identical to the float one), solver-free pair test (remove |V|-2k vertices, balanced bipartite
  check): k=16 for 0 types, k=15 for exactly i190611/i202437/i242395; 162,004 pairwise distinct canonical forms;
  29-equilibrium game re-verified by own vertex-pair enumerator; negative controls rejected (68 graph controls, 6
  mutated polytopes, 2 mutated games). Reproduce: `bash red_team/run_red_team.sh` (~10 min, 2 cores).
- Blind replication 2026-10-04 (`../../replication/BLIND_2026-10-04/REPORT.md`): an agent that did not read this folder downloaded Firsching's data itself (github.com/mo271/polytope-data v1.0, sha256 recorded), wrote its own exact GMP hull and branch-and-bound plus a CP-SAT ILP (87,015/87,015 agreement), and found max bound 30 for exactly the same 3 types; its own swap-labelled C4(10)^Δ/C6(10)^Δ game has 29 Nash equilibria. Final number 29.
- Statement fidelity (`../../expert_review/STATEMENT_FIDELITY.md`): F03 answers the 4×6 (and 6×4) question exactly; S1 never names 4×6 as open — the [29,33] range is derived; the lower bound 29 is already published (S1 Thm 8, eq. (16)), so only the matching upper bound is new.
- All checks agent-written: correlated verification. Theorem 3 and the reduction (steps 1-2) are not machine-checked.

## Novelty
Searched (2026-10-04): S1 full text (does not state the 4 x 6 maximum; states Conjecture 16, and that it is
"near-impossible to prove" in general), arXiv listing for later versions/papers, one web search. The method is S1's
own (proof of Thm 9) applied one size up; the observation that the P-side bound alone is already tight at 4 x 6
(no labelling search, no 6-polytope data needed) is not stated in S1.
Novelty class (§10): new result (a new exact value), pending red team and expert review; methodologically a direct
continuation of S1, so a short note or a contribution to the authors is the realistic venue.

## Caveats and open questions
- Depends on S3's published count (162,004 types); the file's 162,004 entries are exact, simplicial and pairwise
  non-isomorphic (red team).
- Float convex hulls were used only to propose facets; the red team's exact recomputation confirms every facet count.
- Statement fidelity (red team): confirms S1 Conjecture 16 at (4,6) only in the reading "the maximum is attained by
  the dual-cyclic swap game"; uniqueness is not addressed (F04).
- The 3 types with bound 30 include C4(10)^Δ (`which_is_cyclic.out`); whether the other two admit 30 equilibria is
  open (F04).
- Priority risk: the S1 authors can reproduce this in minutes with their pipeline.

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04, autonomous run (AI-core; no owner input yet). Private; nothing disclosed.

## Promotion
Not promoted (owner decision on whether to contact the S1 authors or write a note).
