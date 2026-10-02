# P03 notes: the minimum order of a 10-chromatic biplanar graph

Session `claude/practical-noether-655iz3`. Labels follow `prompts/00_VERIFICATION_PROTOCOL.md`. Nothing here is
`SOLVED`. Every external result below was known to us only from its public text or from search snippets (dates are
given), and must be re-read by a web-enabled reviewer before any claim is made.

## 0. Target and conventions
* A graph is **biplanar** (thickness <= 2) if E = E1 ∪ E2 with (V,E1) and (V,E2) planar.
* N10 = the minimum order of a biplanar graph with chromatic number >= 10 (∞ if there is none).
* **Goal (SG-B):** N10 >= 20, i.e. every biplanar graph on <= 19 vertices is 9-colourable.

**Standard facts used** (each is classical):
* **(F1)** If G is biplanar and U ⊆ V(G) has |U| >= 3, then e(G[U]) <= 6|U| − 12 (Euler, applied to each layer).
* **(F2)** If G is biplanar, every triangle-free subgraph on m >= 3 vertices has <= 4m − 8 edges. In particular, for
  disjoint A, B with |A|+|B| >= 3, e_G(A,B) <= 4(|A|+|B|) − 8.
* **(F3)** K9 is not biplanar (thickness(K9) = 3: Battle–Harary–Kodama 1962, Tutte 1963). Recorded, e.g., in
  Kirchweger–Scheucher–Szeider, SAT 2023, p. 14:13.
* **(F4)** A graph with chi >= 10 contains a 10-critical subgraph. A k-critical graph has minimum degree >= k−1.
* **(F5)** Gallai (1963), see also Stehlík, JCTB 89 (2003): a k-critical graph with <= 2k−2 vertices has a
  disconnected complement.
* **(F6)** Gallai's edge bound: for k+2 <= n <= 2k−1, a k-critical graph on n vertices has >= f_k(n) = C(n,2) − (n−k)^2 − 1
  edges. There is no k-critical graph on k+1 vertices. Source: EpsilonPhoenix proof, eq. (1), citing von Postel,
  Schweser and Stiebitz, arXiv:1912.12654.
* **(F7)** Kostochka–Yancey, JCTB 2014: a k-critical graph with k >= 4 has
  >= ⌈((k+1)(k−2)n − k(k−3)) / (2(k−1))⌉ edges.

## 1. Baseline as of 2026-09-24
| order | status | source |
|---|---|---|
| <= 13 | every biplanar graph is 9-colourable | Kirchweger–Scheucher–Szeider, SAT 2023 (SMS). We reproduced n = 12 with SMS v1.0.0: UNSAT in 259 s. |
| <= 15 | immediate from (F6) and (F1): f_10(n) > 6n−12 for n = 12..15 | noted in EpsilonPhoenix §2. |
| <= 18 | claimed, not refereed | EpsilonPhoenix/earth_moon_small_order, commit 47c8a9b, 2026-09-18. It uses counting (F1–F3), Gallai theory, an independent-triple lemma, a diamond lemma and finite classifications. Planarity enters **only** through (F1)–(F3). |
| any n, alpha <= 2 | 9-colourable | Szeider, arXiv:2609.28102 (2026-09-23), "Biplanar graphs with independence number two are 9-colorable". The abstract (confirmed by web search, 2026-09-24) states: "every biplanar graph with independence number at most 2 is 9-colorable". The method embeds a counterexample in the union of two sphere triangulations, enumerates the 3271 complements that pass a necessary filter with SMS, and refutes them by SAT. The full text was not readable here. |

## 2. Independent cross-check of the <= 18 claim (Gallai join reduction)
Let H be a 10-critical biplanar graph on n <= 18 vertices. By (F5), H is a join. Iterating gives
H = K_a ∨ F_1 ∨ … ∨ F_s with each F_j k_j-critical with connected complement, so k_j >= 3 and, by (F5),
|F_j| >= 2k_j − 1. Also a + Σ k_j = 10.

`src/p03/gallai_cases.py` and `gallai_cases2.py` apply the edge bounds (min-degree, (F7), and the refined non-Ore
bound) to every sub-join via (F1):
* With only the minimum-degree bound (elementary): n <= 14 is excluded.
* With (F7): n <= 15 is excluded. Six cases K_a ∨ F remain for n = 16..18:
  (n, a, k_F, n_F) = (16,3,7,13), (17,2,8,15), (17,3,7,14), (18,1,9,17), (18,2,8,16), (18,3,7,15).
* With the refined bound (Kostochka–Yancey, Combinatorica 2018), four remain.

In each case F is k_F-chromatic with e(F) in a window, min degree >= k_F − 1, and omega(F) <= 8 − a by (F3). These are
**pure colouring enumerations**, and planarity is not needed. SMS (`smsg --min-chromatic-number`, isomorph-free)
gives:
* (16,3,7,13): **0 graphs** (41 <= e(F) <= 42; 3.4 min). CHECKED, single code base.
* The other five: running (`results/P03/`).

This agrees with EpsilonPhoenix's Lemma B: all four of their 13-vertex bases contain K6.

## 3. Order 19: reduction
Let G be a biplanar graph on 19 vertices with chi(G) >= 10. By the <= 18 claim, a 10-critical subgraph spans, so we
may assume G is 10-critical. Then:
* G is K9-free by (F3);
* delta(G) >= 9 by (F4);
* e(G) <= 102 = 6·19 − 12 by (F1).

**alpha(G) <= 2.** Covered by Szeider (§1). As an independent partial check: G is irreducible (EpsilonPhoenix eq. (6)
with r = 20 − n = 1), so F = complement(G) is a maximal triangle-free graph. It has 19 vertices, 69 <= e(F), and
Delta(F) <= 8 (since omega(G) <= 8). SMS lists exactly **353** such F (alpha(F) <= 8, no connectivity or
factor-criticality filter; 4.0 min). Their complements have up to 102 edges. For the first candidates, the exact
bipartite (F2) test (`bip_obstruct.c`) and a CP-SAT search for large triangle-free subgraphs found no counting
obstruction. So refuting this branch independently needs thickness-2 SAT per candidate. An SMS fixed-graph run on
one candidate did not finish within 20 min, so this check is deferred.

**alpha(G) >= 3 (the new part).** Take an independent triple I. Then:
* chi(G − I) = 9: it is <= 9 by criticality, and >= 9 because otherwise I could receive a tenth colour.
* delta(G − I) >= 6.

Take a 9-critical Q ⊆ G − I, with t = |Q|. By (F3) and (F6), 11 <= t <= 16. Put W = V(G − I) \ V(Q), s = 16 − t,
and H = G[V(Q)]. Then (EpsilonPhoenix (5)):

  e(G) >= 27 + e(H) + 6s − C(s,2),   with e(H) >= f_9(t).

| t | f_9(t) | s | lower bound on e(G) | slack against 102 | admissible e(H) |
|---|---|---|---|---|---|
| 11 | 50 | 5 | 97 | 5 | 50..55 |
| 12 | 56 | 4 | 101 | 1 | 56..57 |
| 13 | 61 | 3 | 103 | − | excluded |
| 14 | 65 | 2 | 103 | − | excluded |
| 15 | 68 | 1 | 101 | 1 | 68..69 |
| 16 | 70 | 0 | 97 | 5 | 70..75 |

(`src/p03/arith19.py`.)

**Base classification.** H has t vertices, chi(H) = 9, delta(H) >= 8, omega(H) <= 8, and e(H) is in the window
above. We enumerate all such H up to isomorphism with SMS:
* **t = 11: exactly 1 graph, K6 ∨ C5.** Hand proof: the complement has max degree <= 2. The clique-cover saving of 2
  forces one of {C3, C4, C5, P4, P5, 2P2, P2+P3, 2P3}, and every option except C5 contains K9. SMS and nauty agree.
* **t = 12: 4 graphs** (SMS and nauty agree).
* **t = 15: 10 graphs** H = K2 ∨ R″ (R″ on 13 vertices, chi = 7, 41 <= e <= 42, delta >= 6, omega <= 6). They are
  isomorphic, one-to-one, to EpsilonPhoenix's 10 attachment bases (`computations/attachment_bases.json`).
* **t = 16:** H = K1 ∨ F+ (see the leaf structure below); no base list is needed.

The base files, a re-checker and their hashes are in `results/P03/bases/`.

**Attachment search, engines E1–E3** (`src/p03/attach.py`, `attach_fast.cpp`, `static_attach.py`). These search for G
on B ∪ W ∪ I with G[B] = H, I independent, every degree >= 9 and e(G) <= 102. Symmetry is broken by sorting W by
rows over B, and I by rows over B ∪ W; this pair of orderings is jointly valid. Lazy cuts, each justified by the
witness graph that triggered it:
* **colour cuts** are *positive* clauses. At least one pair that received the same colour in the witnessing
  9-colouring must become an edge. Any graph in which that colouring stays proper is 9-colourable.
* **K9, (F1) density and (F2) bipartite cuts** are *negative* clauses over the edges of the witnessing subgraph. Any
  graph containing all of those edges violates (F3), (F1) or (F2).
* **nosub cuts** encode fact (a) of §3.1 for the witnessing pair (x, y). **Gallai cuts** encode the Gallai-forest
  property of the degree-9 vertices, using degree-indicator literals.

An UNSAT answer therefore proves that no counterexample exists for the base. A graph that survives every cut must be
refuted by a genuine thickness-2 test, or else it is a candidate counterexample. **Negative result:** the lazy
colour-cut CEGAR does not converge in practical time for these leaves (t = 15 free factor: >140k cuts; fixed bases:
growing SAT times; multi-cut, lifted-cut and fully static variants: no result within 10–15 min). The leaves are
therefore being closed by hand proofs combined with exact, structure-specific SAT encodings (below).

### 3.1 Leaf structure and status (α(G) >= 3)
Standard tools: **(a)** no dominated non-neighbour: x ≁ y implies N(x) ⊄ N(y) (else 9-colour G − x and copy the colour
of y); **(D)** EpsilonPhoenix's diamond lemma: no induced K4 − e has all four vertices of degree 9.

* **t = 13, 14:** excluded by counting (table above).
* **t = 12: PROOF_DRAFT (hand proof, audit pending).** Put a = Σ_I (d(i) − 9), b = Σ_W (d_{G−I}(w) − 6),
  c = e(H) − 56 and d = 6 − e(G[W]). Then e(G) = 101 + a + b + c + d <= 102. Hence at least three w ∈ W have
  d_{G−I}(w) = 6, so they are adjacent to all of I and have degree 9. Two of these are adjacent, since G[W] misses at
  most one edge. At least two i ∈ I have degree 9. These four vertices induce a diamond of degree-9 vertices,
  contradicting (D). This holds for every 9-critical Q of order 12; no computation is used.
* **t = 15: PROOF_DRAFT (hand proof, audit pending).** Gallai's join theorem plus the edge bounds leave only
  Q = K2 ∨ R with R 7-critical on 13 vertices and e(R) ∈ {41, 42}; e(R) = 41 means R = DG(7)_m (Gallai's extremal
  graphs). The counting gives (a, b, c) ∈ {(0,0,0), (1,0,0), (0,1,0), (0,0,1)}. The proof counts "singleton
  colourings" φ_{s,M} (s gets its own colour, as do z1 and z2), with five finite facts about DG(7)_m that are
  brute-force checked. An end-to-end exact SAT encoding (all 9-colourings of H enumerated, K9-freeness, (a), lex on I)
  returned UNSAT for DG(7)_1,2,3 and for the c = 1 test instances. Full draft: `research/P03_N19_T12_T15_PROOF_DRAFT.md`
  (scripts in `src/p03/leaves_t12_t15/`). It is being refereed, together with a computational closure over all 10 bases.
* **Consequently**, for every independent triple I and every 9-critical Q ⊆ G − I, |Q| ∈ {11, 16}. Two leaves remain:
  * **Leaf 11:** some (I, Q) has H = Q = K6 ∨ C5. Here a + b + d <= 5, with d the number of non-edges of G[W].
  * **Leaf 16 (global-minimum convention):** for every independent triple T, every 9-critical subgraph of G − T spans
    G − T. The apex z of Q = K1 ∨ F is universal in G by (a), so G = K1 ∨ J with J 9-critical on 18 vertices and
    e(J) <= 84. F+ = J − I has 15 vertices, chi = 8, 55 <= e(F+) <= 60, delta >= 7, omega <= 7, and F+ − v is
    7-colourable for every v.
    * If α(F+) = 2, then the complement of F+ is a triangle-free, factor-critical graph with 45–50 edges and
      Delta <= 7. `geng` yields 1522 candidates, and all 1522 were refuted by an exact attachment SAT (audit
      pending).
    * If α(F+) >= 3: **closed 2026-10-02** (`research/P03_LEAF16_ALPHA3_2026-10-02.md`). In leaf 16, α(J) <= 3
      (five-line lemma). Every J − T is then one of 1,522 + 42 explicit 15-vertex bases, and no base extends back to
      J (exact attachment SAT, 0 solutions). The enumeration also re-derives the α(F+) = 2 sub-case. Label:
      `VERIFIED_FINITE_RESULT`, conditional on the reduction chain. The 500,000 12-vertex cores are reproduced
      exactly by geng and an independent C filter.
  * **Leaf 16 is closed, conditional on the n ≤ 18 claim, the t = 12/15 drafts and the Szeider α ≤ 2 input.** The apex step is argued in `research/P03_LEAF16_ALPHA3_2026-10-02.md` (M0). Leaf 11 is the only open leaf; its SMS attack (fixed base K6 ∨ C5) ran 5 h
    without an answer and was stopped.

## 4. Status log
* 12:35 UTC: t = 11 attachment search running (2,500 iterations, 0 survivors). t = 12 queued; bases for t = 15 and
  t = 16 enumerating.
* 2026-09-24 evening: t = 12 and t = 15 closed by hand (PROOF_DRAFT). The t = 15 bases were enumerated (10 graphs,
  matching EpsilonPhoenix). The CEGAR engines were found not to converge (a negative result, kept in the repo). For
  leaf 16, the α(F+) = 2 sub-case was refuted computationally (1522 graphs, audit pending). Leaf 11 and the
  α(F+) >= 3 part of leaf 16 are in progress.
* 2026-10-02 (scheduled run, branch `claude/admiring-einstein-q6xsvj`): leaf 16 closed (conditional); see
  `research/P03_LEAF16_ALPHA3_2026-10-02.md`. Web check: no 19-vertex claim was found (Szeider α <= 2, the Zenodo C5
  blow-ups and the dicipler-pixel Earth–Moon manuscript are unchanged in scope).
* 2026-09-24, 23:25 UTC: prior-art re-check. The EpsilonPhoenix repository is unchanged (HEAD 47c8a9b, still <= 18).
  Web search found no claim for 19 vertices. The Szeider α <= 2 and Zenodo C5 blow-up results are unchanged.
