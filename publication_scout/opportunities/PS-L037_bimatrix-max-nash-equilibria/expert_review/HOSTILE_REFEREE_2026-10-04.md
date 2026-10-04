# PS-L037 hostile referee report — 2026-10-04

**Target:** `manuscript/THEOREM_PROOF.md` and F03.  
**Stance:** assume the claimed value 29 is false and try to locate the first invalid implication.  
**Verdict:** **SURVIVES_WITH_FIXES.** No theorem-breaking gap found. Three exposition/logic ambiguities were found and are resolved in the revised proof: bounded/full-dimensional normalization is explicit; “polar” is replaced by “combinatorial dual”; and total equilibria are separated from Nash equilibria in the (f\le9) branch.

This is an AI referee from the same broad model family as the discovery work. It is adversarial internal verification, not independent human peer review.

## Objection ledger

| # | attack | verdict | resolution |
|---|---|---|---|
| R1 | Can payoffs be made entrywise positive without changing equilibria or nondegeneracy? | resolved | Add one scalar constant to every entry of each player's matrix. Expected payoffs shift by a strategy-independent constant, so best responses, supports and degeneracy are unchanged. |
| R2 | Is (P=\{x\ge0:B^Tx\le1\}) actually bounded and 4-dimensional? | resolved | With (B>0), each coordinate satisfies (x_i\le1/B_{ij}). A sufficiently small strictly positive vector makes every inequality strict, so the interior is nonempty. |
| R3 | Could a redundant payoff inequality bind on a lower-dimensional face and therefore invalidate “≤10 facets”? | resolved by published input | S2 Lemma 3(c), under nondegeneracy, states that redundant inequalities are never binding; the proof now cites this rather than silently re-proving it. |
| R4 | The draft called the ten-facet dual a “polar,” but the displayed (P) has the origin as a vertex, not an interior point. | **fix required** | Use “combinatorial dual.” A geometric polar can be formed after translating an interior point, but no polarity coordinates are needed. |
| R5 | Does the (f\le9) branch use the correct 4-polytope UBT number? | resolved | A simplicial 4-polytope on 9 vertices has at most (f_3(C_4(9))=9(9-3)/2=27) facets, hence the simple dual has at most 27 vertices. |
| R6 | Off-by-one: are 27 vertices a bound on Nash equilibria or on total equilibria? | **fix required** | State the safe argument: completely labelled equilibria inject into vertices of (P), one of which is artificial, so Nash ≤26. Parity sharpens to 25 but is unnecessary. |
| R7 | Does the stable-set theorem count Nash equilibria only? | resolved | S2's convention includes the artificial equilibrium in “equilibria”; Theorem 3 bounds that total by (2k). Thus (2k\le30) gives Nash ≤29. |
| R8 | Is the graph used by the computation the same graph required by S2 Theorem 3? | resolved | Vertices of the simple polytope (P) correspond to facets of its simplicial combinatorial dual; adjacency in (P) is ridge adjacency of those facets. The implementation uses exactly that graph. |
| R9 | Does “162,004 records” prove classification completeness? | resolved conditional on PUB S3 | Exact checking establishes 162,004 valid, pairwise non-isomorphic rational realizations. Firsching's published theorem states there are exactly 162,004 combinatorial types. The combination gives completeness. The classification theorem itself remains a published dependency. |
| R10 | Could float Qhull have missed facets in the easy (\le31)-facet cases? | resolved | The independent red team recomputed facets for all 162,004 realizations using exact GMP orientation tests and reproduced the complete histogram. |
| R11 | Could CP-SAT or the SAT encoding silently return a false upper bound? | resolved | CP-SAT optimal witnesses are checked; CaDiCaL independently tests the size-16 decision; a third implementation uses no SAT/MIP solver and tests balanced bipartite deletions. All agree. |
| R12 | For graphs with ≤31 vertices, why is (k\le15) automatic? | resolved | Two disjoint stable sets of size (k) contain (2k) distinct vertices. Hence (2k\le|V|\le31), so integral (k\le15). |
| R13 | Is the lower bound novel or dependent on a reconstructed game that could be wrong? | resolved | Novelty is not claimed for the lower bound: S1 already gives 30 total equilibria at ((4,6)). The stored rational game is only an exact reproducibility witness. |
| R14 | Is nondegeneracy of the witness checked strongly enough? | resolved | The exact checker enumerates relevant constraint subsets, and an independent red-team vertex-pair implementation agrees. |
| R15 | Does “Conjecture 16 holds for (4,6)” overclaim uniqueness? | resolved with wording constraint | Use only “the maximum is attained by the dual-cyclic swap construction” or “the (4,6) case holds.” Do not claim unique maximizer or Conjecture 15. |
| R16 | Is 6×4 genuinely equivalent? | resolved | Swap the players and transpose both payoff matrices; this bijects equilibria and preserves nondegeneracy. |
| R17 | Could later work already contain the exact value 29? | not closed at level 7 | Current arXiv/web audit on 2026-10-04 found no such statement, but specialist bibliographic checking remains a level-8 human gate. |
| R18 | Does the proof depend on unlicensed redistribution of Firsching's data? | resolved for verification | The gate downloads the public release and checks its SHA-256; no data file is redistributed in this repository. Licence/publication-distribution review remains a packaging issue, not a theorem issue. |

## Referee reconstruction of the core implication

Take an arbitrary nondegenerate 4×6 game. Normalize payoffs positive. Its row-player best-response polytope is a simple bounded 4-polytope with at most ten facets.

- If it has at most nine facets, UBT gives at most 27 vertices, already below the target.
- If it has ten facets, its combinatorial dual lies in the complete 162,004-type ten-vertex simplicial classification.
- For every such type, the exact finite computation gives no two disjoint equal stable sets of size 16.
- S2 Theorem 3 therefore gives at most 30 total equilibria.
- Removing the artificial equilibrium leaves at most 29 Nash equilibria.
- S1 constructs 30 total / 29 Nash equilibria.

I do not see a missing case after the three fixes above.

## Required fixes before level 7

1. Replace the loose “polar” wording by “combinatorial dual.”
2. Make positivity, boundedness and full dimensionality explicit.
3. Correct the (f\le9) counting sentence and keep total-equilibrium versus Nash-equilibrium conventions explicit.
4. Remove stale text saying ladder level 5 has not been reached.
5. Keep the classification theorem and stable-set theorem visibly marked as published dependencies rather than “machine checked.”

With those incorporated, the internal level-7 criterion (written proof + hostile referee) is met. Human expert review is still mandatory before any solved/new/public claim.
