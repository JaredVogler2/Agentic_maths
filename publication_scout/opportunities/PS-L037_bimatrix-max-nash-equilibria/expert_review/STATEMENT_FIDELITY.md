# PS-L037 F03 statement-fidelity check (brief §9.6, §11)

Date: 2026-10-04 · Run: claude/jolly-faraday-ydip6g (statement-fidelity / novelty stage) · Checker: separate agent
instance, same model family as discovery and red team (correlated; not a human or other-family check).

## Sources read (inspection level: full text)
- S1: C. Ickstadt, T. Theobald, B. von Stengel, "Equilibrium Numbers in Non-Square Bimatrix Games",
  arXiv:2609.24878v1 (submitted 2026-09-21; arXiv API on 2026-10-04 lists v1 only). PDF re-downloaded 2026-10-04,
  SHA-256 cbee474f4e28a274dc71f480cc185802a9d06e695f90a633843edd73355d6a6b (identical to the file read by discovery
  and red team). 32 pages; printed page numbers equal PDF page numbers.
- S2: same authors, "A Stable-Set Bound and Maximal Numbers of Nash Equilibria in Bimatrix Games",
  arXiv:2411.12385v3 (2025-09-22), Math. Oper. Res. 2025, doi:10.1287/moor.2024.0809. SHA-256
  9e7d66d4d44ef8b16738ba23a9308b5f2be39b6d76f5fa3cb89ea9d81ff901d4 (identical).

Quotes are from `pdftotext -layout` of these files. Normalization only: math-italic Unicode letters shown as plain
letters, superscripts as ^, binomial coefficients as C(a,b), hyphenated line breaks joined. No word changes.

## (a) Definitions: nondegenerate game, and how equilibria are counted

S1 §2.1, p.7:
> "A d×n bimatrix game is a pair of d×n matrices (A, B). The d rows and n columns are the pure strategies of player 1
> and 2, respectively."

> "A pair (x, y) in P × Q is called an equilibrium if it is completely labeled, that is, each k in [d + n] appears as
> a label of x or y. This includes the artificial equilibrium (0, 0). Any other equilibrium (x, y) defines a Nash
> equilibrium of (A, B) when re-scaling x and y as probability vectors, and every Nash equilibrium is obtained in this
> way."

> "The game is assumed to be nondegenerate, that is, no mixed strategy has more pure best responses than the size of
> its support (Shapley, 1974; von Stengel, 2021, 2022), which holds generically. Equivalently, no x in P has more than
> d labels and no y in Q has more than n labels. Then P and Q are simple polytopes (no more than dimension many
> inequalities are tight)."

S1 §2.1, p.8:
> "Furthermore, every tight inequality in (1) defines a facet of P or Q (assuming the inequality is not redundant),
> each with its respective label. The number of vertices of P (and of Q) is therefore a bound on the number of Nash
> equilibria of (A, B)."

S1 §1, p.3 (scope): "Games with non-generic payoffs can have infinite sets of Nash equilibria, so we only consider
generic games." S1 Corollary 1, p.10: "A nondegenerate d × n bimatrix game has at most g(d, n) − 1 many Nash
equilibria." S1 Prop. 2(a), p.10: "The number of equilibria, including the artificial equilibrium (0, 0), is even."

S1 Theorem 3, p.10 (= S2 Theorem 3, p.12): "Let G be the graph of P and S1 and S2 be two disjoint stable sets of G of
equal size |S1|, and let this size be maximal among all such pairs. Then the game has at most 2|S1| equilibria."

S2 §2, p.5: "A bimatrix game is non-degenerate if for any mixed strategy z of a player there are at most |supp(z)|
many pure strategies that are best responses to z." S2 p.2: "Throughout this paper, all the games that we talk about
are assumed to be non-degenerate". S2 Definition 1, p.7: "... Then (x, y) is called completely labeled and an
equilibrium of the game. This includes the artificial equilibrium (0, 0). Any other equilibrium, with x and y re-scaled
as mixed strategies, is a Nash equilibrium of (A, B)." S2 Lemma 3(c), p.7: "P and Q are simple polytopes, and for both
polytopes any redundant inequality (which can be omitted without changing the polytope) is never binding."

Counting convention (both papers): "equilibria" = completely labeled pairs including (0,0); "Nash equilibria" =
equilibria minus the artificial one. S1 Theorem 9 (p.18) is stated in Nash equilibria ("is 17"); its proof bounds
"equilibria" ("it suffices to show that 20 or more equilibria are not possible").

## (b) Where 4 × 6 / (4,6) / the general d × n problem is stated as open or conjectured

Searched the full text for "4 × 6", "6 × 4", "open", "unknown", "conjecture". **S1 never names 4 × 6 explicitly
and never uses the word "open" for any d × n size.** The (4,6) case is covered only through these general statements:

1. S1 §5.1, p.19 (bound): "For 4 × n games, Theorem 1 shows that they can have at most C(n+2,2) + C(n+1,1) =
   (n^2 + 5n + 4)/2 many equilibria. By subtracting the artificial equilibrium, this agrees with the bound of
   (n^2 + 5n + 2)/2 many Nash equilibria by Quint and Shubik (1994)." (n = 6: 35 equilibria; with parity, Prop. 2(a),
   at most 34 equilibria = 33 Nash equilibria. The interval [29, 33] in F01 is derived, not quoted.)
2. S1 §5.1, p.19, eq. (16): for P = C4(4+n)^Δ, Q = Cn(4+n)^Δ with the swap labelling and n = 2k, "the resulting
   equilibrium number is σ(2, k) + σ(1, k − 1), that is, ... = 2k^2 + 4k = n^2/2 + 2n." (n = 6: 30 equilibria,
   29 Nash equilibria. So the lower bound 29 is already published, via S1 Thm 8 and (16).)
3. S1 Theorem 10, p.20: "For a 4 × n game with even n where P and Q in (1) are dual cyclic polytopes, the swap
   permutation (10) for the labels of Q gives the maximum number of equilibria."
4. S1 p.20, after Thm 10: "One may therefore conjecture that Theorem 10 describes games with the maximum possible
   number of equilibria. However, this conjecture is near-impossible to prove when considering all dual-neighborly
   polytopes because they are extremely numerous, even for known constructions (Shemer, 1982), and not fully
   characterized. There are only 37 combinatorial types of simple 4-polytopes with 8 facets, of which 3 are
   dual-neighborly. There are already 159375 dual-neighborly 5-polytopes with 10 facets (Firsching, 2017), among an
   unknown number of simple polytopes."
5. S1 §5.4, p.29, Conjecture 16 (verbatim): "Consider nondegenerate d × n games for any even d and n. Then the
   maximum number of equilibria is obtained for dual cyclic polytopes P and Q with Q labeled with the swap permutation
   π in (10)." Followed by: "The dual cyclic polytopes maximize the vertex counts by the Upper Bound Theorem, and give
   rise to descriptions with a high symmetry that allow the construction of π. Any further dual-neighborly polytopes
   will presumably be less symmetric. However, they are by far too numerous to collect any computational evidence to
   support Conjecture 16."
6. S1 Conjecture 15, p.29 (restricted to dual cyclic P, Q; uniqueness of π up to symmetry) — not addressed by F03.
7. S1 §1.1, p.3: "We show tight bounds on equilibrium numbers for 3 × n and 4 × 5 games, and asymptotically tight
   bounds (in n) for fixed d for d × n games." (Settled sizes listed by S1: 2 × n, 3 × n, 4 × 4, 4 × 5, 5 × 5.)

S2 does not discuss non-square sizes beyond its use of 4-polytopes as facets; its open-problem language concerns
5 × 5 only ("The remaining case n = 5 had since been open, which we solve in this paper", p.2).

## (c) Statements on what is computationally feasible next

- S1 §1.1, p.4: "Both results use exhaustive computer calculations with existing data sets of all combinatorial types
  of simple 4-polytopes (Firsching, 2017) and 5-polytopes (Fukuda, Miyata, and Moriyama, 2013) with 9 facets."
- S1 proof of Thm 9, p.19: "Among all 1142 types of simple 4-polytopes with 9 facets, the maximum of the stable-set
  bounds according to Theorem 3 has been found to be 20. There are 39 types where the stable-set bound gives 20. ...
  We have run a computer program which inspects the 39 · 68 combinations on all 9! relabelings. ... The code and the
  data used in the proof will be made public."
- S1 p.20 and p.29: "near-impossible to prove" / "by far too numerous to collect any computational evidence to
  support Conjecture 16" (quoted above).
- S1 §5.4, p.27: "We have checked all permutations as labelings for the case d = n = 8. ... (the resulting computation
  took 9 days on a standard laptop)."
- S1 p.22: Thm 11's 6 × 6 optimality (within dual cyclic pairs) "can also be verified by testing all 12! labelings of
  Q".
- S2 p.14: "Currently, no list of all polytopes (not only the dual-neighborly ones) in P^5_10 is available. Even if
  that list existed, it is unclear if finding the stable-set bounds would be computationally feasible and if they would
  produce the desired bound."
- Neither paper mentions Firsching's 162,004-type list of simplicial 4-polytopes with 10 vertices (S1 cites Firsching
  2017 only for the 1,142-type 9-vertex 4-polytope list, the 322 simple 5-polytopes with 9 facets (pp.4, 18) and the
  159,375 dual-neighborly 5-polytopes (p.20)), nor proposes 4 × 6 as a next step.

## Fidelity verdict

F03 claim: "Every nondegenerate 4 × 6 (equivalently 6 × 4) bimatrix game has at most 29 Nash equilibria, and an
explicit nondegenerate 4 × 6 game with exactly 29 Nash equilibria exists."

| item | source | F03 | match |
|---|---|---|---|
| game size | S1: d × n, d rows, n columns | d = 4 rows, n = 6 columns; transposition swaps the players and maps 4 × 6 games to 6 × 4 games bijectively with the same equilibria | yes (both orientations) |
| nondegeneracy | S1 §2.1 / S2 §2 (support-size definition) | same definition; reduction uses only its consequence "no x in P has more than d labels" (S1 p.7 "Equivalently") | yes |
| class quantified | all nondegenerate games (S1 Conj. 16: "nondegenerate d × n games") | upper bound for all nondegenerate games, including those with never-binding strategies (P with < 10 facets, F03 step 2) | yes |
| counting | S1/S2 "equilibria" include (0,0) | 29 Nash = 30 equilibria; Thm 3 bound 2k counts (0,0) (S2 Def. 1 + proof) | yes, consistently converted |
| "maximum" | sup over games, attained | ≤ 29 for all, = 29 for one explicit game (exact, nondegenerate) | yes |
| Conjecture 16 at (4,6) | "maximum ... is obtained for dual cyclic P, Q with swap π" | max (30 equilibria) equals the dual-cyclic-swap value of S1 (16) | yes, in the reading "the maximum is attained by this construction"; no uniqueness claimed or proved (F04: two other types reach bound 30, unresolved) |
| p.20 conjecture (4 × n, n even) | "Theorem 10 describes games with the maximum possible number of equilibria" | n = 6 case | yes |
| Conjecture 15 | uniqueness of π within dual cyclic pairs | not addressed | n/a |

Answers exactly the question as posed: **yes, for the size 4 × 6 (and 6 × 4) only.** 4 × n (n ≥ 7), 5 × 6, 6 × 6
remain open; F03 does not touch them. Wording to use: "the (d, n) = (4, 6) case of Conjecture 16 of [S1] holds" or
"confirms Conjecture 16 for 4 × 6 games". Wording to avoid: "proves Conjecture 16"; "the dual cyclic game is the
unique maximizer"; "the 4 × 6 problem posed as open in [S1]" (S1 does not single out 4 × 6; say "not settled in [S1],
which leaves 4 × n for n ≥ 6 open except within dual-cyclic pairs").

Additional observations for the expert reviewer:
1. The lower bound 29 is not new: it is S1 Theorem 8 / (16) at k = 3. Only the upper bound is new.
2. F03 step 1 (P simple with ≤ 10 facets, never-binding inequalities otherwise) is S2 Lemma 3(c) / S1 p.8 almost
   verbatim; step 2 (≤ 9 facets ⇒ ≤ 27 vertices) is the S2 p.14 pattern ("If, say, P has at most nine facets, then P
   has at most 30 vertices by Lemma 2") one dimension down. S1's own Thm 9 proof does not spell out the < 9 facets
   case; F03 does.
3. Dependence on Firsching's 162,004-type classification (S3) is the same kind of dependence S1 accepts for 1,142
   types (Thm 9) and S2 for 159,375 types (Thm 6).
4. The verify_game.py rerun on 2026-10-04 by this checker printed "29 equilibria ... nondegenerate: True (372
   constraint subsets checked) / PASS" (exact rationals).
