# F01: proof of the reduction from the box certificate to p_c^site(Z^2) ≥ 0.556788

Opportunity: PS-L046 · Written 2026-10-03 by an agent session (Daily Discovery Program, level 5–6 step) · Status:
**complete written proof, agent-checked only. No human has reviewed it.**

**Outcome.** Every step of the reduction goes through as written below. I found no failing step. Two changes
compared with the earlier sketch (F01 step 1) and the red-team report (`../../red_team/RED_TEAM_L046-dive_2026-10-03_v8tfe7.md`):

* **Fair order not needed (red-team issue 1(ii)).** A fair processing order is **not** needed. The die-out
  dichotomy in Lemma 4.4 removes it, as in vdBE §2.3.
* **Red-team issue 2 is half right.** The duality input is exactly **Fisher's inequality p_c(S) + p_c(S\*) ≥ 1**.
  This is vdBE Theorem 2.2, which is what F01 originally said. The equality p_c(S) + p_c(S\*) = 1 (Russo 1981;
  Kesten 1982) is true but not needed. What *was* missing is the explicit embedding L ⊆ S\*, which is now given in
  Lemma 1.2.

Sources. van den Berg–Ermakov (vdBE) was re-read today in the reprint as Chapter 2 of A. Ermakov's thesis
(https://ir.cwi.nl/pub/25488/Thesis_AErmakov.pdf, sha256 596ec414…, pp. 23–38, OCR via pdftotext). Theorem, lemma
and page numbers below are the **thesis** numbering. The journal version (Random Struct. Alg. 8 (1996) 199–212)
numbers the main theorem "Theorem 1.1", as the reprinted text itself says on p. 24. I have not seen the journal
page numbers of the individual statements: UNVERIFIED_FROM_MEMORY.

---

## 0. Notation and statement

* S = Z^2 with nearest-neighbour adjacency. S\* is the matching lattice: same vertices, v ~ w iff ‖v − w‖ ∈ {1, √2}.
* For a graph G and a ∈ [0,1], site percolation P_a^G makes the vertices open independently with probability a.
  θ_G(a) = P_a^G(a fixed vertex lies in an infinite open cluster), and p_c(G) = inf{a : θ_G(a) > 0}. These are vdBE
  (2.1)–(2.2), p. 24–25.
* p ∈ (0,1) is the parameter of the auxiliary lattice L, and **q := 1 − p** is the parameter of S. (This follows
  vdBE, whose q is 1 − p.) The target bound is p_c(S) ≥ q.
* **e1, e2** are the unit vectors. For an S-edge {u, w}, "min" is the endpoint with the smaller coordinate sum and
  "max" is the other, so max = min + e_i.

**Theorem A (reduction).** Let p ∈ (0,1) be rational, with q = 1 − p. Suppose there is a family of boxes
B = (U_M, U_m, D_MM, D_Mm, D_mM, D_mm, DR_M, DR_m) that satisfies the finite conditions (C1)–(C6) of §5. Then
p_c^site(Z^2) ≥ q.

**Corollary.** The checker `../../verification/check_boxes_exact.py` verifies (C1)–(C6) in exact rational arithmetic
for the boxes stored in `certified_boxes_0556788.json`:

| p | 1 − p | containments | domination inequalities | min slack (non-root) | min slack (root) |
|---|---|---|---|---|---|
| 110803/250000 = 0.443212 | 0.556788 | 218 | 599 | 1.62e-7 | 1.46e-2 |
| 22161/50000 = 0.44322 | 0.556780 | 218 | 599 | 1.58e-5 | 1.47e-2 |

Hence **p_c^site(Z^2) ≥ 0.556788**.

---

## 1. The lattice L, the variables ε, η, and the comparison with S\*

**Definition 1.1 (vdBE §2.2, p. 26).**
* L has vertex set Z^2 × {0,1}.
* Distinct (x1,x2,x3) and (y1,y2,y3) are adjacent iff their Euclidean distance is 1, or (y1 = x1 and
  y2 − x2 = x3 − y3), or (y2 = x2 and y1 − x1 = x3 − y3).
* Concretely, the edges are the in-layer square edges, the vertical edges (v,0)–(v,1), and the diagonals
  (v,1)–(v+e_i,0) for i = 1, 2.

**Lemma 1.2 (explicit embedding L ↪ S\*).** Define φ(x,y,0) = (x−y, x+y) and φ(x,y,1) = (x−y, x+y+1). Then φ is a
bijection Z^2 × {0,1} → Z^2. It maps every L-edge to an S\*-edge, so L is isomorphic to a spanning subgraph of S\*.

*Proof.*
* **Bijection.** Layer 0 maps onto {(a,b) : a+b even} and layer 1 onto {(a,b) : a+b odd}. Each is a bijection,
  because (x,y) ↦ (x−y, x+y) is injective with image {a ≡ b (mod 2)}.
* **Edges.** Each type of L-edge maps to a difference of norm 1 or √2:

| L-edge | difference of φ | norm |
|---|---|---|
| (x,y,i)–(x+1,y,i) | (1, 1) | √2 |
| (x,y,i)–(x,y+1,i) | (−1, 1) | √2 |
| (x,y,0)–(x,y,1) | (0, 1) | 1 |
| (x,y,1)–(x+1,y,0) | (1, 0) | 1 |
| (x,y,1)–(x,y+1,0) | (−1, 0) | 1 |

∎

The red team checked this mechanically (`../../red_team/rt_embedding_check.out`: 1152 vertices, 4032 edges, 0 bad).
vdBE describe the same subgraph in words ("by deleting every other vertical edge of S\* …", p. 26).

**Definition 1.3 (ε, η; vdBE §2.3, p. 27).** Fix an L-configuration. For v ∈ Z^2, set ε(v) = (s0(v), s1(v)), the
states of (v,0) and (v,1).
* Under P_p^L the ε(v) are i.i.d. with law π: π(00) = q², π(10) = π(01) = pq, π(11) = p².
* For an S-edge with endpoints u = min and w = max, set η(u,w) = 1 iff some open copy of u is L-adjacent to some
  open copy of w.
* By Definition 1.1, the L-edges between the copies of u and w = u+e_i are (u,0)–(w,0), (u,1)–(w,1) and (u,1)–(w,0).
  Therefore

      η = [s0(u) ∧ s0(w)] ∨ [s1(u) ∧ s1(w)] ∨ [s1(u) ∧ s0(w)].        (1.1)

* This formula is derived directly from Definition 1.1. It does not depend on vdBE's column-vector notation, whose
  orientation is ambiguous in the OCR.
* It is the formula in the checker (`eta_true`). The F02 reproduction of all 13 vdBE table entries confirms that it
  matches vdBE's convention.

**Lemma 1.4.** If there is an infinite S-path 0 = u_0, u_1, … with η(u_k, u_{k+1}) = 1 for all k, then (0,0) or
(0,1) lies in an infinite open L-cluster.

*Proof.*
* **Each step is an open L-edge.** η(u_k,u_{k+1}) = 1 gives open copies a_k of u_k and b_{k+1} of u_{k+1} that are
  L-adjacent.
* **Copies of the same vertex connect.** If b_k ≠ a_k, they are the two copies of u_k. Both are open, and they are
  joined by the vertical L-edge.
* **Conclusion.** So a_0, b_1, a_1, b_2, … is an infinite open L-path. It starts at a copy of 0 and visits
  infinitely many distinct vertices. ∎

**Lemma 1.5 (Fisher step; vdBE Lemma 2.4, p. 26).** If θ_S(q) > 0 implies θ_{S\*}(p) > 0, then p_c(S) ≥ q.

*Proof.*
* **Assume the contrary.** Suppose p_c(S) < q.
* **Then S\* percolates at p.** Since p_c(S) < q and p_c(S) is the infimum of parameters with positive
  percolation probability, there exists r < q with θ_S(r) > 0. Monotonicity gives θ_S(q) > 0. Hence
  θ_{S\*}(p) > 0 and p_c(S\*) ≤ p.
* **Contradiction.** Then p_c(S) + p_c(S\*) < q + p = 1. This contradicts **Fisher's inequality p_c(S) + p_c(S\*) ≥ 1**
  (Fisher, J. Math. Phys. 2 (1961) 620–627, using arguments of Harris, Proc. Cambridge Philos. Soc. 56 (1960)
  13–20).
* **Source of the inequality.** The inequality is vdBE Theorem 2.2 (p. 25). Its displayed formula (2.3) is
  illegible in the OCR. Its content is fixed by the text:
  * the proof of Lemma 2.4 says "p_c(S) + p_c(S\*) < 1, which contradicts Theorem 2.2";
  * Remark (ii) says "Since S\* contains S … Theorem 2.2 immediately implies p_c(S) ≥ 1/2".
* **The equality is not needed.** Remark (i) on p. 25 says the reverse inequality has been known "since the early
  eighties". The equality p_c(S) + p_c(S\*) = 1 for the square-lattice site model is due to Russo, Z. Wahrsch.
  verw. Gebiete 56 (1981) 229–237, and Kesten's 1982 book, Ch. 3. Both are UNVERIFIED_FROM_MEMORY, not re-read. It
  is **not** used. ∎

**Lemma 1.6.** If, under P_p^L, the η-connected cluster of 0 is infinite with positive probability, then
θ_{S\*}(p) > 0.

*Proof.*
* **An infinite open L-cluster.** By Lemma 1.4, with positive probability (0,0) or (0,1) is in an infinite open
  L-cluster.
* **Pass to S\*.** By Lemma 1.2, φ carries L into S\*, and the L-configuration is exactly an i.i.d. Bernoulli(p)
  site configuration on S\*. An open L-path is an open S\*-path. So φ(0,0,0) = (0,0) or φ(0,0,1) = (0,1) is in an
  infinite open S\*-cluster with positive probability.
* **Translation invariance.** By translation invariance of P_p^{S\*}, θ_{S\*}(p) ≥ ½ · P(either one) > 0. ∎

So Theorem A follows once we show: **θ_S(q) > 0 ⇒ P_p(the η-cluster of 0 is infinite) > 0.** This is the global
coupling of §4, which needs the local domination of §3 and §5.

---

## 2. The growth (exploration) process and its filtration

Fix any total order ≺ on Z^2 with minimal element 0, for instance by ‖·‖_1 and then lexicographically. As §4 shows,
the argument does not need ≺ to be fair or to have finite initial segments.

**The slots of a vertex v.** v has four neighbours, v+e1, v+e2, v−e1, v−e2.
* The neighbour v+e_i is in a slot of **type M**: the neighbour is the max endpoint of the edge.
* The neighbour v−e_i is in a slot of **type m**.
* By (1.1), whether v (state a) and a neighbour (state b) are ε-adjacent depends only on (a, b) and the slot type:

      f_M(a,b) = η(a,b),   f_m(a,b) = η(b,a).        (2.1)

* If the neighbour x sits in a slot of type t of v, then v sits in a slot of type t̄ of x, where t̄ is the other
  type.

**The process (vdBE §2.3, p. 28), with randomness for the coupling added.**

*Probability space.* It carries:
* the i.i.d. field ε;
* i.i.d. Uniform(0,1) variables V_0, V_1, V_2, …;
* i.i.d. Bernoulli(q) variables ζ_x, x ∈ Z^2.

All three families are independent of each other.

*State.* After step n, the state consists of:
* the set E_n of **examined** vertices, those holding a ξ-value;
* the values ξ(x) for x ∈ E_n, where ξ(x) = 1 means **accepted**;
* the values ω(x) for x ∈ E_n (the coupled S-configuration, §4);
* for each examined x ≠ 0, its **parent** par(x), the processed vertex that examined it.

*Step 0 (root).*
* E_0 = {0}.
* ξ(0) = 1 iff ε(0) ≠ 00.
* ω(0) is built from (ξ(0), V_0) by the monotone coupling of Bernoulli(q) under Bernoulli(1 − q²) (§4). This is
  possible because P(ξ(0) = 1) = 1 − q² ≥ q (condition C6a).

*Step n ≥ 1.*
* **Selection.** Let v_n be the ≺-least accepted vertex that has at least one unexamined neighbour. If there is none,
  the process **dies out**; set N = n − 1 and stop.
* **Children.** The **children** K_n are the unexamined neighbours of v_n, listed in the fixed slot order M1, M2,
  m1, m2.
* **Revealed values.** For each x ∈ K_n, set ξ(x) := η-indicator of {v_n, x}, that is
  ξ(x) = f_{t(x)}(ε(v_n), ε(x)), where t(x) is the type of x's slot at v_n. Set par(x) = v_n, and choose
  ω|_{K_n} from (ξ|_{K_n}, history, V_n) by the kernel of §4. Then E_n = E_{n−1} ∪ K_n.

*Filtration.* F_n is the σ-field generated by step 0 and steps 1, …, n: the identities v_k and K_k, the ξ-values and
the ω-values. It is generated by a random element H_n, the **history**, which takes countably many values.

**Remarks.**
1. Each vertex is selected at most once. After v_n is processed it has no unexamined neighbour, so it is never
   eligible again.
2. Each examined x ≠ 0 receives its ξ-value exactly once, through the single edge {par(x), x}. Call these the
   **tested edges**. They form a tree T_n on E_n (each new vertex attaches to an earlier one).
3. A processed vertex has examined all of its neighbours that were unexamined when it was processed. So any
   neighbour of a processed vertex u that is not u's parent or child was already examined before u was processed.
4. The vertex v_n, when selected, has not been processed. Its only T_{n−1}-neighbour is par(v_n), or it has none if
   v_n = 0 = v_1.

**Lemma 2.1 (history = edge observations; adaptivity).** Fix n and a possible value h of H_{n−1} with ξ(0) = 1 in
h. Let E(h), T(h) and the observed values h(e) ∈ {0,1}, e ∈ T(h), be the examined set, tested edges and ξ-values
recorded in h. Then

    {H_{n−1} = h} = {ε(0) ≠ 00} ∩ ⋂_{e ∈ T(h)} {η(e) = h(e)} ∩ G_h,

where G_h is an event determined by (V_0, …, V_{n−1}) and the ξ-values in h. It does not involve ε.

*Proof.* By induction on n.
* **Base.** For n = 1, H_0 = (ξ(0), ω(0)), and {ξ(0) = 1} = {ε(0) ≠ 00}. ω(0) is a function of ξ(0) and V_0.
* **Step.** Given H_{k−1} = h', the selected vertex v_k and the children K_k are functions of h' alone. The new
  ξ-values are the η-values of the edges {v_k, x}, x ∈ K_k. The new ω-values are a function of (h', new ξ-values,
  V_k).
* **Conclusion.** Intersecting gives the claim. ∎

**Corollary 2.2 (posterior given the history).** Let h be as in Lemma 2.1, and let A ⊆ Z^2 be finite with
A ⊇ E(h). Under P(· | H_{n−1} = h):
* (a) (ε(x))_{x ∉ E(h)} are i.i.d. with law π, and independent of (ε(x))_{x ∈ E(h)}.
* (b) The law of (ε(x))_{x ∈ E(h)} is

      P(ε|_E = σ | h) ∝ ∏_{x∈E} π_x(σ_x) · ∏_{{u,w}∈T(h)} ψ_{uw}(σ_u, σ_w),        (2.2)

  where:
  * π_x = π for x ≠ 0, and π_0(σ) = π(σ)·1[σ ≠ 00];
  * ψ_{uw}(a,b) = 1[f_t(a,b) = h({u,w})], with t the slot type of w at u.

*Proof.*
* **Product form.** By Lemma 2.1 and the independence of ε from (V_k), P(ε|_A = σ, H_{n−1} = h) equals P(G_h)
  times the product of ∏_{x ∈ A} π(σ_x), 1[σ_0 ≠ 00], and ∏_{e∈T(h)} 1[η_e(σ) = h(e)].
* **Why (a).** The last two factors involve only σ|_E, because every tested edge has both endpoints in E(h). The
  remaining factor is ∏_{x∈A\E} π(σ_x).
* **Why (b).** Normalising gives (2.2). ∎

Corollary 2.2(a) is the **freshness of unexamined vertices**. It holds because every tested edge lies inside
E(h). It needs no geometric argument about who could have examined whom. The ω-values in the history do not change
the posterior of ε. They enter only through the factor P(G_h), which does not depend on σ. This is the point that
red-team issue 1(i) asked to have written out.

---

## 3. Exactness of belief propagation, and the law of the offspring

**Lemma 3.1 (tree marginals).** Let T be a finite tree on vertex set E. Let φ_x ≥ 0 be unary weights and ψ_e ≥ 0
pairwise weights on a finite state space Σ. Let P(σ) ∝ ∏_x φ_x(σ_x) ∏_{e∈T} ψ_e(σ_e), with positive total mass.
For a vertex u and a T-neighbour w, define the **subtree belief** of w away from u recursively:

    b_{w\u}(γ) = φ_w(γ) ∏_{y ∈ N_T(w) \ {u}} m_{y→w}(γ),    m_{y→w}(γ) = Σ_δ ψ_{yw}(δ, γ) b_{y\w}(δ).

Then P(σ_u = β) ∝ φ_u(β) ∏_{w∈N_T(u)} m_{w→u}(β).

*Proof.* Root T at u. By induction on the size of the subtree hanging from w, the sum of ∏ φ ∏ ψ over the states of
that subtree, with σ_w = γ fixed, equals b_{w\u}(γ). The edges of different subtrees are disjoint, and each edge
appears exactly once. Summing over everything except σ_u gives the claim. This is the standard sum–product
identity (e.g. Pearl 1988, *Probabilistic Reasoning in Intelligent Systems*, Ch. 4; UNVERIFIED_FROM_MEMORY for the
chapter). ∎

Apply this to (2.2) with T = T(h). The selected vertex v = v_n ≠ 0 has a single T-neighbour, c = par(v), by Remark 4
of §2. Let t_p be the type of c's slot at v. Then

    w_h(β) := P(ε(v) = β | h) ∝ π(β) · Σ_γ 1[f_{t_p}(β, γ) = 1] · b_{c\v}(γ).        (3.1)

Call b_{c\v} the **cavity belief** of c with respect to v. This is the exact posterior. Nothing is conditioned out.

**Lemma 3.2 (offspring law).** On {H_{n−1} = h}, with v = v_n, the conditional law of (ξ(x))_{x∈K_n} is

    μ_h = Σ_β w_h(β) ⊗_{x∈K_n} Bernoulli(φ_{t(x)}(β)),    φ_t(β) := Σ_γ π(γ) 1[f_t(β,γ) = 1].        (3.2)

For v = 0 (step 1), the same formula holds with w(β) ∝ π(β)1[β ≠ 00] and K_1 = all four neighbours.

*Proof.* ξ(x) = f_{t(x)}(ε(v), ε(x)). Each x ∈ K_n is unexamined. By Corollary 2.2(a), given h the ε(x), x ∈ K_n,
are i.i.d. π and independent of ε(v), which has law w_h. Condition on ε(v) = β. ∎

**Fewer than three children (red-team issue 1(iii)).** Let v ≠ 0 have parent slot type t_p, and let s_1, s_2, s_3
be its other three slots, with types given by the multiset {M,M,m,m} minus t_p. Define the **virtual** law on
{0,1}^3,

    ν_w = Σ_β w(β) ⊗_{j=1}^{3} Bernoulli(φ_{type(s_j)}(β)).

μ_h is the marginal of ν_{w_h} on the coordinates of the slots actually occupied by children, so K_n ⊆ {s_1, s_2,
s_3}.

If ν_w ≥_st π_q on {0,1}^3, then every marginal satisfies μ ≥_st π_q on {0,1}^{K_n}. Indeed, for an increasing
A ⊆ {0,1}^{K_n}, the cylinder A × {0,1}^{rest} is increasing in {0,1}^3. A neighbour that is not a child (examined
earlier by someone else) simply does not appear in μ_h. It also does not affect w_h, because it shares no tested
edge with v. This is vdBE's "imaginary child" argument for b2 (p. 30), stated for the exact law.

The root is the same with four slots and (C6b).

---

## 4. The global coupling (vdBE §2.3, written out)

**Lemma 4.1 (one-step Strassen kernel).** Let μ ≥_st π_q on {0,1}^k (k ≤ 4). Then there is a stochastic kernel
κ(· | ξ) on {0,1}^k with:
* Σ_ξ μ(ξ) κ(ω | ξ) = π_q(ω);
* κ(ω | ξ) = 0 unless ω ≤ ξ.

*Proof.* This is Strassen's theorem for finite posets: vdBE Theorem 2.3, p. 26. vdBE cite Strassen, Ann. Math.
Statist. 36 (1965) 423–439, and Liggett, *Interacting Particle Systems* (1985), Ch. II, Thm 2.4, pp. 72–74. The
citations are from vdBE's bibliography, read today. The theorem itself was not re-read: UNVERIFIED_FROM_MEMORY.

For finite {0,1}^k it is also elementary, by max-flow/min-cut or Hall's theorem. Take a coupling Q with Q(ξ ≥ ω) = 1
and set κ(ω|ξ) = Q(ξ, ω)/μ(ξ) when μ(ξ) > 0. ∎

**The kernel and ω.** At step n ≥ 1, on {H_{n−1} = h}, apply Lemma 4.1 to μ_h of (3.2). §5 shows that μ_h ≥_st π_q
on every reachable history. There are countably many histories, so there is no measurability issue. Then draw
ω|_{K_n} from κ_h(· | ξ|_{K_n}) using V_n.

At step 0, set ω(0) = 1[V_0 ≤ q / (1 − q²)] · ξ(0). This is valid because 1 − q² ≥ q.

For x never examined, set ω(x) = ζ_x.

**Lemma 4.2 (ω is Bernoulli(q) site percolation on S).** The field (ω(x))_{x∈Z^2} is i.i.d. Bernoulli(q).

*Proof.* Fix a finite B ⊆ Z^2 and functions g_x : {0,1} → [0,1], x ∈ B. Write ḡ_x = q g_x(1) + (1−q) g_x(0).

The clean filtration is **blockwise**, not sibling-by-sibling. Treat the root as one block and, for each processing
step n, treat K_n as one block. This matters because after ξ|_{K_n} is revealed the conditional coordinates of
ω|_{K_n} need not be independent; what the Strassen kernel guarantees is that after integrating over ξ|_{K_n},
the whole ω-vector has product law conditional on the pre-step history:

    Law(ω|_{K_n} | F_{n−1}) = Σ_ξ μ_h(ξ) κ_h(·|ξ) = π_q^{⊗ K_n}.       (4.1)

Let R_j be the set of vertices of B assigned after j completed blocks and set

    M_j = ∏_{x ∈ R_j} g_x(ω(x)) · ∏_{x ∈ B \ R_j} ḡ_x.

For the root block, P(ω(0)=1)=q. For a child block K_n, (4.1) gives, conditional on F_{n−1},

    E[ ∏_{x∈B∩K_n} g_x(ω(x)) | F_{n−1} ] = ∏_{x∈B∩K_n} ḡ_x.

Thus (M_j) is a bounded martingale at block boundaries. If the exploration stops, or if it runs forever while
leaving some x∈B unexamined, those never-examined coordinates are assigned the independent ζ_x coins. Conditional
on the entire exploration, each such ζ_x has mean functional ḡ_x and the ζ_x are mutually independent, so this
final completion preserves the same product expectation. Therefore

    E ∏_{x∈B} g_x(ω(x)) = ∏_{x∈B} ḡ_x.

Since B and the g_x were arbitrary, every finite-dimensional marginal is product Bernoulli(q). ∎

**Lemma 4.3 (domination on examined vertices).** For every examined x, ω(x) ≤ ξ(x).

*Proof.* At the root, by construction. At step n, κ_h is supported on {ω ≤ ξ}. ∎

**Lemma 4.4 (containment; no fairness needed).** Let C_ω(0) be the ω-open S-cluster of 0, empty if ω(0) = 0, and
let 𝒜 be the set of accepted vertices. Then {|C_ω(0)| = ∞} ⊆ {|𝒜| = ∞} a.s. Every accepted vertex is η-connected
to 0 through accepted vertices.

*Proof.* There are two cases.
* **The process never dies out.** Infinitely many steps occur, and each selects a distinct accepted vertex (Remark
  1). So |𝒜| = ∞.
* **The process dies out after N steps.** Then no accepted vertex has an unexamined neighbour. We show
  C_ω(0) ⊆ 𝒜, which makes C_ω(0) finite because 𝒜 ⊆ E_N.
  * If ω(0) = 1, then ξ(0) = 1 and 0 ∈ 𝒜.
  * Take an ω-open path 0 = y_0, y_1, …, y_k and suppose y_i ∈ 𝒜. Then y_{i+1} is a neighbour of an accepted
    vertex, so it is examined.
  * By Lemma 4.3, ξ(y_{i+1}) ≥ ω(y_{i+1}) = 1, so y_{i+1} ∈ 𝒜.

Hence |C_ω(0)| = ∞ forces the first case.

For the last claim: every accepted x ≠ 0 has ξ(x) = η(par(x), x) = 1, and par(x) is accepted. ∎

**Remarks on the fairness requirement.** Lemma 4.4 is exactly vdBE's argument: "if the above growth process does not
die out, the ε-cluster of 0 is infinite" (p. 28). The requirement "every accepted vertex is eventually processed"
(red-team issue 1(ii)) is therefore unnecessary. It does hold for an order of type ω such as the one above, since a
vertex with finitely many ≺-predecessors is selected within finitely many steps once eligible. The proof does not
use it.

**Root conditioning (red-team issue 1(iv)).** The root is handled as in vdBE. ξ(0) ~ Bernoulli(1 − q²) dominates
ω(0) ~ Bernoulli(q). So the comparison is with θ_S(q) itself, not with θ_S(q)/q, and the posterior of the root is π
conditioned on {≠ 00}, which is the factor π_0 in (2.2).

**Proposition 4.5.** Assume μ_h ≥_st π_q for every reachable history h and every step n ≥ 1, and that 1 − q² ≥ q.
Then θ_S(q) ≤ P_p(the η-cluster of 0 is infinite).

*Proof.* By Lemma 4.2, P(|C_ω(0)| = ∞) = θ_S(q). By Lemma 4.4, that event lies in {|𝒜| = ∞}, and 𝒜 is contained
in the η-cluster of 0. The ε-marginal of the construction is P_p^L. ∎

Together with Lemmas 1.5 and 1.6, Proposition 4.5 proves Theorem A, provided the hypothesis "μ_h ≥_st π_q always"
holds. §5 reduces that hypothesis to the finite conditions (C1)–(C6).

---

## 5. The finite certificate: invariant boxes for all reachable posteriors

**Ratio coordinates.** For a vector g ∈ [0,∞)^Σ with g(11) > 0, Σ = (00, 10, 01, 11), write
ρ(g) = (g(00), g(10), g(01)) / g(11). A **box** is a product of three closed intervals in [0,∞).

All beliefs below have g(11) > 0:
* π(11) = p² > 0.
* For an accepted edge, m(11) = Σ_γ 1[f_t(11,γ) = 1] g(γ) = Σ_{γ≠00} g(γ) ≥ g(11) > 0. This uses (1.1): a vertex
  in state 11 is ε-adjacent to every neighbour state except 00, in both slot types.
* For a rejected leaf, m(11) = π(00) = q² > 0.

Ratio coordinates multiply under pointwise products: ρ(g·g') = ρ(g)ρ(g'), coordinatewise.

**Messages.** For a box X, a slot type t and o ∈ {0,1}, let msg(X, t, o) be the smallest box containing
{ρ(m) : m(α) = Σ_β 1[f_t(α,β) = o] g(β), ρ(g) ∈ X}.

**Lemma 5.2 (corners suffice).** msg(X, t, o) is attained at the corners of X.

*Proof.* Each coordinate of ρ(m) has the form (a·g)/(b·g), with a, b ≥ 0 and b·g > 0 on X. Its partial derivative
in g_i is (a_i (b·g) − b_i (a·g)) / (b·g)². In the numerator the terms containing g_i cancel, so its sign does not
depend on g_i. So the function is monotone in each coordinate separately, and its extremes over a box are attained
at corners. ∎

**Boxes and conditions.** Let t̄ denote the type opposite to t. Write OPT_t for the three possible message boxes from
a non-parent slot of type t:
* absent: {(1,1,1)};
* rejected: msg({ρ(π)}, t, 0);
* accepted: msg(U_{t̄}, t, 1).

The certificate consists of boxes U_t, D_{t_p t_t} and DR_t, for t, t_p, t_t ∈ {M, m}.

The **conditions**, all checked by `check_boxes_exact.py`, are:

* (C1) ρ(π) ∈ U_M and ρ(π) ∈ U_m.
* (C2) For each t_p and each choice of one option box from OPT_{t} for each of the three slot types
  t ∈ {M,M,m,m} − t_p: ρ(π) · ∏ (option) ⊆ U_{t_p}.
* (C3) For each (t_p, t_t), each parent box P ∈ {D_{M t̄_p}, D_{m t̄_p}, DR_{t̄_p}} and each choice of options for
  the two slot types {M,M,m,m} − {t_p, t_t}: ρ(π) · msg(P, t_p, 1) · ∏ (options) ⊆ D_{t_p t_t}.
* (C4) For each t_t and each choice of options for {M,M,m,m} − t_t: (0, ρ(π)_{10}, ρ(π)_{01}) · ∏ (options) ⊆ DR_{t_t}.
* (C5) For each t_p, each P ∈ {D_{M t̄_p}, D_{m t̄_p}, DR_{t̄_p}}, each corner ρ(h) of P and each of the 18 non-trivial
  increasing A ⊆ {0,1}^3: ν_{w}(A) − π_q(A) > 0, where w(β) ∝ π(β) Σ_γ 1[f_{t_p}(β,γ) = 1] h(γ), as in (3.1).
* (C6) (a) 1 − q² ≥ q. (b) The 4-children law of (3.2) for the root, with w ∝ π·1[≠00], satisfies
  μ(A) > π_q(A) for all 166 non-trivial increasing A ⊆ {0,1}^4.

**Lemma 5.3 (subtree beliefs lie in U).** On any reachable history h, let x be an examined, accepted vertex other
than 0, and let t_p be the type of par(x)'s slot at x. Then ρ(b_{x\par(x)}) ∈ U_{t_p}.

*Proof.* By induction on the height of x's subtree in T(h).
* **x has not been processed.** It has no children, so b = π, and (C1) applies.
* **x has been processed.** Each of x's three non-parent slots is in one of three states:
  * empty of children: the neighbour was examined earlier (Remark 3), there is no tested edge, and the message is
    1;
  * a rejected child y: a leaf with b_{y\x} = π and edge value 0, giving the "rejected" option;
  * an accepted child y: its message is msg applied to b_{y\x}, with edge value 1, and ρ(b_{y\x}) ∈ U_{t̄} by
    induction, because x sits in a slot of type t̄ of y.

  So ρ(b_{x\par(x)}) = ρ(π) · ∏ (messages) lies in one of the products in (C2). ∎

**Lemma 5.4 (cavity beliefs lie in D or DR).** On any reachable history h, let u be a processed vertex and y a child
of u. Then:
* if u = 0, ρ(b_{u\y}) ∈ DR_{t(y)};
* otherwise, ρ(b_{u\y}) ∈ D_{t_p(u) t(y)}.

Here t(y) is the type of y's slot at u, and t_p(u) is the type of par(u)'s slot at u.

*Proof.* By induction on the depth of u.
* **Depth 0 (the root).** b_{0\y} = π_0 · ∏_{other slots} (messages). The other three slots are empty, rejected or
  accepted, as in Lemma 5.3. So (C4) applies.
* **Depth ≥ 1.** Let d = par(u). Then b_{u\y} = π · m_{d→u} · ∏_{two other slots} (messages), where
  m_{d→u}(α) = Σ_γ 1[f_{t_p(u)}(α,γ) = 1] b_{d\u}(γ).
  * u sits in a slot of type t̄_p(u) of d, so by induction ρ(b_{d\u}) ∈ D_{x t̄_p(u)} for some x, or in DR_{t̄_p(u)}.
  * Lemma 5.3 controls the two other slots.
  * So (C3) applies. ∎

**Proposition 5.5.** Assume (C1)–(C6). Then μ_h ≥_st π_q for every reachable history h and every step n ≥ 1.

*Proof.* There are two cases.
* **Step 1 (the root).** This is (C6b), with the marginal argument of §3 for fewer than 4 children.
* **Step n ≥ 2.** Let v = v_n and c = par(v).
  * c is processed. By Lemma 5.4, ρ(b_{c\v}) lies in one of the three boxes P listed in (C5) for t_p = the type of
    c's slot at v.
  * For a fixed increasing A, the map ρ(h) ↦ (ν_w(A) − π_q(A)) · Z(h) is affine in ρ(h), with Z > 0 the normaliser
    of w. The reason: Σ_β π(β)(Σ_γ 1[f(β,γ)=1] h(γ)) (P_β(A) − π_q(A)) is linear in h.
  * By (C5) this quantity is positive at every corner, hence on the whole box, which is the convex hull of its
    corners. So it is positive at the actual cavity belief, and ν_{w_h} ≥_st π_q.
  * The marginal argument of §3 then gives μ_h ≥_st π_q. ∎

**Proof of Theorem A.** Combine Proposition 5.5 with (C6a), then Proposition 4.5, Lemma 1.6 and Lemma 1.5. ∎

**What the box model over-approximates, which is safe.** The model drops several constraints of the real process:
* geometric constraints of Z^2, such as which slot combinations can occur together;
* order constraints, such as which neighbours can already be examined;
* the fact that the parent box is one specific D or DR box.

It takes all combinations. This only enlarges the boxes that must be invariant. The certificate is a sufficient
condition. The real reachable set may be strictly smaller (cf. red-team issue 8).

**Two differences between the checker and A2.**
* **Unions instead of hulls.** The checker uses separate products for each option combination and each parent box,
  instead of hulls of the union. This gives 218 containments and 6 × 4 × 18 = 432 non-root domination inequalities
  (D and DR boxes have a degenerate 00-coordinate, ρ_00 = 0, so 4 corners each), plus 1 + 166 root checks, for 599
  in total. A2 (10 containments, 310 inequalities) checks hulls, which is a stronger requirement. Both pass.
* **No symmetry reduction.** No e1 ↔ e2 symmetry is used. The model is indexed by slot types only, and by (2.1) the
  local factor depends only on the slot type. The reduction to types is therefore exact, not a symmetry argument.

---

## 6. Step-by-step comparison with van den Berg–Ermakov's reduction

| step | vdBE (thesis Ch. 2) | here | new? |
|---|---|---|---|
| Lattice L, ε, η | §2.2–2.3, pp. 26–27 | Def. 1.1, 1.3; η derived from the L edge list (1.1) | no (same objects) |
| L ⊆ S\* | in words, p. 26 ("deleting every other vertical edge of S\*") | explicit bijection φ, Lemma 1.2 | presentation only |
| Duality input | Theorem 2.2 = Fisher's inequality p_c(S)+p_c(S\*) ≥ 1; Lemma 2.4 | Lemma 1.5 (same argument) | no |
| Growth process | §2.3, p. 28: total order, ≺-least accepted vertex with an unexamined neighbour, ξ = η to parent | identical (§2) | no |
| Global coupling | "using Theorem 2.3 for each step … and standard arguments" (p. 28) | Lemmas 4.1–4.4 written out: kernel, martingale proof that ω is product, die-out dichotomy, root domination 1 − q² ≥ q | written proof; root condition made explicit |
| Conditioning information | Lemma 2.5 (p. 29): condition out everything outside W = {b1, b2, b3, c, d}; keep ε(d) as a point value (48 events of class M, Prop. 2.6) and require domination for **each** event | keep the **whole** history; Lemma 2.1 and Cor. 2.2 show it is a set of edge observations on a tree; Lemma 3.1 gives the exact posterior of v_n by belief propagation | **new** |
| Offspring law | mixture over ε(b2) of ν_α (eq. 2.6), for each E ∈ M | the same mixture (3.2), with the exact posterior weights w_h | same formula, different weights |
| Worst case | min over 48 point-conditioned events; Lemma 2.9 finds min P(ε(c) = 11 \| E) = (1−q²)/(2−q²), attained by an extreme E (ε(d) = point mass) | worst case over a certified invariant box family containing **all** reachable posteriors of arbitrary depth (Lemmas 5.3, 5.4) | **new** |
| Fewer children of b2 | "imaginary copies"; marginals of a dominating law dominate (p. 30) | same marginal argument (§3) | no |
| Fewer brothers of b2 | "imaginary" brothers, mixture argument (p. 30) | "absent" option in the box recursion (message ≡ 1) | different mechanism, equivalent role |
| Finite check | mixture μ̂ (Prop. 2.10), 13 inequalities at p = 0.444 (by hand or computer) | 218 box containments + 599 inequalities in exact rationals (computer) | new certificate |
| Result | p_c > 0.556 (method's exact value 0.5560829, F02) | p_c ≥ 0.556788 | +0.0007 |

**What exactly is new.** vdBE's Remark (iv) (p. 36) says that including more information ("the parent of d and the
brothers of c, but also (at least) the children of b3") would improve the bound, but not by enough to justify the
work. The new ingredients are:
1. **No local window at all.** The full history is used, through the observation that the history of the vdBE
   growth process is a set of edge observations forming a tree (Lemma 2.1, Cor. 2.2), so the exact posterior is a
   product of belief-propagation messages (Lemma 3.1).
2. **An invariant set of beliefs.** A finite family of boxes, closed under one step of the belief recursion, contains
   every reachable posterior. This turns the unbounded conditioning into a finite exact check (§5).
3. **The global coupling written in full.** The pieces are:
   - the martingale proof that ω is product;
   - the die-out dichotomy, which removes any need for a fair order;
   - the root condition 1 − q² ≥ q, which vdBE leave implicit.

   This item is presentation, not new mathematics.

The method of points 1–2 is the natural formalisation of vdBE Remark (iv). It is close in spirit to the
Markov-process and stochastic-ordering growth-process approach of Yu and Wierman (J. Appl. Probab. 2021, abstract
only read by the red team). I have not read that paper, so I make no claim about its details (UNVERIFIED).

---

## 7. Residual risks (honest list)

* **Agent-only review.** Every check was done by agents. A probabilist should read §2–§5. The steps most worth
  checking are Lemma 2.1 (adaptivity), Lemma 4.2 (product law of ω under adaptive revelation) and Lemma 5.4 (the
  cavity induction).
* **Proof of the box conditions is only as good as the checker.** The checker implements (C1)–(C6) from this
  document. It shares no code with `work/`, but it was written in the same session as this proof. An independent
  re-implementation by a third party would remove that correlation. The red team's `rt_independent_certifier.py`
  is a partial one: it agrees to 6 digits.
* **Thin margin.** The slack at 0.556788 is 1.6e-7. It is exact, so it is valid, but 0.55678 (slack 1.6e-5) is the
  more robust headline. Both are certified.
* **Citations not re-read.** Strassen's theorem (only its finite case is needed, which is elementary) and Fisher's
  inequality (classical, and also implied by the Russo–Kesten equality) are cited via vdBE's bibliography. Neither
  original was re-read.
