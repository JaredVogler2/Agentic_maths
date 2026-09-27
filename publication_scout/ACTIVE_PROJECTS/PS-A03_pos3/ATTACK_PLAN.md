# ATTACK_PLAN — PS-A03 (PoS of 3-player undirected Shapley network design games)

Prompt §11 requires at least three substantially different strategies and a verifier before any large search.
Status column updated as the work proceeds (2026-09-27).

| # | strategy | method | status / outcome |
|---|---|---|---|
| 0 | Verifier first | third independent exact checker (different algorithms from both pilot checkers) plus mutation tests, before any search result is claimed | planned |
| A | Systematic cost-space search over small topologies | all connected graphs with 4–6 vertices (`networkx.graph_atlas_g()`), all 3-player terminal assignments up to automorphism (shared terminals allowed), reduction of dominated cases; float screening by random-start hill climbing on edge costs with a robustness margin; LP polish; integer rounding; exact certification by three checkers | planned |
| B | Pattern-space search (combinatorial, not cost-space) | fix the target equilibrium N and an optimal profile O; the remaining requirement "every profile cheaper than N has a strictly improving deviation" is a disjunction per profile; add the violated disjunctions lazily and choose one disjunct (greedy or random), i.e. a randomised dive in the branch-and-bound tree of the disjunctive program; every LP is linear in the edge costs | planned |
| C | Exact suprema of patterns and parametric families | for the best patterns: solve the pattern LP exactly (basis certificate in rationals), obtain the δ → 0 limit and a family c(δ) = c0 + δ·c1 whose PoS equals the LP value for all small δ > 0 (verified exactly over the ordered field Q(δ), δ infinitesimal) | planned |
| D | Structural analysis / gadgets | compare the best instances across topologies (which edges carry N and O, near-tight deviations, shared terminals); try to compose the POPoS instance of DFKM Fig. 2(a) (value 286/175 for the potential minimiser) with gadgets that destabilise its cheaper equilibria | planned |
| E | Upper-bound side (Q2) | read Bilò–Bove (2011) in full; look for inequalities valid for all NE but not implied by potential minimality | not in this run (paywalled source unread) |
| F | k = 4, 5 tables (Q3) | same pipeline with k = 4, 5 | not in this run |

## Kill / stop criteria (from the deep dive, still in force)

1. Prior-art collision: a source with a k = 3 lower bound `>= 9554/6071` → stop or reframe as k = 4, 5 only.
2. If the systematic search over all topologies with <= 6 vertices cannot exceed ≈ 1.58 (improvement < 0.01 over
   1769/1126), stop the k = 3 attack and decide with a human whether a short note is worth submitting.
3. A model difference raised by an AGT expert (walks, weak NE, mixed NE) → re-verify every instance under that model.
4. Any disagreement between the checkers on a claimed instance → stop and audit.
