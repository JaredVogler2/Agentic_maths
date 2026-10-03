# P03, n = 19: leaves t = 12 and t = 15 — proof, version 2 (referee repairs applied)

**Label: PROOF_DRAFT v2 — referee repairs applied, awaiting re-audit.** Not a verified result until a second referee
pass signs off (brief §3.3, §11; Part C C3/C10).
**Source:** `research/P03_N19_T12_T15_PROOF_DRAFT.md` (v1, 2026-09-24). That canonical file is left untouched; this file
is the repaired copy.
**Audit applied:** `publication_scout/opportunities/PS-L056_earth-moon-n19/red_team/T12_T15_AUDIT_2026-10-03.md`
(verdict REPAIRABLE_GAP; issues G1, G2, G3, G4, N1).
**Repair pass:** 2026-10-03. The audit scripts were re-run, and the new G4 check was written and run, on one core; the
log is `red_team/T12_T15_audit_scripts/RERUN_20261003.log`.
**Scope (unchanged from v1 and the audit):** §1 (t = 12), §2 (t = 15), and the counting exclusion of t = 13, 14. The
reduction to "G is 10-critical on 19 vertices" rests on the unrefereed n ≤ 18 claim and is **not** covered here.

---

## Change log (v1 → v2)

| # | audit item | location in v2 | change |
|---|---|---|---|
| 1 | **G1** (GAP, wording) | Tools, (D) | Before the case split, the lists are first trimmed to sizes exactly 3, 3, 2, 2. The step "one of the 4 colours is missing from L(c1)" now has |L(c1)| = 3 and |L(t1) ∪ L(t2)| = 4, so it holds. The colouring order and the count of excluded colours are written out. Two notes added: tips are non-adjacent, and colouring from sublists is legitimate. |
| 2 | **G2** (ERROR in a remark) | §2.4, last paragraph; §3, "End-to-end SAT" bullet list | The false remark "K9-freeness and (a) are not used here" is replaced by: (a) is not used in §2.4. K9-freeness is used only through (E), via 2.1d, in the sub-case R′ = DG(7)_m + e. The §3 sentence "These runs mirror which ingredients each hand case uses" is replaced by an explicit statement that the SAT runs and the hand proof do **not** use the same ingredients. |
| 3 | **G3** (GAP) | §2.5, new bullet | States n(s) ≥ 1 for s ∈ U with its reason. Colour 7 lies only on s (w ∉ V(Q)), so if T* meets class 7 then s ∈ T*. This justifies "Σ n(s) ≥ 2·(26 − |U|) + |U|", i.e. "26 − |U| ≤ 25". |
| 4 | **G4** (GAP) | §2.6, W2, new Lemma W2-k3 | The asserted "explicit perfect matching" is replaced by a full four-case argument. It names the D-shapes, the choice of e, and one explicit perfect matching of R̄ − s per case, each sending e outside D. All 1000 concrete instances (both D-shapes, every x0 or y2*, every 3-set C_j ∩ V1, every s, every e) were machine-checked by a new script, `g4_check.py`. Its source is in Appendix A and its output is in the RERUN log. Also made explicit: why some k_i = 4 (3·3 < 10), and why the k = 4 set is unique (n(y1) = 1). |
| 5 | **N1** (citation hygiene) | new §4 "External inputs and references" | Each external input now has a reference. Gallai 1963 (Kritische Graphen I/II) is given with metadata marked UNVERIFIED_FROM_MEMORY (original not read). Full-text restatements: von Postel–Schweser–Stiebitz arXiv:1912.12654, Thms 1.1, 5.1, 7.2 and the DG(k) definition; Kostochka–Yancey arXiv:1209.1050, Thm 1 (Gallai bound) and Thm 3 (KY bound). The inspection level of each source is recorded. |
| 6 | (audit §2.1, §4, side remarks) | §2.1, §2.3 | Editorial changes only: the factor-bound enumeration is attributed to both the author's `q_tables.py` and the auditor's `arith.py` (re-run 2026-10-03). The orbit and base cross-check counts confirmed by the audit are recorded. No mathematical change. |
| 7 | — | header, §3 | Status label changed. §3 now separates results re-run on 2026-10-03 from results quoted from earlier logs and not re-run in this pass. |

No step of v1's mathematics was changed in substance. Items 1, 3 and 4 add missing justification. Item 2 corrects a
false meta-remark. Item 5 adds references.

---

## Statement

**Standing hypotheses.**
- G is 10-critical with 19 vertices, K9-free, δ(G) ≥ 9 and e(G) ≤ 102.
  - e(G) ≤ 102 = 2(3·19 − 6) by Euler's bound on each of the two planar layers.
  - K9-freeness holds because K9 has thickness 3 (external input, §4).
- I = {i1, i2, i3} is independent, and Q ⊆ G − I is 9-critical with t = |Q|.
- W = V(G − I) ∖ V(Q), and H = G[V(Q)].
- Then 11 ≤ t ≤ 16:
  - t = 9 would make Q = K9;
  - no k-critical graph has k + 1 vertices;
  - t ≤ 19 − 3.

**Claim.** Under these hypotheses t ∉ {12, 13, 14, 15}. This holds for every independent triple I and every 9-critical
Q ⊆ G − I, with no leaf convention.
- t = 13 and t = 14 are excluded by counting (§1.9).
- t = 12 is excluded in §1 and t = 15 in §2.

**Tools.**

- **(D) Diamond lemma.** In a k-critical graph G, no induced K4 − e has all four vertices of degree k − 1.
  - *Set-up.* Let the diamond have centres c1, c2 (adjacent, each adjacent to both tips) and tips t1, t2 (non-adjacent).
    By criticality, G minus the four vertices has a (k − 1)-colouring. Fix one.
  - *Lists.* A degree-(k − 1) vertex with j neighbours inside the diamond has k − 1 − j coloured neighbours outside.
    So it keeps a list of at least j of the k − 1 colours: |L(c_i)| ≥ 3 and |L(t_i)| ≥ 2.
  - *Trimming (G1).* Replace each list by a sublist of size exactly 3, 3, 2, 2 for c1, c2, t1, t2. A colouring from
    the sublists is a colouring from the original lists, so this loses nothing.
  - *Case 1: L(t1) ∩ L(t2) ≠ ∅.*
    - Give both tips a common colour a. This is allowed because t1 ≁ t2.
    - Each centre loses at most the colour a, so it keeps ≥ 2 colours.
    - Colour c2 from its remaining colours. Then c1 has ≥ 2 − 1 = 1 colour left.
  - *Case 2: L(t1) ∩ L(t2) = ∅.*
    - Then |L(t1) ∪ L(t2)| = 4 > 3 = |L(c1)|, so some α ∈ L(t1) ∪ L(t2) lies outside L(c1). Say α ∈ L(t1).
    - Colour t1 with α and t2 with any colour of L(t2).
    - Colour c2: its 3 colours minus at most the 2 tip colours leaves ≥ 1.
    - Colour c1: of its 3 colours, α is not among them, so at most the colour of t2 and the colour of c2 are excluded.
      That leaves ≥ 1.
  - *Conclusion.* In both cases G is (k − 1)-colourable, a contradiction.
  - *Machine checks.*
    - `diamond.py` (auditor): L(c1) = {0,1,2} is fixed, and L(c2), L(t1), L(t2) range over all 3-, 2- and 2-subsets
      of a 10-colour palette. A palette of 10 suffices since the union of the trimmed lists has ≤ 10 colours. Result:
      243,000 assignments, 0 failures (re-run 2026-10-03, RERUN log).
    - `t12_check.py` (author, v1): 108,864 assignments, 0 failures. Not re-run in this pass.
- **(a) No dominated non-neighbour.** If x ≁ y in G, then N(x) ⊄ N(y). Otherwise 9-colour G − x (criticality) and give
  x the colour of y. This is proper because y ∉ N(x) and N(x) ⊆ N(y).

## 1. Leaf t = 12

Here |W| = 19 − 3 − 12 = 4, and f_9(12) = C(12,2) − 3² − 1 = 56 (Gallai's bound, §4). Define:
- a = Σ_{i∈I}(d(i) − 9),
- b = Σ_{w∈W}(d_{G−I}(w) − 6),
- c = e(H) − 56,
- d = 6 − e(G[W]).

All four are ≥ 0:
- a, because δ ≥ 9;
- b, because d_{G−I}(w) ≥ d(w) − |I| ≥ 6;
- c, because e(H) ≥ e(Q) ≥ f_9(12);
- d, because e(G[W]) ≤ C(4,2).

**(1.3) Edge count.** I is independent, and Σ_W d_{G−I}(w) = e(W, V(Q)) + 2e(G[W]). Hence
e(G) = Σ_I d(i) + e(H) + e(W, V(Q)) + e(G[W]) = (27 + a) + (56 + c) + (24 + b) − (6 − d) = 101 + a + b + c + d ≤ 102.

So a + b + c + d ≤ 1, which gives three facts:
- **(1.5)** Since b ≤ 1, at least three vertices w ∈ W have d_{G−I}(w) = 6. Since d(w) ≥ 9, each of them is adjacent
  to all of I, and d(w) = 9.
- **(1.6)** Since d ≤ 1, G[W] misses at most one pair. The three vertices of (1.5) span three pairs, so two of them,
  w and w′, are adjacent.
- **(1.7)** Since a ≤ 1, at least two vertices i, i′ ∈ I have degree 9.

**(1.8)** {w, w′, i, i′} induces a diamond:
- ww′ is an edge;
- ii′ is a non-edge, because I is independent;
- all four w–i edges are present, by (1.5).

All four vertices have degree 9 = k − 1 with k = 10. This contradicts (D). ∎

**(1.9) t = 13, 14.** Put s = 16 − t = |W|. Then e(G) ≥ 27 + f_9(t) + 6s − C(s,2).
- This lower bound is 97, 101, 103, 103, 101 and 97 for t = 11, …, 16 (`arith.py`, re-run 2026-10-03).
- So t = 13 and t = 14 are impossible under e(G) ≤ 102.

## 2. Leaf t = 15

### 2.0 Count
Here W = {w} and f_9(15) = 105 − 36 − 1 = 68. Define:
- a = Σ_I (d(i) − 9),
- b = d_{G−I}(w) − 6 = |N_Q(w)| − 6,
- c = e(H) − 68.

Then e(G) = (27 + a) + (68 + c) + (6 + b) = 101 + a + b + c ≤ 102. So (a, b, c) is one of (0,0,0), (1,0,0), (0,1,0)
or (0,0,1).

### 2.1 Structure
**Which Q fit.** Combine Gallai's decomposition (§4, C3) with Gallai's edge bound (C1), the Kostochka–Yancey bound
(C2), the degree bound and odd cycles for k = 3. Only one form of 9-critical graph on 15 vertices has ≤ 69 edges:
Q = K2 ∨ R, with R 7-critical on 13 vertices.
- The next three lower bounds are 71 (K3 ∨ 6-critical on 12), 74 and 76. All decompositions with ≥ 2 non-complete
  factors are higher.
- Sources: the author's `q_tables.py`, and independently the auditor's `arith.py`, re-run 2026-10-03, which omits
  v1's Brooks "+1" refinement.

**H and R′.** Write Z = {z1, z2}. Z is universal in Q, hence in H, so H = K2 ∨ R′ with R′ = H − Z ⊇ R. From
e(H) = 1 + 26 + e(R′) = 68 + c we get e(R′) = 41 + c.
- **c = 0:** R′ = R has 41 = f_7(13) edges. By Gallai's extremal theorem (C4), R = DG(7)_m with m ∈ {1, 2, 3}:
  - X is a K5 and Y = Y1 ∪ Y2 is a K6 with |Y1| = m;
  - p ~ X ∪ Y1 and q ~ X ∪ Y2;
  - there are no other edges.
  - The values m and 6 − m give isomorphic graphs (swap p and q), so m ∈ {1, 2, 3}.
- **c = 1:** either R′ = R is 7-critical with 42 edges, or R′ = DG(7)_m + e for a non-edge e.
- **(2.1d)** In every case R′ is K7-free, since K2 ∨ K7 = K9 and G is K9-free.

**Notation.**
- N_Q(w) = N(w) ∩ V(Q), with |N_Q(w)| = 6 + b.
- T_i = N(i) ∩ V(Q).
- If b = 0 then d(w) ≥ 9 forces w to be adjacent to all of I.

**Consequences of (a).**
- **(P1)** If i ≁ z_j, then i ~ w and w ≁ z_j. Indeed, z_j is adjacent to all of V(Q) − z_j, and N(i) ⊆ V(Q) ∪ {w}.
- **(P2)** If w ≁ z_j, then some i ~ w has i ≁ z_j. Indeed, N_Q(w) ⊆ N(z_j), so the witness of N(w) ⊄ N(z_j) lies
  in I.

### 2.2 Blocking and singleton colourings

**Blocking.** For a 9-colouring φ of H, let O(φ) = [9] ∖ φ(N_Q(w)). For c ∈ O(φ), let φ_c be φ with w coloured c.
Say i is *blocked* by φ_c if N(i) meets all nine colour classes of φ_c.

**(★)** Because G is not 9-colourable, every pair (φ, c) with c ∈ O(φ) blocks some i. (The vertices of I can be
coloured independently, since I is independent.)

**Blocking rules.** Note |T_i| = d(i) − [i ~ w].
- **(B1)** If i ~ w and d(i) = 9, then i is blocked iff T_i is φ-rainbow (8 colours) and c ∉ φ(T_i). So i blocks at
  most one c.
- **(B2)** If i ~ w and d(i) = 10, then i blocks every c if T_i meets all 9 classes, exactly one c if it meets 8, and
  no c otherwise.
- **(B3)** If i ≁ w, then i is blocked iff T_i meets all 9 classes of φ, whatever c is.

**Singleton colourings.** Take s ∈ V(R′) and a 6-colouring M of R′ − s with colours 1..6. Define φ_{s,M} by z1 ↦ 8,
z2 ↦ 9, s ↦ 7 and M elsewhere. This is a proper 9-colouring of H, and colours 7, 8, 9 are carried by s, z1, z2 alone.
It exists whenever R′ − s is 6-colourable.

**(S)** If c ∈ O(φ_{s,M}) ∖ {7} blocks i, then s ∈ T_i. The reason: colour 7 occurs on s only, and on w only when
c = 7.

Let n(s) = #{i : s ∈ T_i}. Then
**(†)** Σ_{s∈V(R′)} n(s) = Σ_i (|T_i| − |T_i ∩ Z|), where |V(R′)| = 13.

### 2.3 Finite facts about R = DG(7)_m

**Proof method.**
- R̄ is the C5 blow-up p–q–Y1–X–Y2–p, so α(R) = 2.
- R − s has 12 vertices and α = 2, so its 6-colourings are exactly the perfect matchings of R̄ − s. These are:
  - s = x ∈ X: {p y2, q y1} with y1 ∈ Y1, y2 ∈ Y2, plus a bijection X − x ↔ Y − {y1, y2};
  - s ∈ Y: {pq} plus a bijection X ↔ Y − s;
  - s = p: {q y1} plus a bijection X ↔ Y − y1;
  - s = q: {p y2} plus a bijection X ↔ Y − y2.
- A set is always-rainbow in R − s iff it is a clique of R − s, possibly together with complement pairs that lie in no
  perfect matching.

**The facts.**
- **(F) Forced pairs** (pairs in every perfect matching):
  - pq when s ∈ Y;
  - q y1 when s ∈ X ∪ {p} and m = 1;
  - none otherwise.
- **Always-rainbow 6-sets C ⊆ R − s:**

  | s | always-rainbow 6-sets | extra sets when m = 1 |
  |---|---|---|
  | x ∈ X | Y, (X−x) ∪ {p, q} | (X−x) ∪ {y1, p}, Y2 ∪ {q} |
  | y ∈ Y | (Y−y) ∪ {p}, (Y−y) ∪ {q}, X ∪ {p}, X ∪ {q} | — |
  | p | Y, X ∪ {q} | X ∪ {y1}, Y2 ∪ {q} |
  | q | Y, X ∪ {p} | — |

  Two consequences of this table:
  - **(K)** C ∪ {s} always contains a 6-clique of R.
  - **(K′)** A 6-set that is always-rainbow for two different values of s is a 6-clique: Y, X + p, X + q, or (when
    m = 1) Y2 + q. Each of these is always-rainbow for exactly 7 values of s.
- **(D5)** A 5-set that is always-rainbow in R − s for every s outside it is a 5-clique of R. There are 22, 18 and 17
  such sets for m = 1, 2, 3.
- **(E)** If R + e is K7-free, then R + e − s is 6-colourable for every s. The forced pairs pq and q y1 are exactly the
  non-edges that create a K7, namely X ∪ {p, q} and Y ∪ {q}.

**Verification.** All facts were verified by plain backtracking enumeration, without using the matching description:
- `lemmas_t15.py` (author, v1; not re-run here);
- `dg.py` (auditor, re-run 2026-10-03: "ALL OK", #K6 = 4, 3, 3).

**Cross-checks** (audit §4; `orbits.py` and `bases.py`, re-run 2026-10-03):
- DG(7)_m has 3 + 5 + 3 = 11 orbits of non-edges for m = 1, 2, 3. Three of them create a K7.
- The 8 K7-free orbits give 6 isomorphism classes of DG(7)_m + e.
- The repository bases `base15_7`, `base15_6` and `base15_3` are DG(7)_1, DG(7)_2 and DG(7)_3.
- The 42-edge base `base15_4` contains no DG(7)_m.

### 2.4 Cases (0,0,0) and (0,0,1)
Here every i ~ w, d(i) = 9 and |T_i| = 8.

**R′ − s is 6-colourable for every s:**
- R′ = R (41 or 42 edges): by 7-criticality of R.
- R′ = DG(7)_m + e: by (E). Its hypothesis, that R′ is K7-free, is (2.1d).

**Counting.** Fix any s and any M. Then |O| ≥ 3. By (B1) each i blocks at most one colour, so the three vertices block
three distinct colours. At least two of those colours differ from 7, so by (S) n(s) ≥ 2. Summing over the 13 values of
s and using (†) gives 26 ≤ Σ_i(8 − |T_i ∩ Z|) ≤ 24, a contradiction. ∎

**Which hypotheses are used (corrected, G2).**
- Fact (a) is not used in §2.4.
- K9-freeness is used in exactly one place: through (E), whose hypothesis "R + e is K7-free" comes from (2.1d). That
  is the sub-case R′ = DG(7)_m + e of case (0,0,1).
- In the sub-cases R′ = R (41 or 42 edges), neither K9-freeness nor (a) is used.
- The SAT result "c = 1 without K9 or (a): UNSAT" (§3) does not make the hand proof independent of K9-freeness. It is
  a separate computational fact about finitely many instances.

### 2.5 Case (1,0,0)
Here c = 0, so R′ = R = DG(7)_m. Every i ~ w, one vertex i* has degree 10 and |T*| = 9, and the other two have
|T_i| = 8. In this case n(s) counts membership in T1, T2 and T*.

Let U be the set of s for which T* meets all 9 classes of φ_{s,M} for every M.
- **s ∉ U ⇒ n(s) ≥ 2.** Pick an M for which T* misses a class. By (B1) and (B2), each of the three vertices then
  blocks at most one colour. Since |O| ≥ 3, at least two of the blocked colours differ from 7, and (S) gives n(s) ≥ 2.
- **s ∈ U ⇒ n(s) ≥ 1 (G3).** T* meets class 7 of φ_{s,M}. Colour 7 lies only on s, since w ∉ V(Q) and T* ⊆ V(Q). So
  s ∈ T*.
- **Summing.** Σ_s n(s) ≥ 2(13 − |U|) + |U| = 26 − |U|. The right side of (†) is at most 8 + 8 + 9 = 25. Hence
  26 − |U| ≤ 25 and U ≠ ∅.
- **Taking s ∈ U.** |T*| = 9 and classes 7, 8, 9 are the singletons {s}, {z1}, {z2}, so T* ⊇ Z ∪ {s}. Moreover
  T* ∩ R − s is a 6-set that is always-rainbow in R − s.
- **Contradiction.** By (K), T* ∩ R contains a 6-clique C. Then Z ∪ C ∪ {i*} is a K9. ∎

### 2.6 Case (0,1,0)
Here c = 0, so R′ = R = DG(7)_m. All d(i) = 9 and |N_Q(w)| = 7. Since d(w) = 7 + #(I-neighbours) ≥ 9, w has at least
two neighbours in I.

**Sub-case B: w ~ i1, i2 and w ≁ i3.**
- **Structure of T3.** By (P1) (contrapositive), i3 ~ z1, z2. So T3 = Z ∪ K3, with |K3| = 7 because |T3| = d(i3) = 9.
  By K9-freeness, K3 contains no 6-clique of R.
- **i3 can be left unblocked.** For every s there is an M for which i3 is not blocked:
  - if s ∉ K3, colour 7 is missing from N(i3);
  - if s ∈ K3, fact (K) applied to the 6-set K3 − s gives an M under which K3 − s is not rainbow. Otherwise K3 would
    contain a 6-clique.
- **i1 and i2 cover s.** For that pair (s, M), |O| ≥ 2, and i1, i2 each block at most one colour (B1).
  - If |O| ≥ 3, some colour is unblocked, contradicting (★).
  - So i1 and i2 block both colours of O, and s ∈ T1 ∪ T2.
  - If s ∈ N_Q(w), then 7 ∉ O, both colours of O differ from 7, and s ∈ T1 ∩ T2.
- **Count.** |N_Q(w) ∩ R| ≥ 7 − 2 = 5, so |T1 ∩ R| + |T2 ∩ R| ≥ 13 + 5 = 18 > 16 ≥ |T1 ∩ R| + |T2 ∩ R|, a
  contradiction.

**Sub-case A: w ~ I.**
Let V1 be the set of s ∉ N(w) such that N_Q(w) is φ_{s,M}-rainbow for every M. Then:
- n(s) ≥ 1 for all s. If s ∈ N(w) then 7 ∉ O, and (★), (B1) and (S) apply. If s ∉ N(w), then |O| ≥ 2 and at least
  one blocked colour differs from 7.
- n(s) ≥ 2 for s ∉ V1. If s ∈ N(w), then every colour of O (|O| ≥ 2) differs from 7. If s ∉ N(w) and N_Q(w) is
  not rainbow for some M, then |O| ≥ 3, so at least two blocked colours differ from 7.

By (†), 26 − |V1| ≤ 24 − Σ_i |T_i ∩ Z|, that is,
|V1| ≥ 2 + Σ_i |T_i ∩ Z|.

- **W0 (w ≁ z1, z2).** V1 = ∅, because 7 vertices of R − s cannot be rainbow in 6 colours. This contradicts |V1| ≥ 2.
- **W1 (w ~ z1, w ≁ z2).** The case "w ~ z2 only" is symmetric (swap z1 and z2, and colours 8 and 9).
  - By (P1) every i ~ z1, and by (P2) I2 = {i : i ≁ z2} is nonempty. So Σ_i |T_i ∩ Z| = 6 − |I2| and
    |V1| ≥ 8 − |I2| ≥ 5.
  - By (K′), D = N_Q(w) ∩ R is a 6-clique. Then {z1, w} ∪ D is a K8, so by K9-freeness no T_i contains D.
  - For s ∈ V1, O = {7, 9}.
    - Colour 9 needs a blocker i with s ∈ T_i (S), and that i must lie in I2, otherwise z2 ∈ T_i carries colour 9.
    - Colour 7 needs a blocker i ∉ I2 whose C_i = T_i ∩ R is rainbow with all six colours 1..6, and then s ∉ C_i.
  - **|I2| = 3:** nothing can block colour 7, a contradiction.
  - **|I2| = 2:** C3 is always-rainbow for at least |V1| ≥ 6 values of s. By (K′) it is a 6-clique, and Z ∪ C3 ∪ {i3}
    is a K9, a contradiction.
  - **|I2| = 1:**
    - |V1| ≥ 7 = |R ∖ D|, so V1 = R ∖ D, the count in (†) is tight (19 = 19), and T_{i0} ∩ R = V1.
    - Tightness gives n(s) = 1 on V1, and i0 already contains every s ∈ V1. So the other two sets C_i = T_i ∩ R
      avoid V1, i.e. C_i ⊆ D. These two i lie outside I2, so |C_i| = 8 − 2 = 6 = |D|. Hence C_i = D, i.e. T_i ⊇ D,
      a contradiction.
- **W2 (w ~ z1, z2).**
  - **Set-up.** By (P1) every i ~ z1, z2. So T_i = Z ∪ C_i with |C_i| = 6, and N_Q(w) = Z ∪ D with |D| = 5.
  - **Tight count.** |V1| ≥ 2 + 6 = 8 = |R ∖ D|, so V1 = R ∖ D. The count is tight (18 = 18), so n = 1 on V1 and
    n = 2 on D.
  - **D is a 5-clique.** D is always-rainbow in R − s for every s ∉ D, so by (D5) it is a 5-clique. Then
    Z ∪ {w} ∪ D is a K8, so by K9-freeness k_i := |C_i ∩ D| ≤ 4. Also Σ k_i = 2·5 = 10.
  - **Matching condition.** Take s ∈ V1 with s ∈ C_i; i is unique since n(s) = 1.
    - O = {7, μ}, where μ is the colour missing on D. By (S) and n(s) = 1, the blocker of μ is this i.
    - So C_i − s (5 vertices) must use exactly the five colours of D.
    - Since 6-colourings of R − s are perfect matchings of R̄ − s, this means: for every perfect matching M of
      R̄ − s, M matches every vertex of (C_i ∖ D) − s to a vertex of D ∖ C_i.
  - **Some k_i = 4, and it is unique.**
    - Three integers ≤ 4 with sum 10 must include a 4, because 3·3 < 10.
    - Suppose k_i = 4 with C_i ∖ D = {s1, s2}. Apply the matching condition with s = s1 and with s = s2: the pairs
      {s2, d0} and {s1, d0} must be forced, where D ∖ C_i = {d0}.
    - By (F), the forced pairs are pq (s ∈ Y) and q y1 (s ∈ X ∪ {p}, m = 1). Two copies of pq, or two of q y1, would
      give s1 = s2. So one of each occurs.
    - Hence d0 = q, {s1, s2} = {y1, p}, and m = 1.
    - Since n(y1) = 1, only one C_i contains y1, so exactly one k_i equals 4. The multiset of the k_i is {4, 3, 3}.
      (The multiset {4, 4, 2} is excluded here.)
  - **Lemma W2-k3 (G4; the k = 3 step).** In the situation above (m = 1, q ∈ D, and some C_i with C_i ∖ D = {y1, p}),
    let C_j be one of the two sets with k_j = 3. Then the matching condition fails for C_j.

    *D-shapes.* D is a 5-clique of DG(7)_1 containing q. N(q) = X ∪ Y2, and X and Y2 are non-adjacent, so either
    D = (X − x0) + q for some x0 ∈ X, or D = (Y2 − y2*) + q for some y2* ∈ Y2. These are all ten 5-cliques through q
    (`g4_check.py` (i)).

    *Case I: D = (X − x0) + q.* Then V1 = R ∖ D = {x0} ∪ Y ∪ {p}. Since {y1, p} ⊆ C_i, the two k = 3 sets split
    {x0} ∪ Y2 into two 3-sets, so C_j ∩ V1 is a 3-subset of {x0} ∪ Y2 with ≥ 2 elements in Y2. Take any
    s ∈ C_j ∩ V1, and choose e ∈ (C_j ∩ Y2) − s. Then e ∈ (C_j ∖ D) − s.
    - **I.a, s ∈ Y2.** By (F), pq is forced. Take M = {pq} ∪ {e x0} ∪ (any bijection X − x0 ↔ Y − {s, e}). The pairs
      are non-edges of R: pq, and X–Y pairs. They cover V(R) − s. M matches e to x0 ∉ D.
    - **I.b, s = x0.** Take M = {p e, q y1} ∪ (any bijection X − x0 ↔ Y − {y1, e}). Here p e is a non-edge because
      e ∈ Y2, and q y1 is a non-edge. M matches e to p ∉ D.

    *Case II: D = (Y2 − y2*) + q.* Then V1 = X ∪ {y1, y2*, p}. The two k = 3 sets split X ∪ {y2*} into two 3-sets, so
    C_j ∩ V1 is a 3-subset of X ∪ {y2*} with ≥ 2 elements in X. Take any s ∈ C_j ∩ V1, and choose e ∈ (C_j ∩ X) − s.
    - **II.a, s ∈ X.** Pick y2 ∈ Y2 with y2 ≠ y2*; this is possible since |Y2| = 5. Take
      M = {p y2, q y1} ∪ {e y2*} ∪ (any bijection X − {s, e} ↔ Y − {y1, y2, y2*}). M matches e to y2* ∉ D.
    - **II.b, s = y2*.** By (F), pq is forced. Take M = {pq} ∪ {e y1} ∪ (any bijection X − e ↔ Y − {y2*, y1}). M
      matches e to y1 ∉ D.

    *Conclusion.* In every case some perfect matching M of R̄ − s matches e ∈ (C_j ∖ D) − s to a vertex outside D.
    Under the 6-colouring M, the colour class of e contains no vertex of D. So the colour set of C_j − s differs from
    the colour set of D, and the matching condition fails. Hence no C_j with k_j = 3 exists. Together with the
    previous bullet this is a contradiction. ∎

    *Machine check (new, this pass).* `g4_check.py` (Appendix A) builds DG(7)_1 from scratch and checks three things.
    - (i) The 5-cliques through q are exactly the ten listed D-shapes.
    - For each D-shape, each x0 or y2*, each 3-subset C_j ∩ V1 of the stated ground set, each s in it and each
      admissible e, it builds the matching prescribed above. It verifies that the matching is a perfect matching of
      R̄ − s (6 disjoint non-edges of R covering V(R) − s, i.e. a proper 6-colouring of R − s), and that the partner
      of e is outside D.
    - Result: 500 + 500 instances, all OK (RERUN log).
  - **Exhaustive cross-check.** The whole W2 step is cross-checked by enumeration.
    - The auditor's `w2.py` takes D over all always-rainbow 5-sets, without assuming D is a clique. It requires
      C_i ⊉ D, the n-pattern, and the matching condition for every s ∈ C_i ∖ D, over all triples. It finds 0 feasible
      triples for m = 1, 2, 3 (re-run 2026-10-03).
    - The author's `w2_check.py` (v1) agrees; it was not re-run here. ∎

## 3. Computations

**Re-run in this repair pass** (2026-10-03, single core, `nice -n 19`, `taskset -c 0`; outputs verbatim in
`red_team/T12_T15_audit_scripts/RERUN_20261003.log`):

| script (auditor's unless noted) | checks | result |
|---|---|---|
| `arith.py` | Gallai/KY arithmetic, leaf lower-bound table, Gallai-decomposition table for t = 12, 15 | f_9(11..16) = 50, 56, 61, 65, 68, 70; KY(10,19) = 89; bounds 97, 101, 103, 103, 101, 97; t = 15: only (a = 2, (7,13)) at 68, then 71, 74, 76; t = 12: only K5 ∨ (4-crit, 7) at 56 |
| `diamond.py` | (D) list-colouring | 243,000 assignments, 0 failures |
| `dg.py` | DG(7)_m: 41 edges, 7-critical, α = 2, ω = 6, (F), always-rainbow table, (K), (K′), (D5), (E) | ALL OK, for m = 1, 2, 3 |
| `w2.py` | W2, exhaustive | 0 feasible triples, for m = 1, 2, 3 |
| `orbits.py` | non-edge orbits of DG(7)_m | 3 + 5 + 3 orbits, 8 K7-free, 6 isomorphism classes |
| `bases.py` | base15_* versus DG(7)_m | as in §2.3 cross-checks |
| `g4_check.py` (new; Appendix A) | Lemma W2-k3 matchings | 1000 instances, all OK |

**Not re-run in this pass.** These are quoted from earlier logs. The author's results are in
`src/p03/leaves_t12_t15/run_all.log` and `run_m2.log`; the auditor's are in audit §3.
- **`t12_check.py`, `q_tables.py`, `lemmas_t15.py`, `w2_check.py` (author).** OK, as reported in v1.
- **`endtoend_t15.py` (author).** This is an exact (★) encoding over all 9-colourings of H: 2,040, 2,400 and 2,520 for
  m = 1, 2, 3. It imposes d(w), d(i) ≥ 9, e(G) ≤ 102, K9-freeness, (P1), (P2) and lex order on I. Reported results:
  - c = 0, all a + b ≤ 1: UNSAT for m = 1, 2, 3.
  - (0,0,0), m = 1, without K9 or (a): UNSAT.
  - (1,0,0), m = 1, with K9 but without (a): UNSAT.
  - c = 1, without K9 or (a): UNSAT for the 11 orbit representatives of DG(7)_m + e and for the Lemma-B graph. This
    covers only those instances; the hand proof covers every 7-critical R′.
  - **Corrected (G2).** v1 said "these runs mirror which ingredients each hand case uses". That is withdrawn. The runs
    and the hand proof do not use the same ingredients. For example, the c = 1 runs omit K9-freeness, while the hand
    proof of the sub-case R′ = DG(7)_m + e uses K9-freeness through (E) and (2.1d). The runs are independent
    corroboration, not a map of the hand proof's dependencies.
- **`sat_witness_check.py` (author).** These are encoding sanity checks: a SAT witness without K9-freeness, and a
  K9-free non-9-colourable witness at budget 110.
- **`t15sat.py` and `posctrl3.py` (auditor).** These form an independent encoding that imposes neither (a) nor (P1)
  nor (P2). Audit §3 reports UNSAT for K2 ∨ DG(7)_m, m = 1, 2, 3, and for all 10 SMS bases `base15_*`, with
  positive and negative encoding controls. The bases cover c = 1 only if the SMS base enumeration is complete; the
  hand proof does not need that proviso. These runs were skipped in this pass because they take more than 10 minutes
  in total.

## 4. External inputs and references (N1)

The labels C1–C4 follow the audit's §0. "Inspection level" records who read what. In this repair pass the arXiv texts
were **not re-read**. Theorem numbers and contents are as recorded by the auditor, who read the full texts on
2026-10-03.

| id | input | used in | reference | inspection level |
|---|---|---|---|---|
| C1 | **Gallai's edge bound.** For k ≥ 4 and k + 2 ≤ n ≤ 2k − 1, every k-critical graph on n vertices has ≥ f_k(n) = ½((k − 1)n + (n − k)(2k − n)) − 1 = C(n,2) − (n − k)² − 1 edges. | §1, §2.0, §2.1 | Gallai, *Kritische Graphen II* (1963); restated as Theorem 1 in Kostochka–Yancey arXiv:1209.1050. The equality of the two forms was checked exactly for 4 ≤ k < 30 (`arith.py`). | full text of the restatement read by the auditor; Gallai's original not read |
| C2 | **Kostochka–Yancey bound.** For k ≥ 4, every k-critical G (n ≥ k, n ≠ k + 1) has \|E(G)\| ≥ ⌈((k + 1)(k − 2)n − k(k − 3)) / (2(k − 1))⌉. | §2.1 (factor bounds) | A. Kostochka, M. Yancey, "Ore's conjecture on color-critical graphs is almost true", arXiv:1209.1050 (v1, 5 Sep 2012), Theorem 3. Journal version: J. Combin. Theory Ser. B 109 (2014) 73–101 — **UNVERIFIED_FROM_MEMORY**. | full text (arXiv v1) read by the auditor |
| C3 | **Gallai's decomposition theorem.** A k-critical graph on ≤ 2k − 2 vertices has a disconnected complement, so it is a join of smaller critical graphs. Equivalently, a critical factor with connected complement has ≥ 2k − 1 vertices. | §2.1 | Gallai, *Kritische Graphen I* and *II* (1963); restated as Theorems 1.1 and 5.1 in J. von Postel, T. Schweser, M. Stiebitz, "Point partition numbers: decomposable and indecomposable critical graphs", arXiv:1912.12654 (v1 29 Dec 2019, rev. 12 Dec 2021). Theorem 5.1 is stated for vertex-critical graphs, so it applies to the factors. | full text read by the auditor; originals not read |
| C4 | **Gallai's extremal characterization.** For n = k + p with 2 ≤ p ≤ k − 1, the k-critical graphs on n vertices with f_k(n) edges are exactly K_{k−p−1} ⊞ DG(p + 1). DG(k) is defined there as follows: X, Y1, Y2 are nonempty and disjoint, \|Y1\| + \|Y2\| = \|X\| + 1 = k − 1, G[X] and G[Y1 ∪ Y2] are complete with no edges between them, and v1, v2 have N(v_i) = X ∪ Y_i. For k = 7, p = 6 this gives DG(7)_m, m ∈ {1, 2, 3}. | §2.1 (c = 0) | Gallai, *Kritische Graphen II* (1963); restated as von Postel–Schweser–Stiebitz arXiv:1912.12654, Theorem 7.2 together with the DG(k) definition. Independent corroboration: the three 41-edge SMS bases are DG(7)_1, DG(7)_2 and DG(7)_3 (`bases.py`). | full text read by the auditor; Gallai's original not read |
| C5 | Non-biplanarity of K9 (thickness 3). | standing hypotheses | Classical; no reference was read in this pass — **UNVERIFIED_FROM_MEMORY** (commonly attributed to Battle–Harary–Kodama 1962 and Tutte 1963). | not inspected |
| — | Euler's edge bound for planar graphs, e ≤ 3n − 6 (n ≥ 3). | standing hypotheses | textbook | — |

**Gallai 1963, bibliographic metadata (UNVERIFIED_FROM_MEMORY).** These are as recorded from the reference list of
von Postel–Schweser–Stiebitz in the audit, and were not checked against the originals:
- T. Gallai, "Kritische Graphen I", *Publ. Math. Inst. Hungar. Acad. Sci.* 8 (1963) 165–192.
- T. Gallai, "Kritische Graphen II", *Publ. Math. Inst. Hungar. Acad. Sci.* 8 (1963) 373–395.

Gallai's originals were not read by the auditor or in this pass. Every use above goes through the full-text
restatements.

**Where biplanarity enters.** Only through e(G) ≤ 102 and K9-freeness. **Where K9-freeness enters:**
- (2.1d), and through it (E) in §2.4;
- the K9 contradictions in §2.5 and in §2.6 (B, W1, W2).

---

## Appendix A. `g4_check.py` (verbatim; run 2026-10-03 from the session scratchpad, output in RERUN_20261003.log)

```python
"""G4 check (repair pass 2026-10-03): explicit perfect matchings for the k = 3 step of W2, m = 1.
Written from scratch; does not import the audit's dg.py."""
import itertools
X=[f"x{i}" for i in range(5)]; Y=[f"y{i}" for i in range(1,7)]; Y1=Y[:1]; Y2=Y[1:]
V=X+Y+["p","q"]; E=set()
for A in (X,Y):
    for u,v in itertools.combinations(A,2): E.add(frozenset((u,v)))
for v in X+Y1: E.add(frozenset(("p",v)))
for v in X+Y2: E.add(frozenset(("q",v)))
assert len(E)==41
adj=lambda u,v: frozenset((u,v)) in E
def is_clique(S): return all(adj(u,v) for u,v in itertools.combinations(S,2))
# (i) the 5-cliques of DG(7)_1 containing q
K5q=[set(S) for S in itertools.combinations(V,5) if "q" in S and is_clique(S)]
exp=[set(X)-{x}|{"q"} for x in X]+[set(Y2)-{y}|{"q"} for y in Y2]
assert sorted(map(sorted,K5q))==sorted(map(sorted,exp)), K5q
print("(i) 5-cliques of DG(7)_1 containing q:",len(K5q),"= {(X-x0)+q : x0 in X} u {(Y2-y2*)+q : y2* in Y2}  OK")
# (ii) also: 5-cliques containing q but not p -> same set (p not adjacent to q)
def check_pm(pairs,s):
    """pairs: perfect matching of complement(R)-s <=> proper 6-colouring of R-s with colour classes = pairs"""
    verts=[v for p_ in pairs for v in p_]
    assert len(pairs)==6 and len(verts)==12 and set(verts)==set(V)-{s}, (pairs,s)
    for a,b in pairs: assert not adj(a,b), (a,b)
    return True
def bij(A,B,force=None):
    """a bijection A<->B (complete bipartite in complement), with force=(a,b) imposed"""
    A=list(A); B=list(B); out=[]
    if force:
        a,b=force; assert a in A and b in B; out.append((a,b)); A.remove(a); B.remove(b)
    return out+list(zip(A,B))
n_checks=0
# Case 1: D=(X-x0)+q ; C_j cap V1 is a 3-subset of {x0} u Y2 (>=2 in Y2); s in C_j cap V1; e in Y2 cap C_j, e != s
for x0 in X:
    D=set(X)-{x0}|{"q"}; V1=set(V)-D
    assert V1==({x0}|set(Y)|{"p"})
    for Cv in itertools.combinations([x0]+Y2,3):
        assert sum(v in Y2 for v in Cv)>=2
        for s in Cv:
            for e in [v for v in Cv if v in Y2 and v!=s]:
                if s in Y2:
                    pm=[("p","q")]+bij(X,[y for y in Y if y!=s],force=(x0,e))
                else:  # s == x0
                    pm=[("p",e),("q","y1")]+bij([x for x in X if x!=x0],[y for y in Y if y not in ("y1",e)])
                check_pm(pm,s)
                partner=[b if a==e else a for a,b in pm if e in (a,b)][0]
                assert partner not in D, (x0,Cv,s,e,partner)
                n_checks+=1
c1=n_checks
# Case 2: D=(Y2-y2*)+q ; C_j cap V1 is a 3-subset of X u {y2*} (>=2 in X); e in X cap C_j, e != s
for ys in Y2:
    D=set(Y2)-{ys}|{"q"}; V1=set(V)-D
    assert V1==(set(X)|{"y1",ys,"p"})
    for Cv in itertools.combinations(X+[ys],3):
        assert sum(v in X for v in Cv)>=2
        for s in Cv:
            for e in [v for v in Cv if v in X and v!=s]:
                if s in X:
                    y2=[y for y in Y2 if y!=ys][0]
                    pm=[("p",y2),("q","y1")]+bij([x for x in X if x!=s],[y for y in Y if y not in ("y1",y2)],force=(e,ys))
                else:  # s == y2*
                    pm=[("p","q")]+bij(X,[y for y in Y if y!=s],force=(e,"y1"))
                check_pm(pm,s)
                partner=[b if a==e else a for a,b in pm if e in (a,b)][0]
                assert partner not in D, (ys,Cv,s,e,partner)
                n_checks+=1
print(f"(ii) case D=(X-x0)+q: {c1} (x0,C_j cap V1,s,e) instances, each explicit PM valid and matches e outside D  OK")
print(f"(iii) case D=(Y2-y2*)+q: {n_checks-c1} instances, each explicit PM valid and matches e outside D  OK")
print("(iv) a PM matching e (in (C_j\\D)-s) to a vertex outside D means e's colour class contains no vertex of D, so the colour set of C_j - s is not the colour set of D: matching condition violated.")
print("(v) k_i<=4, sum 10 over 3 sets -> max k_i >= 4:", all(max(t)>=4 for t in itertools.product(range(5),repeat=3) if sum(t)==10), "; multisets:", sorted({tuple(sorted(t)) for t in itertools.product(range(5),repeat=3) if sum(t)==10}))
print("G4 CHECK ALL OK")
```

Output (also in the RERUN log):
```
(i) 5-cliques of DG(7)_1 containing q: 10 = {(X-x0)+q : x0 in X} u {(Y2-y2*)+q : y2* in Y2}  OK
(ii) case D=(X-x0)+q: 500 (x0,C_j cap V1,s,e) instances, each explicit PM valid and matches e outside D  OK
(iii) case D=(Y2-y2*)+q: 500 instances, each explicit PM valid and matches e outside D  OK
(iv) ... matching condition violated.
(v) k_i<=4, sum 10 over 3 sets -> max k_i >= 4: True ; multisets: [(2, 4, 4), (3, 3, 4)]
G4 CHECK ALL OK
```
Item (v) lists the multiset {4, 4, 2} as arithmetically possible. The text excludes it by the uniqueness argument
(n(y1) = 1), not by arithmetic.
