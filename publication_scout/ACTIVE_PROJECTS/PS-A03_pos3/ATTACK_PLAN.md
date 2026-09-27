# ATTACK_PLAN — PS-A03 (PoS of 3-player undirected Shapley network design games)

Prompt §11 requires at least three substantially different strategies and a verifier before any large search.
Status as of 2026-09-27 ~13:40 UTC (this session). Budget used: about 2.1 CPU-hours on at most 2 cores.

| # | strategy | method | status / outcome |
|---|---|---|---|
| 0 | Verifier first | third independent exact checker `verify/check3.py` (BFS paths + subset-DP path count, scaled-integer arithmetic, Dreyfus–Wagner Steiner forest, Bellman–Ford best responses); mutation tests `verify/mutation_tests.py` | **done**: agrees with both pilot checkers on every instance; 32 mutation checks, 0 failures; a divisibility assertion caught (and we fixed) a scaling bug for rational costs before any result depended on it |
| A | Systematic cost-space search over small topologies | all connected graphs with 4–6 vertices (`networkx.graph_atlas_g()`), all 3-player terminal assignments up to automorphism, dominated cases removed (57 / 882 / 16,526 instances for n = 4 / 5 / 6); per instance: random patterns, first-leaf DFS, LP polish, hill climbing, polish; integer rounding; exact certification (check3 in the loop, pilot `pos_exact` as second checker for the table) | **done** (1.0 s per instance for n ≤ 5, 0.1 s for n = 6). This is a heuristic: it misses the known 1.5737 optimum on the DFKM topology (finds 1.5384 there), so its values are lower values only. Maxima of certified values: n = 4: 299997/200000 (≈ 3/2), n = 5: 1.538433, n = 6: see README |
| B | Pattern-space branch and bound | fix target equilibrium N and optimum O; every cheaper profile needs "not cheaper" or one strictly improving deviation (margin d); lazy disjunctions, DFS branch and bound with LP bounds, valid potential cuts cost(N) ≤ Φ(P) (the root bound then equals 286/175 up to the margin); warm-started HiGHS (`code/fastroot.py`); symmetry reduction | **done for K5** (covers every graph on ≤ 5 vertices): P3+K2, P4, triangle terminal structures fully resolved at margin 10^-5, max 1.5737497 (P3+K2), nothing above 1.5737 for P4 and triangle; star / double+K2 / doubleP3 structures: 152 / 122 / 257 patterns unresolved at 300 nodes. **n = 6, all target equilibria:** all 2,907 instances with ≤ 7 edges (24 patterns unresolved, 0 leaves); 2,361 of the 3,859 instances with 8 edges (15-minute cap; 4,391 unresolved, 0 leaves); top-40 of the screen (8 unresolved, 0 leaves). **Partial for K6** (direct-edge target only): unresolved patterns remain, and a sanity check shows the DFS does not reach a known leaf on K6 within 20,000 nodes, so K6 results are weak evidence |
| C | Exact suprema of patterns and parametric families | exact rational solution of the pattern LP as x(δ) = x0 + δ·x1 from the optimal active set; exact verification of the whole game on (0, δ0] with common witnesses (`code/exact_family.py`) | **done** for the best patterns. DFKM topology family: sup = 1451/922 ≈ 1.5737527. 8-edge graph on 5 vertices (DFKM's own (N, O) pattern up to symmetry, completed by one chord): sup = **4819/3062 ≈ 1.5738080**. A second 7-edge graph has the same limit 1451/922. Members at δ = 10^-4, 10^-6, 10^-8, 10^-12 are certified by three checkers |
| D | Structural analysis / gadgets | compare best instances; mechanism (tight constraints) `code/analyze_family.py` | **done** for the two families (README §4); composing the Fig. 2(a) POPoS instance with gadgets was not attempted (K6 B&B too weak to explore it) |
| E | Upper-bound side (Q2) | read Bilò–Bove (2011) in full; inequalities valid for all NE but not implied by potential minimality | not in this run. Observation: our root LP with potential cuts reproduces 286/175 as the root bound of the DFKM pattern, consistent with DFKM Thm 5 |
| F | k = 4, 5 tables (Q3) | same pipeline with k = 4, 5 | not in this run |

## Kill / stop criteria (from the deep dive)

1. Prior-art collision (a k = 3 lower bound ≥ 9554/6071 in the literature) → stop or reframe. Not checked beyond the deep
   dive in this run.
2. **Systematic search over ≤ 6 vertices cannot exceed ≈ 1.58 → stop the k = 3 attack and decide with a human whether a
   short note is worth submitting.** Status: **met**. The best value found is 4819/3062 ≈ 1.57381 (supremum of an
   explicit family); nothing above 1.5738 was found on ≤ 6 vertices. For ≤ 5 vertices this is backed by a numerically
   exhaustive B&B for three of the seven terminal structures (plus a proof for one, and small unresolved remainders
   for three). For 6 vertices it is heuristic.
3. Model difference raised by an AGT expert → re-verify. Not triggered.
4. Checker disagreement → stop and audit. Not triggered (0 disagreements on all certified instances).
