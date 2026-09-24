# P03, n = 19: proof draft for leaves t = 12 and t = 15

**Label: PROOF_DRAFT, not yet audited.** Written 2026-09-24 by a theorist subagent in session
`claude/practical-noether-655iz3`. An adversarial referee pass is running; see
`research/P03_SMALL_ORDER_NOTES.md` §3.1 for the current status. The scripts cited below are in
`src/p03/leaves_t12_t15/`. Their logs are `run_all.log` and `run_m2.log`.

---

# Proof draft: leaves t = 12 and t = 15 (n = 19, α(G) ≥ 3)

**Result: both leaves close by hand, and neither needs anything from the computations now running.**

- **t = 12** closes in five lines. It is the diamond argument of EpsilonPhoenix §7.1: here |W| = 4 with slack 1, exactly their situation at n = 18, t = 11. No computation is involved. It does not use the 4 bases, the minimality of t, or anything about Q beyond Gallai's edge bound.
- **t = 15** closes by a counting argument over "singleton colourings", plus K9-freeness and fact (a). It does not need Lemma B, the 42-edge classification, or the R15 SMS run.
  - The only finite inputs are five facts about the three Gallai graphs DG(7)_m. They are proved by hand below and brute-force checked in 0.7 s.
  - A separate end-to-end SAT check of the whole leaf returned UNSAT for every base.
- **Consequence.** The following holds for every independent triple I and every 9-critical Q ⊆ G − I, with no leaf convention:
  - |Q| ∉ {12, 13, 14, 15}, so Q = K6 ∨ C5 or Q spans G − I.
  - Only t = 11 and t = 16 remain.
  - If this draft survives audit, these leaves no longer need the t = 12 attachment runs (`attach_fast` and `attach_fast_mc` on `base12_*`) or the R15 13-vertex factor enumeration.

**Standing hypotheses.** G is 10-critical with 19 vertices, K9-free, δ(G) ≥ 9 and e(G) ≤ 102. I = {i1, i2, i3} is independent, and Q ⊆ G − I is 9-critical with t = |Q|. W = V(G−I) ∖ V(Q), and H = G[V(Q)].

**Tools.**
- **(D) Diamond lemma** (EpsilonPhoenix §6). In a k-critical graph, no induced K4 − e has all four vertices of degree k − 1.
  - Proof: colour G minus the diamond with k − 1 colours. The centres then keep lists of size ≥ 3 and the tips lists of size ≥ 2.
  - If the tips' lists meet, give both tips a common colour; each centre keeps ≥ 2 colours.
  - Otherwise the tips' lists together hold 4 colours, one of which is missing from the list of centre 1. Put it on the tip that has it, colour the other tip, then colour centre 2 and then centre 1.
  - `t12_check.py` confirms this over all 108,864 list assignments (0 failures).
- **(a) No dominated non-neighbour.** If x ≁ y then N(x) ⊄ N(y). Otherwise 9-colour G − x and give x the colour of y.

## 1. Leaf t = 12 (closed by hand)

Here |W| = 4 and f_9(12) = 56. Define:
- a = Σ_{i∈I}(d(i) − 9),
- b = Σ_{w∈W}(d_{G−I}(w) − 6),
- c = e(H) − 56,
- d = 6 − e(G[W]).

All four are ≥ 0. For b this is because d(w) ≥ 9 and |I| = 3. For c it is because e(H) ≥ e(Q) ≥ f_9(12).

Since I is independent:
e(G) = (27 + a) + (56 + c) + (Σ_w d_{G−I}(w) − e(G[W])) = 101 + a + b + c + d ≤ 102.

So a + b + c + d ≤ 1, which gives three facts:
- At least three vertices w ∈ W have d_{G−I}(w) = 6. Each of them is adjacent to all of I, so d(w) = 9.
- G[W] misses at most one edge, so two of those three vertices, w and w′, are adjacent.
- At least two vertices i, i′ ∈ I have degree 9.

Then {w, w′, i, i′} induces a diamond: ww′ is an edge, i ≁ i′, and w, w′ are both adjacent to i, i′. All four vertices have degree 9, which contradicts (D). ∎

This holds for every 9-critical Q ⊆ G − I of order 12.

## 2. Leaf t = 15 (closed by hand)

### 2.0 Count
Here W = {w} and f_9(15) = 68. Define:
- a = Σ_I (d(i) − 9),
- b = d_{G−I}(w) − 6,
- c = e(H) − 68.

Then e(G) = (27 + a) + (68 + c) + (6 + b) = 101 + a + b + c ≤ 102. So (a, b, c) is one of (0,0,0), (1,0,0), (0,1,0) or (0,0,1).

### 2.1 Structure
Gallai's decomposition together with the Gallai and Kostochka–Yancey edge bounds (recomputed in `q_tables.py`) leaves one form for a 9-critical graph on 15 vertices with ≤ 69 edges: Q = K2 ∨ R. The next lower bound is 71, for K3 ∨ (6-critical on 12). Here R is 7-critical on 13 vertices with e(R) ∈ {41, 42}.

Write Z = {z1, z2}. Then H = K2 ∨ R′ with R′ = H − Z ⊇ R.
- **c = 0:** R′ = R has 41 = f_7(13) edges. By Gallai's extremal theorem R = DG(7)_m with m ∈ {1, 2, 3}:
  - X is a K5 and Y = Y1 ∪ Y2 is a K6 with |Y1| = m;
  - p ~ X ∪ Y1 and q ~ X ∪ Y2;
  - there are no other edges.
- **c = 1:** either R′ = R is 7-critical with 42 edges, or R′ = DG(7)_m + e. In both cases R′ is K7-free, since G is K9-free.

**Notation.**
- N_Q(w) = N(w) ∩ V(Q), with |N_Q(w)| = 6 + b.
- T_i = N(i) ∩ V(Q).
- If b = 0 then w is adjacent to all of I.

**Consequences of (a).**
- **(P1)** If i ≁ z_j, then i ~ w and w ≁ z_j. The only vertex of N(i) that could lie outside N(z_j) is w.
- **(P2)** If w ≁ z_j, then some i ~ w has i ≁ z_j.

### 2.2 Blocking and singleton colourings

**Blocking.** For a 9-colouring φ of H, let O(φ) = [9] ∖ φ(N_Q(w)). For c ∈ O(φ), let φ_c be φ with w coloured c. Say i is *blocked* by φ_c if N(i) meets all nine colour classes of φ_c.

**(★)** Because G is not 9-colourable, every pair (φ, c) with c ∈ O(φ) blocks some i.

Blocking rules:
- **(B1)** If i ~ w and d(i) = 9, then i is blocked iff T_i is φ-rainbow (8 colours) and c ∉ φ(T_i). So i blocks at most one c.
- **(B2)** If i ~ w and d(i) = 10, then i blocks every c when T_i meets all 9 classes, blocks exactly one c when it meets 8, and blocks none otherwise.
- **(B3)** If i ≁ w, then i is blocked iff T_i meets all 9 classes of φ, independently of c.

**Singleton colourings.** Take s ∈ V(R′) and a 6-colouring M of R′ − s with colours 1..6. Define φ_{s,M} by z1 ↦ 8, z2 ↦ 9, s ↦ 7, and M on the rest. This is a 9-colouring of H, and colours 7, 8, 9 are carried by s, z1, z2 alone.

**(S)** If c ∈ O(φ_{s,M}) ∖ {7} blocks i, then s ∈ T_i.

Let n(s) = #{i : s ∈ T_i}. Then:
**(†)** Σ_s n(s) = Σ_i (|T_i| − |T_i ∩ Z|).

### 2.3 Finite facts about R = DG(7)_m

Proof method:
- R̄ is the C5 blow-up p–q–Y1–X–Y2–p, so α(R) = 2.
- Hence 6-colourings of R − s are exactly the perfect matchings of R̄ − s. These are:
  - s = x ∈ X: {p y2, q y1} plus a bijection X − x ↔ Y − {y1, y2};
  - s ∈ Y: {pq} plus a bijection X ↔ Y − s;
  - s = p: {q y1} plus a bijection X ↔ Y − y1;
  - s = q: {p y2} plus a bijection X ↔ Y − y2.
- A set is "always-rainbow in R − s" iff it is a clique of R − s plus the complement pairs that lie in no perfect matching.

The facts:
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

  From this list:
  - **(K)** C ∪ {s} always contains a 6-clique of R.
  - **(K′)** A 6-set that is always-rainbow for two different s is one of the 6-cliques: Y, X + p, X + q, or Y2 + q when m = 1.
- **(D5)** A 5-set that is always-rainbow in R − s for every s outside it is a 5-clique of R.
- **(E)** If R + e is K7-free, then R + e − s is 6-colourable for every s. The forced pairs pq and q y1 are exactly the non-edges that create a K7, namely X ∪ {p, q} and Y ∪ {q}.

All five facts are verified by plain backtracking enumeration in `lemmas_t15.py`, which does not use the matching description.

### 2.4 Cases (0,0,0) and (0,0,1)
Here every i ~ w, d(i) = 9 and |T_i| = 8. R′ − s is 6-colourable for every s: by criticality when R′ = R, and by (E) when R′ = R + e.

Fix any s and any M. Then |O| ≥ 3, and by (B1) each i blocks at most one colour, so the three vertices block three distinct colours. At least two of those colours differ from 7, so by (S) n(s) ≥ 2. Summing, (†) gives 26 ≤ 24, a contradiction.

K9-freeness and (a) are not used here.

### 2.5 Case (1,0,0)
Here c = 0, every i ~ w, i* has degree 10, and |T*| = 9. Now let n(s) count T1, T2 and T*.

Let U be the set of s for which T* meets all 9 classes of φ_{s,M} for every M.
- For s ∉ U, pick an M where T* misses a class. By (B1) and (B2) each of the three vertices blocks at most one colour, and |O| ≥ 3, so n(s) ≥ 2.
- Summing gives 26 − |U| ≤ 25, so U ≠ ∅.
- Take s ∈ U. Then T* ⊇ Z ∪ {s}, and T* ∩ R − s is an always-rainbow 6-set of R − s.
- By (K), T* ∩ R contains a 6-clique C. Then Z ∪ C ∪ {i*} is a K9, a contradiction.

### 2.6 Case (0,1,0)
Here c = 0, all d(i) = 9 and |N_Q(w)| = 7. Since d(w) ≥ 9, w has at least two neighbours in I.

**Sub-case B: w ~ i1, i2 and w ≁ i3.**
- By (P1), i3 ~ z1, z2, so T3 = Z ∪ K3 with |K3| = 7. By K9-freeness, K3 contains no 6-clique.
- For every s there is an M for which i3 is not blocked:
  - if s ∉ K3, colour 7 is missing from N(i3);
  - if s ∈ K3, fact (K) gives an M under which K3 − s is not rainbow.
- For that pair (s, M), since |O| ≥ 2, the vertices i1 and i2 block both colours of O. So s ∈ T1 ∪ T2, and if s ∈ N_Q(w) then s ∈ T1 ∩ T2.
- Hence |T1 ∩ R| + |T2 ∩ R| ≥ 13 + 5 = 18 > 16, a contradiction.

**Sub-case A: w ~ I.**
Let V1 be the set of s ∉ N(w) such that N_Q(w) is φ_{s,M}-rainbow for every M. By (B1) and (S), n(s) ≥ 1 for all s, and n(s) ≥ 2 for s ∉ V1. Then (†) gives
|V1| ≥ 2 + Σ_i |T_i ∩ Z|.

- **W0 (w ≁ z1, z2).** V1 = ∅, because 7 vertices of R − s cannot be rainbow in 6 colours. This contradicts |V1| ≥ 2.
- **W1 (w ~ z1, w ≁ z2).** Every i ~ z1, and I2 = {i : i ≁ z2} is nonempty by (P2). Also |V1| ≥ 8 − |I2|.
  - By (K′), D = N_Q(w) ∩ R is a 6-clique. Then {z1, w} ∪ D is a K8, so no T_i contains D.
  - For s ∈ V1, O = {7, 9}. Colour 9 needs a blocker i ∈ I2 with s ∈ T_i. Colour 7 needs a blocker i ∉ I2 whose C_i = T_i ∩ R is rainbow with all six colours.
  - |I2| = 3: nothing can block colour 7, a contradiction.
  - |I2| = 2: C3 is always-rainbow for at least 6 values of s. By (K′) it is a 6-clique, and Z ∪ C3 ∪ {i3} is a K9, a contradiction.
  - |I2| = 1: then V1 = R ∖ D, the count in (†) is tight, and V1 = T_{i0} ∩ R. The other two i then have T_i ∩ R = D, so T_i ⊇ D, a contradiction.
- **W2 (w ~ z1, z2).** By (P1) every i ~ z1, z2, so T_i = Z ∪ C_i with |C_i| = 6, and N_Q(w) = Z ∪ D with |D| = 5.
  - Then V1 = R ∖ D, with n = 1 on V1 and n = 2 on D.
  - By (D5), D is a 5-clique, so Z ∪ {w} ∪ D is a K8. Hence k_i := |C_i ∩ D| ≤ 4, and Σ k_i = 10.
  - Take s ∈ V1 lying in C_i. The colour missing on D must be blocked by i. So for every perfect matching M of R̄ − s, M matches (C_i ∖ D) − s onto D ∖ C_i.
  - Some k_i = 4. Using (F) twice, this forces m = 1, C_i ∩ V1 = {y1, p} and D ∖ C_i = {q}. It is unique because n(y1) = 1, so the multiset of k_i is {4, 3, 3}.
  - For the two sets with k = 3, D is (X − x0) + q or (Y2 − y2*) + q. In each case there is an explicit perfect matching pairing some e ∈ (C_j ∖ D) − s with p, x0, y2* or y1, all outside D, a contradiction.
  - `w2_check.py` confirms that no triple (C1, C2, C3) is feasible, for m = 1, 2, 3. ∎

## 3. Computations run

All runs were single-threaded under `nice -n 19`, each ≤ 125 s, in `src/p03/leaves_t12_t15/`.

| Script | Checks | Result |
|---|---|---|
| `t12_check.py` | t = 12 arithmetic; diamond list-colouring | OK; 0 of 108,864 list assignments fail |
| `q_tables.py` | Gallai-join tables for t = 12 and t = 15 | only K5 ∨ (4-critical, 7) and K2 ∨ (7-critical, 13) fit the budgets |
| `lemmas_t15.py` | facts (F), (K), (K′), (D5), (E) for m = 1, 2, 3; 7-criticality, α = 2 and ω = 6 of DG(7)_m | all OK, 0.7 s |
| `w2_check.py` | W2 steps 3–5 | 0 feasible triples |
| `endtoend_t15.py` | whole t = 15 leaf by SAT (details below) | UNSAT for every base |
| `sat_witness_check.py` | sanity checks of the SAT encoding | see below |

**End-to-end SAT check (`endtoend_t15.py`).** Its constraints are:
- the exact condition (★) for all 9-colourings of H, enumerated exhaustively: 2,040, 2,400 and 2,520 colourings for m = 1, 2, 3;
- d(w) ≥ 9, d(i) ≥ 9 and e(G) ≤ 102;
- K9-freeness, (P1) and (P2);
- lexicographic ordering of the rows of I.

Results (`run_all.log`, `run_m2.log`):
- **c = 0, all a + b ≤ 1:** UNSAT for m = 1, 2, 3 in 102, 98 and 115 s.
- **(0,0,0), m = 1, without K9 or (a):** UNSAT in 18 s.
- **(1,0,0), m = 1, with K9 but without (a):** UNSAT in 33 s.
- **c = 1, without K9 or (a):** UNSAT in 12–23 s each, for all 11 orbit representatives of DG(7)_m + e and for the Lemma-B graph (1,2,4,4,2). This tests only these instances; the hand proof covers every 7-critical R′.
- These runs mirror which ingredients each hand case uses.

Sanity checks of the encoding (`sat_witness_check.py`):
- Without the K9 constraint, case (1,0,0) is SAT. The witness contains a K9 and is non-9-colourable by an independent colourer.
- With e(G) ≤ 110, the solver finds a K9-free witness that the independent colourer also confirms is not 9-colourable. So a SAT answer of this encoding does correspond to a genuine non-9-colourable graph.

## 4. External inputs, not re-proved here
- Gallai's edge bound f_k(n).
- Gallai's decomposition theorem, including |F| ≥ 2k − 1 for factors with connected complement.
- Gallai's extremal characterization of the 7-critical 13-vertex graphs with 41 edges as DG(7).
- The Kostochka–Yancey bound.
- Non-biplanarity of K9.

Biplanarity is used only through e(G) ≤ 102 and K9-freeness.