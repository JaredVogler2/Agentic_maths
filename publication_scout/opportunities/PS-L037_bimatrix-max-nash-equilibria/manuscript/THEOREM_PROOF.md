# PS-L037 — self-contained theorem proof

**Status:** candidate computer-assisted theorem; pending independent human expert review and specialist bibliographic confirmation.  
**Claim:** every nondegenerate 4 × 6 bimatrix game has at most 29 Nash equilibria, and 29 is attained.

This note isolates the mathematical reduction from the finite computation. Facts imported from the literature are marked **PUB**; finite statements verified by repository code are marked **CERT**.

## Theorem

Let ((A,B)) be a nondegenerate (4\times6) bimatrix game. Then it has at most 29 Nash equilibria. There exists a nondegenerate (4\times6) game with exactly 29 Nash equilibria.

### Published inputs

1. **Best-response polytope model and nondegeneracy — PUB.** After adding a sufficiently large constant to every entry of each player's payoff matrix, which does not change either player's best-response correspondence, assume (A,B>0). For the row player's best-response polytope
   [
   P=\{x\in\mathbb R^4:x\ge0, B^Tx\le\mathbf 1\},
   ]
   nondegeneracy is equivalent to no point of (P) carrying more than four labels. Consequently (P) is simple, and a redundant defining inequality is never binding. These are the statements used from Ickstadt–Theobald–von Stengel [S1, §2.1] and [S2, Lemma 3].

2. **Stable-set bound — PUB.** For a nondegenerate game, let (G(P)) be the graph of (P). If (k(P)) is the largest integer for which (G(P)) contains two disjoint stable sets of equal cardinality (k(P)), then the total number of completely labelled equilibria, **including** the artificial equilibrium ((0,0)), is at most (2k(P)) [S2, Theorem 3].

3. **Classification — PUB.** There are exactly 162,004 combinatorial types of simplicial 4-polytopes with 10 vertices [Firsching 2017]. The public data file used here contains 162,004 rational realizations.

4. **Lower-bound construction — PUB.** The dual-cyclic swap construction of [S1, Theorem 8 and equation (16)] gives 30 completely labelled equilibria at ((d,n)=(4,6)), hence 29 Nash equilibria.

### Lemma 1 — geometry of (P)

After the payoff shift above, (P) is a bounded, full-dimensional simple 4-polytope with at most ten facets.

**Proof.** The origin satisfies all six inequalities (B^Tx\le\mathbf1) strictly. A sufficiently small vector with all four coordinates positive satisfies all ten inequalities strictly, so (P) has nonempty four-dimensional interior. Because every entry of (B) is positive, for every coordinate (i) and every column (j),
[
0\le B_{ij}x_i\le (B^Tx)_j\le1,
]
hence (x_i\le1/B_{ij}); thus (P) is bounded. There are four nonnegativity inequalities and six payoff inequalities. By the published nondegeneracy lemma, (P) is simple and any redundant inequality is never binding. Therefore the actual number (f) of facets satisfies (f\le10). ∎

### Lemma 2 — the case (f\le9)

If (P) has at most nine facets, the game has at most 26 Nash equilibria (in fact parity improves this to 25).

**Proof.** The combinatorial dual of a simple 4-polytope with (f\le9) facets is a simplicial 4-polytope with at most nine vertices. By the Upper Bound Theorem, the number of vertices of (P) is at most the number of facets of the cyclic 4-polytope with nine vertices,
[
f_3(C_4(9))=\frac{9(9-3)}2=27.
]
Every completely labelled equilibrium uses a distinct vertex of (P); in particular the number of Nash equilibria is at most (|V(P)|-1\le26), because one vertex is used by the artificial equilibrium. The standard parity theorem would force the total equilibrium count to be even and hence at most 26, i.e. at most 25 Nash equilibria, but that sharpening is not needed. ∎

### Lemma 3 — the case (f=10)

If (P) has ten facets, the game has at most 29 Nash equilibria.

**Proof.** The combinatorial dual (P^*) is a simplicial 4-polytope with ten vertices. Therefore its combinatorial type is one of Firsching's 162,004 types. Vertices of (P) correspond to facets of (P^*), and two vertices of (P) are adjacent exactly when the corresponding facets of (P^*) meet along a ridge. Hence (G(P)) is the facet-ridge graph of the dual realization.

The finite verification establishes:

**CERT-1.** The downloaded file has exactly 162,004 entries. An exact GMP orientation checker verifies that every entry is a simplicial 4-polytope with ten vertices. Canonical-form comparison verifies that the 162,004 entries are pairwise non-isomorphic. Combined with the published classification count, the file contains every combinatorial type exactly once.

**CERT-2.** For every one of these 162,004 facet-ridge graphs, (k(P)\le15). For types with at most 31 facets this is immediate from (2k(P)\le|V(P)|\le31). All types with at least 32 facets were checked by an exact CP-SAT implementation and an independent CaDiCaL encoding; an independent red-team implementation recomputed all facets in exact GMP arithmetic and used a solver-free balanced-bipartite deletion test. No type admits two disjoint stable sets of size 16. Exactly three types admit two of size 15.

By the published stable-set theorem, the total number of equilibria, including ((0,0)), is at most (2k(P)\le30). Therefore the number of Nash equilibria is at most 29. ∎

### Lemma 4 — attainment

There is a nondegenerate 4 × 6 game with exactly 29 Nash equilibria.

**Proof.** This follows already from the published dual-cyclic swap construction [S1]. The repository additionally stores an explicit rational payoff pair. Two exact enumerators—support enumeration and best-response-polytope vertex enumeration—agree on exactly 29 Nash equilibria, and an exact nondegeneracy checker accepts the game. ∎

### Conclusion

Lemmas 2 and 3 give the universal upper bound 29; Lemma 4 attains it. Thus the maximum number of Nash equilibria of a nondegenerate (4\times6) game is 29. Transposing the two players gives the same result for (6\times4).

## What the computation proves, and what it does not

The computation proves only the finite graph statement (k(P)\le15) for every combinatorial type in the published ten-vertex classification and verifies the explicit lower-bound game. It does **not** prove the stable-set theorem or Firsching's classification theorem; those are published mathematical inputs.

The result confirms the ((4,6)) instance of [S1, Conjecture 16] in the sense that the published dual-cyclic swap construction attains the global maximum. It does not claim uniqueness of the maximizing polytope type or labelling.

## Reproduction

- Lower bound: `python3 findings/F03_4x6-maximum-29/verify_game.py`.
- Main finite upper-bound check: `bash findings/F03_4x6-maximum-29/verify_upper_bound.sh`.
- Independent exact red team: `bash red_team/run_red_team.sh`.
- Publication wrapper: `bash verification/verify_publication.sh`.

The public input is downloaded at runtime and hash-checked against `work/A2_stable_set_4x6/data_manifest.sha256`; the repository does not redistribute the classification file.

## References

[S1] C. Ickstadt, T. Theobald, B. von Stengel, *Equilibrium Numbers in Non-Square Bimatrix Games*, arXiv:2609.24878v1 (2026).  
[S2] C. Ickstadt, T. Theobald, B. von Stengel, *A Stable-Set Bound and Maximal Numbers of Nash Equilibria in Bimatrix Games*, Mathematics of Operations Research (2025), doi:10.1287/moor.2024.0809; arXiv:2411.12385v3.  
[S3] M. Firsching, *Realizability and inscribability for simplicial polytopes via nonlinear optimization*, Mathematical Programming 166 (2017), 273–295.
