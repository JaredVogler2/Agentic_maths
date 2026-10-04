# Nondegenerate 4 × 6 bimatrix games have at most 29 Nash equilibria

DRAFT, 2026-10-04 (run claude/jolly-faraday-ydip6g). **Proposed result pending independent expert review and
specialist bibliographic confirmation.** Private; not for circulation without the owner's decision (brief §3.4).
Authors: to be decided by the owner (AI systems cannot be authors).

Claim tags: [PROVED] = written proof in this note, from published theorems; a fully expanded proof is in `THEOREM_PROOF.md`; [CERT] = computationally certified (two
independent exact or exactly-checked implementations, negative controls); [PUB] = taken from a published result.

## Abstract
Ickstadt, Theobald and von Stengel [S1] determined the maximum number of Nash equilibria of nondegenerate 4 × 5
bimatrix games (17) and conjectured (their Conjecture 16) that for even d and n the maximum for d × n games is attained
by dual cyclic best-response polytopes with the swap labelling. We show that the maximum for nondegenerate 4 × 6 games
is 29, so Conjecture 16 holds for (d, n) = (4, 6). The proof applies the stable-set bound of [S2] to every
combinatorial type of simple 4-polytope with 10 facets, using Firsching's classification of the 162,004 simplicial
4-polytopes with 10 vertices [S3].

## 1. Result
Conventions as in [S1, §2.1]: a d × n game (A, B) is nondegenerate if no mixed strategy has more pure best responses
than the size of its support; P = {x ∈ R^d : x ≥ 0, Bᵀx ≤ 1} after making payoffs positive; "equilibria" are completely
labelled vertex pairs, including the artificial equilibrium (0, 0); Nash equilibria are the others.

**Theorem.** Every nondegenerate 4 × 6 (equivalently 6 × 4) bimatrix game has at most 29 Nash equilibria, and there
is a nondegenerate 4 × 6 game with exactly 29. [upper bound: PROVED modulo CERT step and PUB inputs; lower bound: PUB
[S1, Thm 8 and (16)], re-verified CERT]

**Corollary.** Conjecture 16 of [S1] holds for (d, n) = (4, 6), in the sense that the maximum is attained by
P = C4(10)^Δ, Q = C6(10)^Δ with the swap labelling. Also the conjecture stated after [S1, Thm 10] holds for n = 6.
(Uniqueness of the maximizer is not claimed; see §5.)

Previously known: 29 ≤ M(4,6) ≤ 33 (lower bound [S1, (16)] with k = 3; upper bound from the Upper Bound Theorem,
(n² + 5n + 4)/2 = 35 equilibria [S1, §5.1], and parity [S1, Prop. 2(a)], giving at most 34 equilibria).

## 2. Proof architecture

**Step 1 (reduction to simple 4-polytopes with at most 10 facets).** [PROVED, from PUB S2 Lemma 3] Add a sufficiently large scalar to every entry of each payoff matrix; this preserves all best responses and nondegeneracy and gives B > 0. Then P is full-dimensional because a sufficiently small strictly positive vector satisfies every inequality strictly, and bounded because B_ij x_i ≤ (Bᵀx)_j ≤ 1. Nondegeneracy is equivalent to no x ∈ P having more than 4 labels [S1 p.7; S2 Lemma 3(b)]. Hence P is a simple 4-polytope, and every redundant inequality is never binding [S2 Lemma 3(c)]. Thus P has f ≤ 10 facets.

**Step 2 (f ≤ 9).** [PROVED, from PUB UBT] By the Upper Bound Theorem [S1 Thm 1] P has at most g(4,5) = 27 vertices.
In a nondegenerate game each equilibrium uses a distinct vertex of P [S1 p.8], so there are at most 27 equilibria,
hence (parity) at most 26 equilibria and 25 Nash equilibria.

**Step 3 (f = 10).** [PROVED from PUB S2 Thm 3 + PUB S3 + CERT] The combinatorial dual of P is a simplicial 4-polytope with 10 vertices, i.e. one of the 162,004 combinatorial types of [S3]; the graph of P is the facet-ridge graph of that dual polytope. By the stable-set bound [S2 Thm 3], the game has at most 2k equilibria (artificial one included), where k is
the largest size of two disjoint stable sets of equal size in that graph. Computation (§3): k ≤ 15 for all 162,004
types, with k = 15 for exactly 3 types. Hence at most 30 equilibria, i.e. at most 29 Nash equilibria.

**Step 4 (construction).** [PUB S1 Thm 8; CERT] The dual cyclic swap game of [S1, Thm 8] with ℓ = 2, k = 3 has
σ(2,3) + σ(1,2) = 25 + 5 = 30 equilibria. An explicit rational payoff pair (moment curve t = 1, …, 10) is given in
`findings/F03_4x6-maximum-29/game_4x6_29eq.txt`; two independent exact enumerators find exactly 29 Nash equilibria,
|V(P)| = 35, |V(Q)| = 50, and exact nondegeneracy over all relevant constraint subsets.

## 3. Computational dependency (exactly what is checked by computer)
Input: Firsching's realizations `polytopalsimplicialspheres10_4` (github.com/mo271/polytope-data, release v1.0;
SHA-256 of the decompressed file 9a770e15…7442a, recorded in `work/A2_stable_set_4x6/data_manifest.sha256`), one
rational point set per type.

Certified facts [CERT]:
1. Each of the 162,004 point sets is in convex position and its hull is a simplicial 4-polytope; facets computed by
   exact integer (GMP) orientation of all 252 five-point subsets, with Euler characteristic, ridge and 4-regularity
   checks (implementation B). Implementation A: float convex hull, every facet of the 30,911 types with ≥ 32 facets
   re-checked with exact rationals. The two facet-count histograms agree exactly.
2. The 162,004 combinatorial types are pairwise distinct (canonical forms; implementation B). With [S3]'s count this
   shows the file contains every type once.
3. No facet-ridge graph has two disjoint stable sets of size 16. Implementation A: CP-SAT (OPTIMAL status asserted,
   witnesses re-checked) for ≥ 32 facets, plus a CaDiCaL SAT encoding (UNSAT for all 30,911); types with ≤ 31 facets
   are covered by 2k ≤ |V|. Implementation B: solver-free test over all 162,004 types (remove |V| − 2k vertices, test
   bipartiteness and balanced 2-colourability). Both: k = 15 attained by exactly 3 types.
4. Controls: the same pipelines reproduce [S1]'s statistics for 4-polytopes with 8 facets (max bound 16, 3 types) and
   9 facets (max 20, 39 types); random-graph brute-force comparisons; mutated polytopes and games are rejected.

Not machine-checked: the reduction (Steps 1-3), [S2 Thm 3], the completeness of [S3]'s classification. No
DRAT/LRAT proof log was produced for the SAT step (independent solver-free agreement is offered instead).

## 4. Reproducibility
- `python3 findings/F03_4x6-maximum-29/verify_game.py` (~1 s): lower bound.
- `bash findings/F03_4x6-maximum-29/verify_upper_bound.sh` (~10 min, 2 cores; downloads and hash-checks the data):
  implementation A.
- `bash red_team/run_red_team.sh` (~10 min, 2 cores; gcc + GMP): implementation B, shares no code with A.
Data and code availability: all scripts in the repository; Firsching's data are public (licence not yet checked; we
only download and hash them).

## 5. Limitations
- The result is one finite case; 4 × n for n ≥ 7, 5 × 6 and 6 × 6 stay open. For 4 × 7 the method needs a
  classification of simplicial 4-polytopes with 11 vertices, which is not available.
- The method is that of [S1, proof of Thm 9], applied one size up; the only new observation is that at 4 × 6 the
  bound for P alone is already tight, so no labelling search and no 6-polytope data are needed.
- Uniqueness: three combinatorial types of P (including C4(10)^Δ) have stable-set bound 30; whether the other two
  admit a 30-equilibrium game is open. So "only dual cyclic pairs attain 29" is not claimed.
- Blind replication and hostile internal referee checks have been completed, but all remain AI-generated and therefore correlated evidence. Independent human expert review and specialist bibliographic confirmation remain pending.

## 6. Draft AI-use disclosure
"The computations, code and a first draft of this note were produced by an AI system (Anthropic Claude, used as an
autonomous research agent) working from the published papers [S1, S2] and public data [S3]. The idea of applying the
stable-set bound to the 10-vertex classification was generated by the AI system. [Human author(s)] checked [to be
completed: which steps] and take responsibility for the content. Independent verification: [to be completed]."
(Wording to be adapted to the venue's policy; the owner decides authorship.)

## References
[S1] C. Ickstadt, T. Theobald, B. von Stengel, Equilibrium numbers in non-square bimatrix games, arXiv:2609.24878v1
(2026). [S2] C. Ickstadt, T. Theobald, B. von Stengel, A stable-set bound and maximal numbers of Nash equilibria in
bimatrix games, Math. Oper. Res. (2025), doi:10.1287/moor.2024.0809; arXiv:2411.12385v3. [S3] M. Firsching,
Realizability and inscribability for simplicial polytopes via nonlinear optimization, Math. Program. 166 (2017)
273-295; data at firsching.ch/polytopes. Further: Keiding (1997), McLennan-Park (1999), Quint-Shubik (1997), von
Stengel (1999), as cited in [S1].
