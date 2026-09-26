# P02: order-4 R-cycles — theory of the 19/21 sets on Z/2×Z/8 triples

Written 2026-09-25 (about 18:10 UTC) on branch `claude/optimistic-babbage-asvdof` by the THEORY agent of the workflow
`p02-order4-cycles`. **Finalised 2026-09-26** by the fix stage, which added the final results of the whole order-4
workflow (§9, with the resume commands), the prior art (§10) and the dispositions of the review findings (§11).
It also inserted attributions where a statement below is already in the literature. Scripts and outputs:
`results/P02/order4_theory/` (§8); the search code is `src/p02/order4.py` (`src/p02/ORDER4_README.md`). Conventions
and notation follow `research/P02_FROZEN_STATEMENT.md` and `research/P02_STRUCTURE.md` (R3/R4/R5, d±, e±, hub
curve E_T, S, R). **Notation warning for the literature:** Dujella's papers write P = (0, 1) and S = (1/abc, rst/abc),
so Dujella's S is our R and Dujella's P is our S.
Labels: `PROOF_DRAFT` (derivation plus a symbolic or exact computer check, not refereed), `VERIFIED_FINITE_RESULT`
(an exact finite computation), `EXPERIMENTAL_SIGNAL` (heuristic or incomplete search), `CONJECTURE`. Nothing here is
`SOLVED`. Rank statements use PARI 2.15.4 `ellrank` upper bounds (2-descent, plus the Cassels pairing where it helps;
§9.3), trusted as in `src/p02/mw.py` (A1).

**No septuple and no almost-septuple was found. Nothing was saved under `results/P02/candidates/`.** All 25
order-4 triples below are accepted by both verifiers (`--size 3 --strict`), and 20 sample 4-cycle 7-sets are
rejected by both with exactly the two diagonal pairs failing (§1.7). The final state of 2026-09-26 (§9): 39
order-4 triples, all accepted by both verifiers, and 13522 diagonals tested exactly, none a square.

## 0. Summary

1. **Items (1)–(4) of the probe are proved** (`PROOF_DRAFT`; 59 sympy identities in all, every one true). The
   order-4 criterion and the torsion Z/2×Z/8 are **not new**: they are Lemma 1(iii) of Dujella–Mikić (2020) (§10).
   Two corrections:
   * the criterion has a symmetric form: R has order 4 with 2R = T_A iff **1/(1+AB) + 1/(1+AC) = 1/(1+BC)**,
     i.e. iff √(1+AB), √(1+AC), √(1+BC) are proportional to 1/X₂, 1/X₁, 1/H for a Pythagorean triple
     X₁² + X₂² = H². This is an algebraic reformulation of the Dujella–Mikić factor, and the exact form was not
     seen in print (audit §3.4);
   * item (3) mislabels the almost-septuple: Q = T ∪ {d₁, d₃} with x = d₀, y = d₂ needs **d₁d₃ + 1** = □ (Q must be a
     quintuple); with d₀d₂ + 1 = □ the almost-septuple is T ∪ {d₀, d₂} + [d₁, d₃]. The 7-set is 20/21 iff exactly one
     diagonal is a square and 21/21 iff both are.
   Both diagonals are explicit: u₀ = d₀d₂ + 1 = f(d₀) (the probe's closed form) and **u₁ = d₁d₃ + 1 = ρ(u₀)** for an
   explicit Möbius involution ρ (§1.6).
2. **All order-4 triples** (`PROOF_DRAFT`, §2). Every one comes from a Pythagorean triple (X₁, X₂, H) and a rational n
   with (n² − X₁²)(n² − X₂²)(n² − H²) = Y² ≠ 0 (a genus-2 curve D per Pythagorean triple); the probe's Kubert recipe
   is the same family (m = 4μ/(1 − μ)). E_T ≅ y² = x(x + X₁⁴)(x + X₂⁴). Torsion S gives exactly the regular triples
   (the curve C8) and nothing else. J(D) ~ E_T × E″ with E″ : y² = (U − 1)(U − c²)(U − s²), torsion Z/2×Z/4, not
   isogenous to E_T for the six values of μ tested.
3. **Infinitely many non-regular order-4 triples, all of positive rank** (`PROOF_DRAFT`, §2.6; not in the repository
   before). The Γ **curves** are prior art: the first two are curves of Dujella–Peral's §5 positive-rank Z/2×Z/8 family,
   checked here. That family uses regular triples with R of infinite order; the order-4 triples on these curves were not
   in the prior-art input (§10). If X₁² + X₂² = H²
   and X₁² − X₁X₂ + X₂² = n², then
   **T(X₁, X₂) = { H(X₁−X₂)/(X₁X₂), X₁²/(HX₂), −X₂²/(HX₁) }** is a Diophantine triple with R of order 4
   (1+ab = n²/X₂², 1+ac = n²/X₁², 1+bc = n²/H²). These (X₁ : X₂) form an elliptic curve Γ of conductor 192 and rank 1,
   no member is regular, so S has infinite order and **rank E_T(Q) ≥ 1 for every member**. First members: the probe's
   {−64/255, 119/120, 225/136}, then triples of height 1.3·10⁷ and 1.3·10¹⁴. These come from the order-4 torsion of E″.
4. **The surface of all order-4 triples is of general type** (`PROOF_DRAFT` sketch, §2.7), so by Bombieri–Lang
   (`CONJECTURE`) its rational points lie on finitely many curves of genus ≤ 1 (two are known: C8 and Γ) plus finitely
   many sporadic points. A search over 1 ≤ q < p ≤ 100 (n-height ≤ 3·10⁴) finds 22 triples: 2 regular, 2 Γ,
   18 sporadic (20 of them already with p ≤ 60).
5. **The diagonal curve X_T** (`PROOF_DRAFT` + `VERIFIED_FINITE_RESULT`, §3): genus 3 for every order-4 triple;
   (Z/2)³ acts; σ and τσ are fixed-point free, Y_T, Z_T have genus 2; **J(X_T) ~ E_T × F_Y × F_Z** with the explicit
   F_Z : z² = uΔ(u), F_Y : z² = −u L(u) Δ(u) (formulas in §3.3), and J(Y_T) ~ E′ × F_Y, J(Z_T) ~ E′ × F_Z. Checked by
   direct point counts of X_T, Y_T, Z_T over F_p (5 triples, 78–83 primes each: all agree).
6. **The rank-0 route of the probe's item (6) never applies** (`VERIFIED_FINITE_RESULT` for 24 triples, §4): F_Y and F_Z
   always carry *natural points* (from the degenerate cycle through S and from the order-8 torsion) of infinite order;
   ranks are 1–6. The twelve finer "coset curves" also have rank ≥ 1 (8 triples, 96 curves). A search of X_T(Q) through
   Y_T and Z_T up to height 5·10⁴ finds only natural points: **no 4-cycle almost-septuple** through any of the 24 triples.
7. **Septuples** (§5). Both diagonals are squares iff (√u₀, √ρ(u₀)) is a point of the genus-1 curve
   **G_T : Z² = (w² − u_R)(u_R w² − u_R² + k)**. G_T always has 8 rational points (above the fixed points of ρ, coming
   from the order-8 torsion of E_T). **Theorem** (`PROOF_DRAFT`): if rank Jac(G_T)(Q) = 0 and #Jac(G_T)(Q)_tors = 8,
   there is no septuple T ∪ {4-cycle}. It applies (certified rank 0) to **11 of the 24 triples** of §4.1 and to 2 of the 7
   further triples found by the BUILD agent (13 of 31 in all; **19 of 39** in the final count of §9.3), among them the regular
   C8 members n = 2 (rank 0) and n = 4 (rank 1, no generator known) and the probe triples {−1189/280, −567/290, −3200/1827}
   and {−12800/38181, −979/3120, 16731/7120}. G_T degenerates to genus 0 exactly on the Γ-family. The septuple curve
   W_T = X_T ×_{E_T} τ_R*X_T has genus 9 (genus 5 on the Γ-family).
8. **Literature** (§10, superseding §6). The criterion, the torsion, the half of R, "regular ⟺ R = ±2S", the regular
   order-4 family C8 and the Γ curves are in Dujella's papers. The harmonic form is an algebraic reformulation of
   Dujella–Mikić's criterion. The prior-art input found nothing on the rest: the 19/21 R-orbit sets, the
   Pythagorean parametrisation, the order-4 triples on the Γ curves and the sporadic ones, X_T, G_T, Theorem 5.3,
   and the diagonal search. The web audit `research/P02_ORDER4_PRIOR_ART_2026-09-25.md`
   agrees: `PRIOR_ART_FOUND` for the first group, and `NO_PRIOR_STATEMENT_FOUND_2026-09-25` for the 19/21 statement
   (whose ingredients are published), the order-4 triples on the Γ curves, and the diagonal searches. That label is
   not a novelty claim.
9. **Final results** (§9, 2026-09-26).
   * **Triples:** 39 order-4 triples, 38 of them searched. This counts 12 added by a cheap Pythagorean μ-box
     search and by imports; 7 of the 12 are new to the repository.
   * **Diagonals:** 13522 tested exactly, **0 squares**, so there is no almost-septuple and no septuple.
   * **Septuples:** Theorem 5.3 excludes them at every height for **19 of the 39** triples. Two of these come
     from isogeny-class descents, and 9 of the rank-0 bounds need the Cassels pairing.
   * **Recommendation:** stop scaling; keep the cheap parts.

## 1. The mechanism: proofs of items (1)–(4)

### 1.1 Setup

T = {a, b, c}, r² = ab+1, s² = ac+1, t² = bc+1 (r, s, t ≠ 0). E_T : y² = h(x) = (ax+1)(bx+1)(cx+1) (the "E_abc
model"); the monic model is X = abc·x, Y = abc·y, Y² = (X+bc)(X+ac)(X+ab). S = (0, 1), R = (1/abc, rst/abc),
T_v = (−1/v, 0) for v ∈ T. By the 2-descent criterion (`src/p02/mw.py` §1), x ≠ 0 extends T iff x = x(P) with
P ∈ S + 2E_T(Q) ("coset points").

The identities below are proved with sympy in `symbolic_proofs.py` (ids in brackets). A generic triple is
parametrised rationally by (a, r, λ): b = (r²−1)/a, K = b/a, u = 2(λ−K)/(K−λ²), s = 1+u, t = 1+λu, c = (s²−1)/a
[A1]; a generic point P = (x, y) lives in Q(a, r, λ, x)[y]/(y² − h(x)). So each identity is proved for all triples
and all points of E_T.

### 1.2 R ∈ 2E_T(Q) explicitly (`PROOF_DRAFT` [A2a–c])

R′ = ((1 + st + rt + rs)/abc, (r+s)(s+t)(r+t)/abc) lies on E_T and 2R′ = R. (In the monic model X(R′) = X(R) +
α₁α₂ + α₁α₃ + α₂α₃ with α = (t, s, r), the halving formula.) *Prior art:* this half is stated in Dujella–Mikić
(2020), §2 ("S = 2R" in their notation, §10).

### 1.3 R-edges (`PROOF_DRAFT` [A3a, A3b, A4a, A4b])

For every point P = (x, y) of E_T:
* {x(P+R), x(P−R)} = {e₊, e₋}(T ∪ {x}): their sum is 2[(a+b+c+x)(abcx+1) + 2(abc+abx+acx+bcx)]/(abcx−1)² and their
  product F₄(a,b,c,x)/(abcx−1)², Dujella's formulas [A3];
* **x(P)·x(P ± R) + 1 = ((rst·x(P) ∓ y(P)) / (abc·x(P) − 1))²** [A4].

Since R ∈ 2E, P ± R is a coset point iff P is. So for every coset point P, T ∪ {x(P), x(P±R)} is a Diophantine
quintuple whenever its entries are distinct and nonzero: the probe's item (1). A4 gives the compatibility square with
its exact root and sign. Its zero set: x(P)x(P+R) = −1 iff y(P) = rst·x(P). The line y = rst·x meets E_T in R and in two
points Z₁, Z₂ with **x² − (a+b+c+abc)x − 1 = 0** [A5], so x(Z₁)x(Z₂) = −1. These are rational iff
(a+b+c+abc)² + 4 is a square.

### 1.4 Order-4 criterion and torsion (`PROOF_DRAFT` [A8a–c, B4])

Monic model, e_A = −BC: **X(2R) − e_A = ((1+BC)² − BC(A−B)(A−C))² / (4r²s²t²)** [A8a]. R is not 2-torsion (rst ≠ 0),
so R has order 4 iff 2R ∈ E[2] iff 2R = T_A for some labelling (A, B, C) iff

  (1+BC)² = BC(A−B)(A−C)  ⟺  A²BC − AB²C − ABC² − 2BC − 1 = 0  ⟺  **1/(1+AB) + 1/(1+AC) = 1/(1+BC)**   [A8b, A8c].

At most one labelling holds (2R is one point). Then R = 2R′ with R′ of order 8 (§1.2), E_T(Q)_tors ⊇ Z/2×Z/8, hence
= Z/2×Z/8 by Mazur (MEMORY), and 2E(Q)_tors = ⟨2G₈⟩ = {O, ±R, T_A}, so R = ±2G₈ for any G₈ of order 8 in the cyclic
factor. All four halves of ±R are rational [B4].

*Prior art (§10).* The first form of the criterion and the torsion statement are Lemma 1(iii) and §3 of
Dujella–Mikić (2020). They write "(ab+1)² = ab(c−a)(c−b)" for 2S′ = C′, where their S′ = (1, rst) is our R on the
monic model. The audit (§10) labels the harmonic form `PRIOR_ART_FOUND` in substance, as an algebraic reformulation
of that factor. The Pythagorean parametrisation of §2.1 was not found in the sources it read.

### 1.5 The 4-cycle lemma with all degeneracies (`PROOF_DRAFT`)

Let 2R = T_A, P ∈ S + 2E_T(Q), and d_i = x(P + iR), i ∈ Z/4 (P + 4R = P). Then:

1. **T-pairs** (12 pairs): v·d_i + 1 = □ for v ∈ T (coset). It is 0 iff P + iR = T_v, a 2-torsion point.
2. **Adjacent pairs** (d_i, d_{i+1}), 4 pairs: squares by A4. d_i·d_{i+1} + 1 = 0 iff P + iR ∈ {Z₁, Z₂} (§1.3), so at
   most the two cycles through Z₁ and Z₂ contain a zero adjacent square.
3. **Diagonals**: u₀ = d₀d₂ + 1 = f(d₀) and u₁ = d₁d₃ + 1 = ρ(u₀) (§1.6); they are not squares in general.
4. **Values**: d_i = ∞ iff P + iR = O. d_i = d_j (i ≠ j) iff P + iR = ±(P + jR) iff (i−j)R = O (impossible) or
   2P = −(i+j)R, so only if 2P ∈ ⟨R⟩, i.e. P is torsion. d_i = 0 iff P + iR = ±S. d_i = v ∈ T iff P + iR = ±P_v with
   x(P_v) = v, which needs v² + 1 = □ (then P_v is a coset point). Inside T nothing is zero or repeated (1+BC =
   n²/H² ≠ 0 etc., §2.1).

**Lemma.** For P ∈ S + 2E_T(Q) of infinite order with P + iR ∉ {±S} ∪ {±P_v} (finitely many exceptions), the 7-set
T ∪ {d₀, d₁, d₂, d₃} has seven distinct nonzero elements, and all 21 values uv + 1 are squares except possibly u₀
and u₁. Zero squares can only occur on the cycles through Z₁, Z₂ (item 2) and where u₀ = 0 or u₁ = 0. **It is 20/21 iff
exactly one of u₀, u₁ is a square, and 21/21 iff both are.** The almost-septuple is T ∪ {d₀, d₂} + [d₁, d₃] when u₀ = □,
and T ∪ {d₁, d₃} + [d₀, d₂] when u₁ = □ (this corrects the labelling in item (3) of the probe).

For torsion P (possible only if S ∈ E_tors + 2E(Q), e.g. regular T) the cycle is degenerate. For the order-8 points P
(halves of ±R) one gets d₁ = d₂ (2P = R) or d₀ = d₁ (2P = −R).

### 1.6 The two diagonals in closed form (`PROOF_DRAFT` [A6a, A6b, A7, C1, C2])

Translation by T_A: x(P + T_A) = φ(x) = −1/A + (A−B)(A−C)/(ABC(Ax+1)) and y(P + T_A) = −(A−B)(A−C)·y/(BC(Ax+1)²).
When 2R = T_A, d₂ = φ(d₀), and

  **u₀ = d₀d₂ + 1 = f(d₀) = N(d₀) / (BC(A d₀ + 1)),  N(x) = BC + κx − BCx²,  κ = ABC + A − B − C**   [A7].

This is the probe's item (4), now proved symbolically. Since A d₀ + 1 is a square for coset points, u₀ = □ iff
BC·N(d₀) = □. Also u₁ = d₁d₃ + 1 = e₊e₋ + 1 = G(d₀)/(ABC·d₀ − 1)², G(d) = (p²+1)d² − 2(s₁+3p)d + (s₁² − 4s₂ − 3)
(p = ABC, s₁ = ΣA, s₂ = ΣAB; the frozen statement §4), and [C1, C2]

  **u₁ = ρ(u₀),  ρ(u) = u_R + k/(u − u_R),  u_R = 1 + 1/(ABC)²,  u_L = 1 + 1/(BC),  k = (u_R − u_R′)(u_R − u_L),**

where u_R, u_R′ are the roots of Δ(u) = (ABC·u − κ)² − 4B²C²(u − 1) (u_R = 1 + x(R)² is a root on order-4 triples
[A10]). ρ is the involution of the u-line induced by translation by R (§5.1).

### 1.7 Verification record (`VERIFIED_FINITE_RESULT`)

* `symbolic_proofs.py`: 59 identities, all true (about 20 s).
* `cycle_check.py 2`: on the 20 triples of §4 for which PARI finds points of E_T (all generators, except one of two for
  #23, #24), coset points P = S + 2ΣmᵢGᵢ + iR (|mᵢ| ≤ 2): every nondegenerate cycle misses exactly the
  two diagonals (720 cycles counted with rotation), and
  u₀ = f(d₀), u₁ = G(d₀)/(ABCd₀−1)², (u₁ − u_R)(u₀ − u_R) = k hold exactly.
* Both verifiers on one nondegenerate cycle per triple (20 7-sets, `cycles_certs.jsonl`): REJECT, nonsquare pairs
  exactly [[4,6],[5,7]] (1-based: (d₀, d₂) and (d₁, d₃)), no zero square, for A and B alike. The 25 triples (the 24 of
  §4.1 and the third Γ-member of §2.6; `triples_certs.jsonl`):
  ACCEPT, `--size 3 --strict`, no zero square, for A and B alike.

## 2. All order-4 triples (item (5) of the probe)

### 2.1 Parametrisation and completeness (`PROOF_DRAFT` [B1–B3, B6])

Let μ ∈ Q∖{0, ±1}, β = (1+μ²)/(1−μ²), γ = (1+μ²)/(2μ), so that (1/β)² + (1/γ)² = 1, i.e. (β²−1)(γ²−1) = 1. Let
w, y ∈ Q* with

  **D_μ : y² = (1 − w²)(β² − w²)(γ² − w²)**   (genus 2).

Then A = y/(w(1−w²)), B = y/(w(β²−w²)), C = y/(w(γ²−w²)) is a Diophantine triple with 1+BC = 1/w², 1+AC = β²/w²,
1+AB = γ²/w², ABC = y/w³, and 2R = T_A [B2a–e]. E_T ≅ E_μ : Y² = (X+1)(X+β²)(X+γ²) via X_T = (X_μ + w²)/w²; there
R = (0, βγ), T_A = (−1, 0), S = (−w², y) and X(P + T_A) = −X/(X+1) [B3, B6].

**Completeness.** Let T be any order-4 triple, labelled so that 2R = T_A. Put w = 1/√(1+BC), β = √(1+AC)·w,
γ = √(1+AB)·w (any signs). The criterion gives (β²−1)(γ²−1) = 1, so (1/β, 1/γ) is a rational point of the unit circle
other than (±1, 0), hence equals ((1−μ²)/(1+μ²), 2μ/(1+μ²)) for μ = (1/γ)/(1 + 1/β). With y = ABC·w³ the formulas
above return (A, B, C): e.g. 1 − w² = BC/(1+BC), so y/(w(1−w²)) = ABC·w²·(1+BC)/BC = A, and likewise for B, C
(checked on all 25 triples by `o4lib.mu_data`).

*Prior art (§10).* Dujella (Glasnik 2007) proved that every curve with torsion Z/2×Z/8 is induced by a triple, of the form
{2T/(T²−1), (1−T²)/(2T), (6T²−T⁴−1)/(2T(T²−1))}. Those triples have ab = −1, a zero square. The completeness statement
here answers a different question: which triples without zero squares have R of order 4 on a given curve (the
points of D_μ).

**Pythagorean form.** With μ = q/p, X₁ = p² − q², X₂ = 2pq, H = p² + q² (or any rational multiple) and n = H/w:

  **1 + BC = (n/H)², 1 + AC = (n/X₁)², 1 + AB = (n/X₂)²,  (n² − X₁²)(n² − X₂²)(n² − H²) = Y²,**
  A = ±H·Y/(X₁X₂(n² − H²)), B = (n²/X₂² − 1)/A, C = (n²/X₁² − 1)/A.

**The curve** [G2]: E_T ≅ y² = x(x + X₁⁴)(x + X₂⁴) over Q.

### 2.2 The probe's Kubert recipe is the same family (`PROOF_DRAFT` [B7a, B7b, G1])

Kubert's Z/8 curve E_t (b = (2t−1)(t−1), c = b/t) has 2-division cubic (x − t² + t)·q_t(x) with
disc q_t = (2t−1)⁴(8t²−8t+1) [G1], so full 2-torsion iff 8t²−8t+1 = □, i.e. t = 2(m+4)/(8−m²). Then the roots e₁, e₂,
e₃ are explicit, R = 2·(0, 0) has (X_R − e₂)² = (e₂−e₁)(e₂−e₃) (2R = T₂), and α₁²/α₂² = β², α₃²/α₂² = γ² with
β, γ of **μ = m/(m+4)** [B7b]. So E_{t(m)} ≅ E_μ with R ↦ R, and the probe's D_t is D_μ after w ↦ α_A·w. Every
Z/2×Z/8 curve is some E_μ (§2.1 completeness does not need Kubert or Mazur).
Probe triples: t = −5/7 ↔ m = 6 ↔ μ = 3/5; t = −14 ↔ μ = 2/5; t = −24/41 ↔ μ = 3/13 (up to the symmetries
μ ↦ −μ, 1/μ, (1−μ)/(1+μ), which fix {β², γ²}).

### 2.3 Torsion S gives exactly the regular triples (C8) (`PROOF_DRAFT` [B5a, B5b, B8])

S is not 2-torsion (y ≠ 0) and S ≠ ±R (w ≠ 0). Let S be torsion, so S ∈ Z/2×Z/8.
* S of order 4, S ≠ ±R: S = ±R + T_B or ±R + T_C, and X_R − X_S = **2** (normalised model), not a square [B5a]:
  no triple.
* S of order 8: 2S = ±R, so R = ±2S and x(S ∓ R) = x(S) = 0 is a regular extension: T is **regular**. The four halves
  give X_R − X_S = (μ²+1)/(μ(μ−1)), (μ²+1)/(μ+1), (μ²+1)/(1−μ), (μ²+1)/(μ(μ+1)) [B5b]; each is a square iff μ, up to
  μ ↦ ±μ^{±1}, is on z² = μ³ + μ² + μ + 1, which is STRUCTURE's C8 (Y² = X³+X²+X+1, conductor 128, rank 1) [B8].
Conversely a regular triple has R = ±2S (STRUCTURE §1.2), so S is torsion when R is. Hence **S torsion ⟺ T regular ⟺
μ ∈ C8**, and a non-regular order-4 triple has S of infinite order, so **rank E_T(Q) ≥ 1**. The probe's "torsion S
gave only {−36/35, 49/60, −85/84}" is the first member of the infinite C8 family (μ = 1/7). *Prior art (§10):* "T regular
⟺ R = ∓2S" is recalled in Dujella–Mikić §2 (their S = ∓2P). The C8 family itself is at the end of Dujella–Peral §5:
regular triples with R of order 4 lie on −4r⁴ + 4r² + 1 = □, which is birational to Y² = X³ + X² + X + 1 (rank 1).

### 2.4 D_μ and its Jacobian (`PROOF_DRAFT` + `VERIFIED_FINITE_RESULT`)

w ↦ −w is an involution of D_μ. Its quotients are E_μ (v = w², X = −v) and E″_μ : Y″² = v(1−v)(β²−v)(γ²−v) (genus 1,
v = 0 rational), which is **E″_μ : y² = (U − 1)(U − c²)(U − s²)**, c = 1/β, s = 1/γ, c² + s² = 1 (v = 1/U). So
**J(D_μ) ~ E_μ × E″_μ**. E″_μ has torsion ⊇ Z/2×Z/4: the halves of (1, 0) exist since 1 − c² = s², 1 − s² = c²,
at U = 1 ± sc [E4]. j(E″_μ) has degree 24 in μ and j(E_μ) degree 48 [D1]; for μ ∈ {3/5, 2/5, 5/8, 1/4, 4/15, 7/11}
the conductors differ (e.g. 82110 and 4830 for μ = 3/5), so E″ is **not** isogenous to E_μ there
(`frobenius_D.py`: #D_μ(F_p) = p+1 − a_p(E_μ) − a_p(E″_μ) at 71–74 primes each). A rational point of D_μ is a v that is
at once −X of a point of E_μ(Q) and the v of a point of E″_μ(Q). If rank E″_μ = 0, D_μ(Q) is finite and explicit.
Example (`VERIFIED_FINITE_RESULT`, with PARI's rank bound [0,0] for E″_{3/5}, conductor 4830): E″_{3/5}(Q) is its
torsion Z/2×Z/4; the four points with Y = 0 give w ∈ {0, ±1, ±β, ±γ} (degenerate), and of the order-4 points only
U = 1 − sc = 169/289 has v = 1/U a square. So **the curve E_{3/5} (t = −5/7) carries exactly one order-4 triple up to
sign, {−64/255, 119/120, 225/136}** (the μ-orbit and B ↔ C give nothing new, since ±R and T_A are determined by E).

### 2.5 Symmetries

(w, y) ↦ (−w, y) or (w, −y) gives −T, and (−w, −y) gives T. μ ↦ −μ, 1/μ, −1/μ (signs of β, γ) and
μ ↦ (1−μ)/(1+μ) (B ↔ C) preserve the family. So each triple (up to sign) corresponds to finitely many (μ, w, y).

### 2.6 Theorem: infinitely many order-4 triples of positive rank (`PROOF_DRAFT` [E1a, E1b, E2, E3a–c, G3])

**Theorem.** Let X₁² + X₂² = H² and X₁² − X₁X₂ + X₂² = n² with X₁X₂(X₁ − X₂) ≠ 0. Then

  T(X₁, X₂) = { a, b, c } = { H(X₁−X₂)/(X₁X₂),  X₁²/(HX₂),  −X₂²/(HX₁) }

is a rational Diophantine triple with ab+1 = n²/X₂², ac+1 = n²/X₁², bc+1 = n²/H², R of order 4 and 2R = T_a [E1a, E1b].
It is never regular [G3: s₁² − 4s₂ − 4 = −(p²−2pq+3q²)(3p²+2pq+q²)/(…) has no real zero], so S has infinite order
and rank E_T(Q) ≥ 1 (§2.3). The pairs (X₁ : X₂) form the genus-1 curve Γ : z² = μ⁴ + 2μ³ + 2μ² − 2μ + 1
(μ = q/p) [E3a, E3b], birational via μ = (1+T±W)/(1−2T), X = −2T, Y = 2W to **Y² = X³ + 2X² − 8X** [E3c]: conductor 192,
minimal model [0,−1,0,−9,9], torsion Z/2×Z/2 (#E(F₅) = 8, #E(F₇) = 12), generator (−2, 4) of infinite order. So
Γ(Q) is infinite, and **there are infinitely many non-regular order-4 triples, each with rank E_T(Q) ≥ 1**. (A triple
determines (X₁ : X₂) up to finitely many choices, so the triples are distinct.) Also a² + 1 = (n²/(X₁X₂))² [E1d]
((X₁²+X₂²)(X₁−X₂)² + X₁²X₂² = (X₁² − X₁X₂ + X₂²)²), so a itself extends T; in fact x(S + T_a) = a, because
x(S + T_a) = φ(0) = (1 + 2bc)/(ab²c²) on order-4 triples and (abc)² = (X₁−X₂)²/H² = 1 + 2bc here. The zeros of
d₀d₂ + 1 are rational on Γ [E1c].

Origin: on D_μ, w² = 1/(1 − sc) makes D(w) = ((s−c)w³)² [E2], and U = 1/w² = 1 − sc is an order-4 torsion point of E″_μ
(§2.4). 1 − sc is a square iff μ ∈ Γ [E3a]; the sign change X₂ ↦ −X₂ (μ ↦ −μ) turns X₁² − X₁X₂ + X₂² into
X₁² + X₁X₂ + X₂² (1 + sc), which is why the D search also meets the "120°" form. The members from the points kG + t
of E_Γ with |k| ≤ 3 (t ∈ E_Γ[2]), up to sign:

| (X₁, X₂) in T(X₁, X₂), n | labelled triple (a first) | height |
|---|---|---|
| (15, 8), n = 13 | {119/120, 225/136, −64/255} (the probe's triple, Kubert t = −5/7) | 255 |
| (2415, −1768), n = 3637 | {12519719/4269720, 5832225/5291624, 3125824/7228095} (times −1) | 1.3·10⁷ |
| (8109409, 10130640), n = 9286489 | {−26228724385679/82153503191760, 65762514329281/131461354199760, −102629866809600/105232629814081} | 1.3·10¹⁴ |

This supersedes STRUCTURE §1.3's remark (written before the probe) that only regular order-4 triples were known here,
and gives an infinite supply of order-4 hubs of positive rank with an explicit point S. (Their E_T generators may still
be large.)

*Prior art for the curves (§10, checked by `prior_art_dp_check.py`).* Dujella–Peral §5 build a family of triples with
parameter w. Their curves have torsion Z/2×Z/8 when 2w⁴ + 4w³ + 2w² + 1 = □ (Y² = X³ − X² − 9X + 9, rank 1; "equivalent
to Lecacheux's C13"), and they have positive rank because the point [0, abc] (our S) has infinite order. Their example
triple (w = 26/89) is **regular with R of infinite order**, and **its curve is the curve of the second Γ-member**: same
minimal model, conductor 8646458602953990. In the box |num(w)| ≤ 240, den(w) < 120 the family gives exactly two
curves, those of the first two Γ-members (w = 3, −4, −5/7, −2/7 and w = 26/89, −68/47, 21/47, −115/89). So the Γ
curves are very probably exactly their family. What the theorem above adds is that these curves also carry
non-regular triples with R of order 4, the triples T(X₁, X₂); the prior-art input had no such statement.

### 2.7 The surface of all order-4 triples

**Sketch** (`PROOF_DRAFT`; the singularities are machine-checked [I1], the adjunction step is by hand). The order-4 triples are, up to finite ambiguity, the
rational points of 𝒟 : Y² = (n² − X₁²)(n² − X₂²)(n² − H²) with (X₁, X₂, H) = (p²−q², 2pq, p²+q²), a double cover of
the weighted plane P(1,1,2)_{p,q,n} branched along six conics n = ±X₁, ±X₂, ±H (weighted degree 12). The branch curve
has only nodes (e.g. n = ±X₁ at p = ±q) and tacnodes (n = X₁ and n = H at q = 0; n = X₂ and n = H at p = q; eight
tangent pairs in all with the sign variants), no triple points [I1], and avoids the vertex (0:0:1). So 𝒟 has only A₁ and A₃ singularities plus two
½(1,1) points, all canonical, and K_𝒟 = π*(K_P + O(6)) = π*O(2) is ample: **𝒟 is of general type** with p_g = 4,
K² = 4 (a Horikawa surface).

**Conjecture** (`CONJECTURE`, Bombieri–Lang for 𝒟). The order-4 triples lie on finitely many curves of genus 0 or 1 of
𝒟 plus finitely many sporadic points. Known curves: the torsion curve C8 (regular triples) and Γ (§2.6).

**Search** (`VERIFIED_FINITE_RESULT` for the box; `d_search.py 100 30000`). PARI `hyperellratpoints` on D for every
coprime 1 ≤ q < p ≤ 100 with n-height ≤ 3·10⁴ (about 2 minutes) finds 22 triples up to sign: 2 regular (C8 n = 2, 3),
2 on Γ, and 18 sporadic (only two of them, at p = 88 and 95, have p > 60), among them the probe's {−1189/280, −567/290, −3200/1827} (μ = 2/5) and the two triples on
μ = 3/13 (the curve (80, 39, 89) carries two: n = 41 and n = 73). Full list in §4.1. Whether the sporadic ones lie on
further genus ≤ 1 curves is open. A partial hand argument: among curves n² = Q(X₁, X₂) with Q a binary quadratic form,
the only ones on which (Q − X₁²)(Q − X₂²)(Q − H²) is a square *as a form in (X₁, X₂)* are Q = X₁² ∓ X₁X₂ + X₂² (Γ);
we did not treat forms that become squares only in (p, q), nor curves of higher degree (`EXPERIMENTAL_SIGNAL`).

## 3. The diagonal curve X_T (item (6) of the probe)

X_T = {(P, w) : P ∈ E_T, w² = f(P)}, f(P) = d(P)·d(P + 2R) + 1 = x(P)φ(x(P)) + 1, for an order-4 triple labelled
with 2R = T_A.

### 3.1 Genus 3, always (`PROOF_DRAFT` [A9a, A9b, A11])

f is invariant under [−1] and under P ↦ P + T_A [A9b]. Its divisor is (P₁) + (−P₁) + (P₂) + (−P₂) − 2(O) − 2(T_A),
where x(P₁), x(P₂) are the roots of N (P₂ = ±P₁ + T_A). The branch points are the four simple zeros:
* disc_x N = κ² + 4B²C² > 0, so the roots are distinct (real);
* N(−1/A) = −(A−B)(A−C)/A², N(−1/B) = −(A−B)(1+BC)/B, N(−1/C) = −(A−C)(1+BC)/C, all nonzero, so no zero is
  2-torsion [A11]; the leading coefficient −BC ≠ 0.
So X_T has genus 3 (Riemann–Hurwitz, 4 branch points) for **every** order-4 triple without zero squares. The two points
above O (and above T_A) are rational iff −BC is a square (f·t² → −1/(A²BC)).

### 3.2 The group action and fixed points (`PROOF_DRAFT`)

The lifts of ⟨[−1], τ_{T_A}⟩ and w ↦ −w generate G = ⟨ι₁, s, τ⟩ ≅ (Z/2)³ with ι₁ = ([−1], w ↦ w),
s = (τ_{T_A}, w ↦ w), τ = (id, w ↦ −w); the probe's σ = (P + 2R, −w) is sτ, and τσ = s. τ_{T_A} has no fixed points
on E_T, so s and σ = sτ have none on X_T. Riemann–Hurwitz: X_T/σ =: Z_T and X_T/s = X_T/(τσ) =: Y_T have genus 2,
and both are double covers of X_T/⟨s,τ⟩ = E_T/⟨T_A⟩ =: E′. X_T/G = P¹_u with **u = f(x)** (u is invariant under all of G).
So the probe's claims about the genus and the fixed points are correct.

### 3.3 Explicit models and the decomposition (`PROOF_DRAFT` [A9c–f, F1, F2])

Over Q(u) the function field Q(x, y, w) of X_T is generated by three square roots:
* x and φ(x) are the roots of BC·X² + (ABC·u − κ)X + BC(u − 1) = 0, so Q(x) = Q(u, √Δ) with
  **Δ(u) = (ABC·u − κ)² − 4B²C²(u − 1)** and √Δ = 2BCx + ABCu − κ [A9c, A9d];
* η := y(1 + ψ(x)) (ψ(x) = −(A−B)(A−C)/(BC(Ax+1)²)) is s-invariant, and **η² = −(A²/(B²C²))·L(u)·Δ(u)** with
  **L(u) = BC(u − 1) − 1** [A9e];
* w = √u.

The seven quadratic subfields Q(u, √D) of this (Z/2)³ extension, and their genera:

| D | quotient | genus |
|---|---|---|
| u | X_T/⟨ι₁, s⟩ | 0 |
| Δ | X_T/⟨ι₁, τ⟩ = the x-line | 0 |
| −L | X_T/⟨τ, sι₁⟩ | 0 |
| −uL | X_T/⟨σ, ι₁τ⟩ | 0 |
| −LΔ | X_T/⟨s, τ⟩ = **E′** ≅ E_T/⟨T_A⟩ | 1 |
| uΔ | X_T/⟨σ, ι₁⟩ : **F_Z** | 1 |
| −uLΔ | X_T/⟨s, ι₁τ⟩ : **F_Y** | 1 |

Kani–Rosen for (Z/2)³ with rational quotient gives **J(X_T) ~ E′ × F_Z × F_Y ~ E_T × F_Y × F_Z**. Explicitly:

* **F_Z : z² = u·Δ(u)**, Weierstrass Y² = X³ − 2BC(Aκ + 2BC)X² + A²B²C²(κ² + 4B²C²)X (X = A²B²C²u). It has full rational
  2-torsion on order-4 triples: disc Δ = 16B³C³(A−B)(A−C) = 16B²C²(1+BC)² [A9f]. F_Z is 2-isogenous to
  F1 = X_T/ι₁ : W² = BC(Ax+1)N(x).
* **F_Y : z² = −u·L(u)·Δ(u)** (quartic with the rational roots u = 0 and u = 1 + 1/BC), 2-isogenous to
  F2 = X_T/ι₁τ : Z² = BC(Bx+1)(Cx+1)N(x).
* **E′ : η² = −L(u)Δ(u)**.
* **Y_T = X_T/s : η² = −L(w²)·Δ(w²)** (an even sextic in w; w² = u = d₀d₂ + 1). J(Y_T) ~ E′ × F_Y.
* **Z_T = X_T/σ : z² = (1+BC)(τ² + BC)·[(ABC(1+BC) − κ(τ²+BC))² − 4B²C²(1 − τ²)(τ² + BC)]**, with
  u = (1+BC)/(τ²+BC) parametrising the conic −uL(u) = □ [F1, F2]. J(Z_T) ~ E′ × F_Z.

So F_Y and F_Z are the probe's "complementary elliptic quotients" of Y_T and Z_T, and the probe's decomposition is
right. The Möbius involution ρ of §1.6 is the map induced on the u-line (= x-line of E′ modulo ±) by translation by R̄,
the image of R, which is 2-torsion on E′ with u(R̄) = u_R.

### 3.4 Numerical confirmation (`VERIFIED_FINITE_RESULT`; `frobenius_check.py`)

For T1 = {−64/255, 119/120, 225/136}, T2 = {−1189/280, −567/290, −3200/1827}, T3 = {−2560/1157, −10591/9360, 1053/7120},
T4 = {−12800/38181, −979/3120, 16731/7120} and the C8 triple {−36/35, 49/60, −85/84}, at every prime 11 ≤ p ≤ 463 of good
reduction (78–83 per triple):
* #X_T(F_p) counted **directly from the definition** (2R by doubling R over F_p; each affine P ≠ T_A contributes
  1 + χ(f(P)), each of the double poles O, T_A contributes 1 + χ(−BC)) equals p + 1 − a_p(E_T) − a_p(F_Y) − a_p(F_Z);
* #Y_T(F_p) = p + 1 − a_p(E′) − a_p(F_Y) and #Z_T(F_p) = p + 1 − a_p(E′) − a_p(F_Z) on the sextic models;
* a_p(E′) = a_p(E_T), a_p(F1) = a_p(F_Z), a_p(F2) = a_p(F_Y).
All hold, with no exception.

## 4. Ranks, natural points and searches (item (4) of the probe)

### 4.1 The rank table (`VERIFIED_FINITE_RESULT` for the bounds; `xt_ranks.py`, about 30 s)

ellrank (effort 1, seeded) lower and upper bounds. Jac(G_T) is the septuple curve of §5.

| # | source | kind | labelled triple (A first) | (X₁, X₂, H), n | E_T | F_Y | F_Z | Jac(G_T) |
|---|---|---|---|---|---|---|---|---|
| 1 | p=4 | Γ | {−119/120, −225/136, 64/255} | (15, 8, 17), 13 | [1,1] | [2,2] | [2,2] | genus 0 |
| 2 | p=4 | regular | {−85/84, 49/60, −36/35} | (7, 24, 25), 10 | [0,0] | [2,2] | [3,3] | [0,0], 4×2: **excluded** |
| 3 | p=5 | sporadic | {1189/280, 567/290, 3200/1827} | (21, 20, 29), 61 | [1,1] | [3,3] | [4,4] | [0,0], 4×2: **excluded** |
| 4 | p=8 | sporadic | {−979/3120, 16731/7120, −12800/38181} | (39, 80, 89), 41 | [2,2] | [3,3] | [4,4] | [0,0], 4×2: **excluded** |
| 5 | p=8 | sporadic | {−10591/9360, 1053/7120, −2560/1157} | (39, 80, 89), 73 | [2,2] | [2,2] | [3,3] | [1,1] |
| 6 | p=9 | sporadic | {−2639/2448, 3757/4176, −6912/6409} | (17, 144, 145), 25 | [2,2] | [2,2] | [4,4] | [1,1] |
| 7 | p=15 | sporadic | {278837/87780, 305767/187980, 16380/50369} | (209, 120, 241), 298 | [2,2] | [3,3] | [6,6] | [0,0], 4×2: **excluded** |
| 8 | p=19 | sporadic | {−121481/2018940, −56925/910252, 937156/70035} | (345, 152, 377), 1066/7 | [1,1] | [2,2] | [3,3] | [0,0], 4×2: **excluded** |
| 9 | p=19 | sporadic | {8626277/829920, 839475/4126496, 26430976/2656185} | (105, 608, 617), 1073 | [1,1] | [2,2] | [5,5] | [1,1] |
| 10 | p=23 | sporadic | {−120547/7590, 255/2050312, −8193152/258315} | (45, 1012, 1013), 1011 | [1,1] | [3,3] | [4,4] | [1,1] |
| 11 | p=24 | sporadic | {−12975/78064, 247107/47056, −628864/3723825} | (287, 816, 865), 291 | [2,2] | [2,2] | [5,5] | [1,1] |
| 12 | p=26 | sporadic | {−35751/155155, −517979/2187120, 549120/152117} | (651, 260, 701), 267 | [1,1] | [3,3] | [5,5] | [1,1] |
| 13 | p=33 | sporadic | {−13724627/40469880, −705157/1569480, 1687950/1175921} | (989, 660, 1189), 1417/2 | [1,1] | [5,5] | [6,6] | [0,0], 4×2: **excluded** |
| 14 | p=35 | sporadic | {23213347/4564560, 491283/657965, 83480320/21528273} | (741, 1540, 1709), 3373 | [1,1] | [3,3] | [4,4] | [1,1] |
| 15 | p=40 | sporadic | {−34890593/2174640, −39225069/2433520, 2067200/94719963} | (1599, 80, 1601), 1289 | [2,2] | [4,4] | [4,4] | [0,2] |
| 16 | p=40 | regular (C8 n=3) | {−32759/52080, −6727/9840, 9600/8897} | (1519, 720, 1681), 861 | [0,2] | [2,2] | [3,3] | [1,1], no point found |
| 17 | p=41 | sporadic | {−38591/1869600, −534375/7233056, 1553408/212325} | (1425, 1312, 1937), 1313 | [2,2] | [3,3] | [4,4] | [0,0], 4×2: **excluded** |
| 18 | p=43 | sporadic | {−13877305/19049172, 1144427/3253380, −25094628/19139555} | (1273, 2064, 2425), 1780 | [1,1] | [3,3] | [5,5] | [0,0], 4×2: **excluded** |
| 19 | p=48 | sporadic | {68965447/20364960, 607145/1751136, 155013120/76378841} | (1463, 2784, 3145), 4105 | [2,2] | [3,3] | [4,4] | [0,0], 4×2: **excluded** |
| 20 | p=52 | Γ | {12519719/4269720, 5832225/5291624, 3125824/7228095} | (2415, 1768, 2993), 3637 | [1,1] | [2,2] | [3,3] | genus 0 |
| 21 | C8 n=4 | regular | {−202620431/111998040, −12588840/3438799, 803551/15461160} | — | [1,1]* | [1,3] | [3,3] | [0,0], 4×2: **excluded** |
| 22 | C8 n=5 | regular | {116417548327079/20562616147920, 443606486400/78353251967, −110805013463/632190765360} | — | [1,1]* | [1,3] | [2,2] | [0,2] |
| 23 | p=88 | sporadic | {2050938361/83598480, 2855037375/119575792, 583440256/1019441295} | (7695, 1232, 7793), 29843 | [2,2]† | [3,3]† | [4,4]† | [0,0], 4×2: **excluded** |
| 24 | p=95 | sporadic | {−1021633/978120, −7177599/6871160, 10974400/11635767} | (9009, 760, 9041), 1099 | [2,2]† | [3,3]† | [4,4] | [1,1] |

\* no generator found (STRUCTURE §6.3). † one point fewer than the lower bound was found. "excluded" = no 4-cycle septuple
through T (Theorem 5.3). An upper bound 0 is PARI's C − T − s = 0, unconditional modulo PARI. Here C is the 2-Selmer
rank, T the 2-torsion rank, and s the rank of Sha[2]/2Sha[4] from the Cassels pairing. *Correction (2026-09-26, §9.3):* this is a
pure 2-Selmer bound (C = T) for #2, #3, #4, #8, #17, #18, #19, but #7, #13, #21 and #23 need s = 2, i.e. the Cassels
pairing. A lower bound exceeding the number of points found relies on PARI's parity deduction. For F_Y and F_Z the bound rank ≥ 1 is witnessed by the natural
points of §4.2 in every row.

### 4.2 Why F_Y, F_Z never have rank 0 here: natural points (`PROOF_DRAFT` + `VERIFIED_FINITE_RESULT`)

X_T always has rational points that give nothing:
* **the degenerate cycle through S**: f(S) = f(S + T_A) = 1 (d₀ = 0), so (S, ±1), (S + T_A, ±1) ∈ X_T(Q); on the u-line
  u = 1, giving (1, B + C − A) on F_Z (Δ(1) = (B + C − A)²) and a point on F_Y;
* **the order-8 torsion**: for R″ with 2R″ = ±R, f(R″) = x(R″)x(R″ ± R) + 1 is a square by A4 (the cycle through R″ has
  d₁ = d₂ or d₀ = d₁), giving the u-values u± = u_R ± √k (§5.2) on F_Y and F_Z.
On all 24 triples these natural points have **infinite order** on both F_Y and F_Z (PARI `ellorder`), hence rank F_Y,
rank F_Z ≥ 1; the observed ranks are 1–6. So the rank-0 route of the probe's item (6) is structurally blocked: rank 0
could only happen at special triples where these points become torsion.

**Coset curves** (`coset_curves.py 8`). Coset points satisfy more: Ax+1, Bx+1, Cx+1 and BC·N(x) are all squares
(u₀ = □) — a (Z/2)⁴-cover of the x-line of genus 9 whose elliptic quotients are the six curves W² = BC·N(x)·(vx+1) and
W² = BC·N(x)·(vx+1)(v′x+1) (v, v′ ∈ T), plus E_T and a genus-2 curve; likewise with G(x) for u₁. On the first 8 triples
all 96 of these curves have rank ≥ 1 (lower bounds 1–6), and their natural points (x = 0, φ(0) for N; x = d₊, d₋ for
G, all from the cycle through S) have infinite order. So finer quotients do not help either.

### 4.3 Search of X_T(Q) (`VERIFIED_FINITE_RESULT` for the box; `xt_search.py 50000`, about 4 minutes)

Every rational point of X_T gives a rational point of Y_T (w, η) and of Z_T (τ, z). `hyperellratpoints` on both sextic
models with height bound 5·10⁴, for all 24 triples, finds 1–3 u-values per triple: u = 1 (the cycle through S; its
coset x is φ(0), a degenerate cycle containing 0), u = u± (order-8 torsion; x not in the coset except for regular T,
where the cycle is degenerate), and u = 0 on the two Γ-triples (x = roots of N, not in the coset). **No other point, so no
4-cycle almost-septuple with w (on Y_T) or τ (on Z_T) of height ≤ 5·10⁴ through any of the 24 triples.** This is not
a height bound on E_T; the direct coset enumeration is the BUILD agent's job.

### 4.4 What a complete determination of X_T(Q) would need

rank J(X_T) = rank E_T + rank F_Y + rank F_Z ≥ 1 + 1 + 1 = 3 = genus, so Chabauty on X_T fails; on Y_T and Z_T,
rank J ≥ 2 = genus, so it fails there too. Elliptic Chabauty over the quadratic fields of the natural covers, or a
Mordell–Weil sieve using both F_Y and F_Z, would be the next tools (not attempted).

## 5. The septuple condition (item 5 of the task)

### 5.1 Structure

Both diagonals are squares iff (P, w₀, w₁) lies on W_T : w₀² = f(P), w₁² = f(P + R), the fibre product of X_T and its
translate by R over E_T. Translation by R maps the fibre of E_T → P¹_u over u to the fibre over ρ(u) (τ_R normalises
⟨[−1], τ_{T_A}⟩, and τ_R² = τ_{T_A} acts trivially on P¹_u). So the zero set of f∘τ_R is the fibre over ρ(0): either
disjoint from that of f (8 branch points; by Accola–Kani–Rosen, g(W_T) = 3 + 3 + 5 − 2 = **9**) or equal to it when
ρ(0) = 0 (then W_T → E_T has an unramified intermediate cover and **g(W_T) = 5**). By [H2], ρ(0) = 0 (u_R² = k)
**exactly on the Γ-family**. W_T maps onto the u-line curve

  **G_T : w₀² = u, w₁² = ρ(u),  i.e.  Z² = (w₀² − u_R)(u_R w₀² − u_R² + k),  Z = w₁(w₀² − u_R),**

of genus 1 off the Γ-family (k ≠ 0 always, so the four roots are distinct) and genus 0 on it. J(W_T) ~ E_T × F_Y² × F_Z² × P,
where P (dimension 4, dimension 0 on the Γ-family) is the Prym of the w₀w₁-cover of E_T; W_T(Q) is finite for every T
(Faltings).

### 5.2 The eight points of G_T (`PROOF_DRAFT` [H1])

k is a square on the whole family [H1]: √k = 4μw²(μ²−1)(μ²+1)²/((1+μ²−2μw)(1+μ²+2μw)(1+μ²−w+wμ²)(1+μ²+w−wμ²)).
The fixed points u± = u_R ± √k of ρ are the u-values of the order-8 points R″ (2R̄″ = R̄ in E′ ⟺ 2R″ = ±R), and they
are squares because f(R″) is an adjacent-pair value (§4.2). So G_T has the 8 rational points (±√u±, ±√u±·(u± − u_R))
(distinct since k ≠ 0 and u± ≠ 0 off Γ). All 24 triples confirm k = □ and u± = □.

### 5.3 Theorem (septuple exclusion) (`PROOF_DRAFT`; its hypotheses `VERIFIED_FINITE_RESULT` per triple)

**Theorem.** Let T be an order-4 triple not in the Γ-family, with rank Jac(G_T)(Q) = 0 and #Jac(G_T)(Q)_tors = 8.
Then there is no P ∈ S + 2E_T(Q) for which T ∪ {x(P), x(P+R), x(P+2R), x(P+3R)} is a rational Diophantine septuple
(not even with zero squares on the diagonals).

*Proof.* A septuple gives a point of G_T(Q). G_T has a rational point, so G_T(Q) is in bijection with Jac(G_T)(Q), which
has 8 elements; hence G_T(Q) is the set of the 8 points of §5.2 and u₀ ∈ {u₊, u₋}. The fibre of the degree-4 map
E_T → P¹_u over u± consists of order-8 points, whose cycles repeat an element (§1.5). ∎

Assumptions: PARI's 2-descent upper bound 0 for Jac(G_T) (computed on a Weierstrass model obtained from G_T by Connell's
map with base point one of the 8 points, re-verified symbolically [Q1]) and `elltors`. It does **not** assume anything
about E_T: it holds for C8 n = 4 although no generator of its E_T (rank 1) is known. Hypotheses hold for **11 triples**:
#2 (C8 n=2), #3 (= T2), #4 (= T4), #7, #8, #13, #17, #18, #19, #21 (C8 n=4), #23. In every case the images of the torsion points of the
Weierstrass model add no point to the 8 known ones (`torsion_images` = 8).

*Final count (2026-09-26, §9.3):* with the 12 triples added on 2026-09-26 and the isogeny-class bounds of
`gt_isogeny.py`, the hypotheses hold for **19 of the 39** triples.

**BUILD triples** (`screen_build.py`, reading `results/P02/order4/triples.jsonl` at about 18:05 UTC: 27 distinct triples,
20 of them in §4.1). The 7 others (all accepted by both verifiers, `triples_certs_build.jsonl`) were screened the same way
(`xt_ranks_build.jsonl`): Jac(G_T) has certified rank 0 and torsion Z/2×Z/4 for 2 of them, which are therefore excluded:
{−19614413/16703280, −828245/206739, 23808/502645} and {−145325524039/34564428360, −988427880/415176769,
−52445891729/41316915960} (labelled, A first). For one, Jac(G_T) has rank 2 (the box |kᵢ| ≤ 5 gives rational x only at
the 8 torsion points); the other 4 are undetermined ([0,2], or [1,1] without a point). On all 7 the natural points have
infinite order and u± are squares, as in §4.2 and §5.2.

### 5.4 Positive-rank G_T (`VERIFIED_FINITE_RESULT` for the box)

For the 8 triples with Jac(G_T) of rank 1 and a generator (#5 = T3, #6, #9, #10, #11, #12, #14, #24), the points kG + t,
|k| ≤ 15, t torsion, were mapped to u₀ and tested: x is rational (Δ(u₀) = □) only for the 8 torsion points. No septuple.
Undetermined: #15, #16 (C8 n=3, rank [1,1] without a point), #22 (C8 n=5).

### 5.5 Families

* **Γ-family**: G_T has genus 0, so the u-line gives no obstruction, and the zero set of f is one R-orbit: if
  x = a root of N (always rational on Γ [E1c], x(P₁)x(P₂) = −1) were a coset point, its cycle would have **both diagonals
  equal to −1** (u₀ = u₁ = 0), a 7-set with 19 nonzero squares and two ZERO_SQUARE pairs. For the three smallest
  members the roots are not coset points (checked), and such a coincidence needs three more squares on the rank-1
  curve Γ (expected finitely many). The septuple curve W_T has genus 5 there, with the genus-1 quotient
  {u₀ = □, ρ(u₀) = □, Δ(u₀) = □} ~ F_Z (rank ≥ 1).
* **Regular C8 triples** (for comparison): n = 2 (E_T rank 0) and n = 4 (rank 1, no generator) are excluded by Theorem 5.3;
  n = 3 and n = 5 are undetermined.
* **Over all order-4 triples** the 19/21 objects form a 3-fold (a point of 𝒟 and a point of E_T), but 𝒟(Q) is thin
  (§2.7), so counting parameters is misleading. Per T, both almost-septuples (genus 3) and septuples (genus 9) are
  finite. A family with infinitely many septuples would need a curve of genus ≤ 1 inside the surface fibred over a
  genus ≤ 1 curve of 𝒟 (C8 or Γ) whose fibres are W_T (genus 9, resp. 5), or infinitely many sporadic points. Nothing
  like it is known; the question is open on both C8 and Γ.

## 6. Literature (item 6): superseded by §10

*This section is kept as written on 2026-09-25, before the web search. §10 replaces it.*

What we are fairly sure of (MEMORY, as in `research/P02_FROZEN_STATEMENT.md` §3 and STRUCTURE §1.2): the description of
regular quadruples and quintuples by the point R is standard in Dujella's work; DKMS (IMRN 2017) build infinitely many
rational sextuples from triples whose curves have torsion Z/2×Z/6 (R of order 3). Titles we recall, whose content we
cannot state reliably and which may overlap with §2 (torsion of the curves E_T): A. Dujella, "On Mordell–Weil groups of
elliptic curves induced by Diophantine triples" (Glas. Mat., 2007?), and A. Dujella, J. C. Peral, "Elliptic curves
induced by Diophantine triples" (RACSAM, 2019?). **UNKNOWN**: whether the criterion 1/(1+AB) + 1/(1+AC) = 1/(1+BC), the Γ-family T(X₁, X₂),
the 4-cycle 19/21 sets, the curves X_T and G_T, or Theorem 5.3 appear in the literature. A web prior-art check is
required before any novelty claim.

## 7. Open items and recommendation (2026-09-25; superseded by §9.5 and §9.6)

* Almost-septuples: X_T is genus 3 with rank J ≥ 3, so only searches are available (§4.3, and the BUILD agent's coset
  enumeration). A complete determination per T needs elliptic Chabauty or a Mordell–Weil sieve (§4.4).
* Septuples: Theorem 5.3 excludes 11 of the 24 triples of §4.1 and 2 of the 7 further BUILD triples. Next cheap steps: (i) Jac(G_T) for more order-4 triples (the
  D search at larger p): every new rank-0 case is excluded at once; (ii) deeper G_T searches (|k| ≫ 15) on rank-1 cases,
  where the Δ(u₀) = □ filter is very strong.
* The Γ-family deserves a dedicated look (G_T of genus 0; both diagonals vanish together; a² + 1 = □).
* Is 𝒟(Q) contained in C8 ∪ Γ ∪ finite? The 18 sporadic triples say either there are more genus ≤ 1 curves or many
  sporadic points (though only 2 of the 18 have 60 < p ≤ 100).
* Recommendation: **continue** only the cheap parts (Jac(G_T) screening of new order-4 triples; the BUILD search);
  **stop** pursuing the rank-0 F_Y/F_Z route, which cannot work (§4.2).

## 8. Reproduction

All scripts are in `results/P02/order4_theory/` and run from the repository root with `nice -n 5`; they use sympy 1.14
and PARI 2.15.4 through cypari2 (one process each).

```
python3 results/P02/order4_theory/symbolic_proofs.py   # 59 identities -> symbolic_proofs.json/.out (~20 s)
python3 results/P02/order4_theory/frobenius_check.py   # section 3.4 -> frobenius_check.json (~2 min)
python3 results/P02/order4_theory/frobenius_D.py       # section 2.4 -> frobenius_D.json (~1 min)
python3 results/P02/order4_theory/d_search.py 100 30000  # section 2.7 -> d_search.jsonl (resumable, ~2 min)
python3 results/P02/order4_theory/xt_ranks.py --no-coset-curves   # sections 4.1, 5 -> xt_ranks.jsonl (~40 s)
python3 results/P02/order4_theory/coset_curves.py 8    # section 4.2 -> coset_curves.jsonl (~5 min)
python3 results/P02/order4_theory/xt_search.py 50000   # section 4.3 -> xt_search.jsonl (~4 min)
python3 results/P02/order4_theory/cycle_check.py 2     # section 1.7 -> cycle_check.json (~1 min)
python3 results/P02/order4_theory/screen_build.py      # section 5.3, BUILD triples -> xt_ranks_build.jsonl (~15 s)
python3 results/P02/order4_theory/gt_isogeny.py        # section 9.3: isogeny-class bounds for unsettled Jac(G_T) -> gt_isogeny.jsonl (~2 min)
python3 results/P02/order4_theory/gt_isogeny.py --selmer-settled   # (C, T, s) of every rank-0 Jac(G_T) -> gt_selmer_rank0.jsonl
python3 results/P02/order4_theory/gt_isogeny.py --analytic         # analytic-rank cross-check (conductor <= 1e13) -> gt_analytic.jsonl
python3 results/P02/order4_theory/prior_art_dp_check.py            # section 10: Dujella-Peral w-family vs Gamma -> prior_art_dp_check.json
python3 verifiers/p02_verify.py --stream --size 3 --strict results/P02/order4_theory/triples_certs.jsonl
python3 verifiers/p02_verify.py --stream --size 7 --strict results/P02/order4_theory/cycles_certs.jsonl   # REJECT expected
```

`o4lib.py` holds the exact helpers (group law on E_abc, the μ-parametrisation, the Γ-family, u-line data, the PARI
models of E_T, F_Y, F_Z, E′, F1, F2, G_T, and Connell's quartic-to-Weierstrass map). The verifier outputs are in
`triples_verify_{py,c}.out`, `triples_build_verify_{py,c}.out` and `cycles_verify_{py,c}.out`.

`screen_build.py` now reads every triple of `results/P02/order4/triples.jsonl`, including the stage-1b ones of
§9. It labels a triple as Γ-family when u_R² = k ([H2]); before 2026-09-26 it used the heuristic "E2_torsion
among the sources". The search side (the m-box, μ-box, imports and stage 2) is `src/p02/order4.py`; §9.7 has its
commands.

## 9. Final results of the order-4 workflow (2026-09-26)

**Headline.** 39 order-4 triples were found, and 38 of them were searched. That gave 6761 nondegenerate 4-cycles
and 13522 diagonals, all tested exactly. **No diagonal is a square, so there is no almost-septuple and no
septuple.** Nothing was written to the corpus or to `results/P02/candidates/`. For 19 of the 39 triples,
Theorem 5.3 excludes 4-cycle septuples at every height, whatever the rank of E_T.

Sources:
* `src/p02/order4.py` (`src/p02/ORDER4_README.md` §7), and `results/P02/order4/{triples.jsonl, search/,
  summary.json, triples_verification.json}`;
* the screening files `results/P02/order4_theory/{xt_ranks.jsonl, xt_ranks_build.jsonl, gt_isogeny.jsonl,
  gt_selmer_rank0.jsonl, gt_analytic.jsonl}`.

### 9.1 The order-4 triples (`VERIFIED_FINITE_RESULT` for the boxes)

* **m-box** (Kubert parameter; stage 1 of 2026-09-25): all 7735 m of height ≤ 79 plus 111 of height 80, giving
  4566 curves and **27 triples** on 26 curves.
* **μ-box** (§2.1 parametrisation, `order4.py mubox`): every coprime 1 ≤ q < p ≤ 290, with n of height
  ≤ 2·10⁵. That is 25637 curves in 1719 CPU-seconds.
  * It re-finds all 27 m-box triples: every one lies in the box and is returned at its own (p, q).
  * It adds **9**: the THEORY triples p = 88 and p = 95 of §4.1, and **7 not in any earlier list**.
  * By the smallest p of the triple: 24 of the 36 triples in the box have p ≤ 100, 8 have 101 ≤ p ≤ 200, and 4
    have 201 ≤ p ≤ 290.
  * The largest n-height found is 192520, close to the bound, so a larger bound may find more.
* **Imported** from THEORY's list (`order4.py import`): C8 n = 4, C8 n = 5 and the third Γ-member. Their minimal
  m-heights are 200, 17220 and 1687.
* **Kinds:** 4 regular (C8 n = 2..5), 3 Γ-members, and 32 sporadic.
* **Verification:** all 39 are accepted by both verifiers as 3-element certificates (`--strict` for A).
* **Known objects:** none of the 62772 Diophantine sub-triples of the 6604 known and corpus objects has R of
  order 4.

The 12 triples added on 2026-09-26 (labelled as in `triples.jsonl`; "pt" means the number of known generators
when the rank of E_T is not certified):

* `27195725082b67de` (THEORY §4.1 #24) μ-box (p, q, n) = (95, 4, 1099), m = 91/2: {-7177599/6871160, -1021633/978120, 10974400/11635767}; E_T [2,2], 1 pt; Jac(G_T) rank 1
* `8b5fb81b054b82cb` μ-box (p, q, n) = (114, 29, 14893), m = -85/57: {-576989063/160737720, -1920672325/1692569514, -23485824/168188735}; E_T 2; Jac(G_T) rank 0; **excluded (Theorem 5.3)**
* `0fe4a2131e426dd7` (THEORY §4.1 #23) μ-box (p, q, n) = (88, 7, 29843), m = -81/44: {-2050938361/83598480, -2855037375/119575792, -583440256/1019441295}; E_T 2; Jac(G_T) rank 0 (s=2); **excluded (Theorem 5.3)**
* `624f10c0fcc4829b` μ-box (p, q, n) = (104, 11, 2753), m = -93/52: {-11606676224/8304956265, 604914533/905395920, 13064530725/19493583824}; E_T [2,2], 1 pt; Jac(G_T) rank 0; **excluded (Theorem 5.3)**
* `373e4f72be618506` μ-box (p, q, n) = (221, 8, 8345), m = 213/4: {-18262840455/8542647152, -141795157/66336720, 23616519680/52002574233}; E_T [1,3], 1 pt; Jac(G_T) upper 1, 0 pt
* `7225c898a75fe90f` μ-box (p, q, n) = (259, 152, 91073), m = 107/76: {-285427859275/38088303792, -104083952896/237170731551, -46429553313/1029616893200}; E_T 1; Jac(G_T) rank 0 (s=2); **excluded (Theorem 5.3)**
* `b8a0c69d316f4978` μ-box (p, q, n) = (272, 15, 57889), m = -257/136: {-1086390926593/153202996320, -4186797571/601873440, 67384627200/1220608703713}; E_T [3,3], 2 pt; Jac(G_T) rank 2 (isogeny)
* `abfb7113fe433c5e` μ-box (p, q, n) = (124, 15, 192520/9), m = -109/62: {-1804905587660/300003572259, -7168544140/1344977811, -2341640831/14182245060}; E_T [1,3], 1 pt; Jac(G_T) upper 2, 0 pt
* `43c6b1db78ef3753` μ-box (p, q, n) = (204, 155, 145609), m = -49/102: {-311168600501/36154782300, -169725029760000/21635442100447, -5120898419/10246220688}; E_T [2,2], 1 pt; Jac(G_T) rank 0 (s=4); **excluded (Theorem 5.3)**
* `9eff079891766698` THEORY list, m = 161/200: {-12588840/3438799, -202620431/111998040, 803551/15461160}; E_T [1,1], 0 pt; Jac(G_T) rank 0 (s=2); **excluded (Theorem 5.3)**
* `6918f5ffbc664b15` THEORY list, m = 529/17220: {-443606486400/78353251967, -116417548327079/20562616147920, 110805013463/632190765360}; E_T no MW (mw_timeout); Jac(G_T) rank 0 (isogeny); **excluded (Theorem 5.3)**
* `68c4eb5c0508fd44` THEORY list, m = 1687/780: {-102629866809600/105232629814081, -26228724385679/82153503191760, 65762514329281/131461354199760}; E_T 1; Jac(G_T) genus 0 (Γ)

### 9.2 Cycles tested and diagonal hits (`VERIFIED_FINITE_RESULT`)

| rank of E_T (TripleMW) | triples | cycles | nondegenerate | diagonals | coverage radius (ĥ) | square diagonals |
|---|---|---|---|---|---|---|
| 0 (certified) | 1 | 1 | 0 | 0 | ∞ (the whole coset) | 0 |
| 1 (certified) | 14 | 186 | 172 | 344 | 5000 | 0 |
| 2 (certified) | 12 | 6388 | 6376 | 12752 | 12000 | 0 |
| uncertified | 11 | 224 | 213 | 426 | none | 0 |
| no MW data (C8 n = 5: TripleMW exceeded 300 s) | 1 | 0 | 0 | 0 | none | 0 |
| **all** | **39** | **6799** | **6761** | **13522** | | **0** |

**Diagonal hits: none.** There is therefore no hit to list with verifier verdicts: `hits.jsonl` was never
created, and no corpus record or candidate file exists. In the whole workflow, the only 7-set certificates given
to the verifiers were these:
* THEORY's 20 sample 4-cycle 7-sets (§1.7, `cycles_certs.jsonl`). Both verifiers REJECT all 20, with non-square
  pairs exactly [[4,6],[5,7]] (the two diagonals); the review re-ran this.
* The unit tests' fake hits, which both verifiers reject and which are not stored.

Other facts:
* **Degenerate cycles.** The 38 degenerate cycles are the cycles of S, which contain 0; none gives a sextuple.
* **Zero squares.** No cycle has a zero square.
* **Near miss.** One non-square diagonal is an l-adic square at the first 30 odd primes. As a diagnostic only.
* **Review's larger run.** The 2026-09-25 review's independent 4× radius run on the 27 m-box triples added 47742
  diagonals, none a square. It is not in the repository.

### 9.3 Complete determinations (theorems, with their assumptions)

**Theorem 9.1** (`VERIFIED_FINITE_RESULT`). **No 4-cycle 7-set through C8 n = 2.** For T = {−36/35, 49/60, −85/84},
E_T(Q) = Z/2×Z/8 (conductor 110670; ellrank upper bound 0 by 2-descent; PARI's analytic rank is 0, with
L(E_T,1) ≈ 6.85). So S + 2E_T(Q) = S + ⟨R⟩ is a single degenerate cycle, and no 19/21 set, almost-septuple or septuple of the form T ∪ {4-cycle} exists.

**Theorem 9.2** (`PROOF_DRAFT` for Theorem 5.3; its hypotheses are `VERIFIED_FINITE_RESULT` per triple).
**Septuple exclusion for 19 triples.** For each triple marked **yes** in the T5.3 column of §9.4, no point P of
S + 2E_T(Q), at any height, makes T ∪ {x(P), x(P+R), x(P+2R), x(P+3R)} a rational Diophantine septuple. The
triples are:
* the 13 of §5.3;
* 624f10c0, 8b5fb81b, 43c6b1db and 7225c898 (settled at effort 1);
* 4095df6a (p = 40, sporadic) and C8 n = 5 (settled through the isogeny class, `gt_isogeny.py`).

Assumptions:
1. **rank Jac(G_T)(Q) = 0.** This is PARI 2.15.4's ellrank upper bound C − T − s = 0, where C is the 2-Selmer
   rank, T the 2-torsion rank, and s the rank of Sha[2]/2Sha[4] from the Cassels pairing (as PARI documents
   it). The bound is taken on Jac(G_T) itself for 17 triples, and on a curve isogenous to it for the other 2.
   C was also read off `ell2cover` and agrees in every case.
   * In the next two items, "#" is the numbering of §4.1.
   * It is a pure 2-Selmer bound (C − T = 0) for 10 triples: C8 n = 2, #3, #4, #8, #17, #18, #19,
     6ee02563, 624f10c0 and 8b5fb81b.
   * It uses the Cassels pairing for 9: s = 2 for #7, #13, #21 (C8 n = 4), #23, 08439ef7, 7225c898 and both
     isogeny cases; s = 4 for 43c6b1db.
   * This corrects the footnote of §4.1, which called every upper bound 0 a 2-Selmer bound.
2. **Torsion.** #Jac(G_T)(Q)_tors = 8 (elltors), and its 8 points map to the 8 natural points of G_T (§5.2).
   This was checked for every record.
3. **Model.** Connell's map from G_T to its Weierstrass model is correct (symbolic check [Q1]); the rebuilt
   Jacobian's conductor equals the recorded one.

The theorem assumes nothing about E_T: C8 n = 4 has no known generator, and C8 n = 5 has no Mordell–Weil data at
all.

Independent cross-checks:
* The review recomputed Jac(G_T) from the quartic invariants I, J and got the same first 13 exclusions.
* PARI's `ellanalyticrank` gives analytic rank 0 for the 5 exclusions with conductor ≤ 10¹³: C8 n = 2, #3, #4,
  #7 (a Cassels-pairing case) and 4095df6a (an isogeny case), with L(J,1) = 6.02, 13.97, 0.35, 6.50 and 4.15. By
  Gross–Zagier–Kolyvagin, L(J,1) ≠ 0 implies rank 0, but these values are floating-point, not certified.

**Theorem 9.3** (`VERIFIED_FINITE_RESULT`, conditional on ellrank's upper bounds). **Complete triple lists.**
On each of the 2472 m-box curves with rank E_n = 0 or rank E″_n = 0, the recorded triples are all the order-4
triples of that curve; the review re-derived all 2472 flags. Only two of these curves carry a triple:
* m = −1/2 carries exactly one, C8 n = 2;
* m = −3/2 (t = −5/7) carries exactly one, the probe triple {−64/255, 119/120, 225/136} (§2.4).

None of the 12 curves imported by stage 1b has a complete list.

**Finite-height coverage** (conditional on (A1)–(A3) of `src/p02/mw.py`, saturation at primes < 1000). For
each of the 27 triples with certified rank, every 4-cycle of coset points with canonical height ≤ the radius
of §9.2 has been tested on both diagonals.

**What is not determined.** No rank-0 argument decides almost-septuples through any of these triples. On all
38 searched triples the natural points of C_T and D_T (images of S, and x = A) have infinite order, so
rank J(X_T) ≥ 3 = g(X_T) whenever rank E_T ≥ 1 (§4.2, §4.4). Septuples are open for 20 triples:
* the 3 Γ-members, where G_T has genus 0;
* 10 triples where Jac(G_T) has positive rank. For each, a search of small multiples of a generator, over all
  torsion translates, gives rational x only at the 8 torsion points;
* 7 triples where the rank is undetermined: upper bound 1 or 2 on every curve of the isogeny class, and no point
  found.

### 9.4 Per-triple table

Column guide:
* **found by:** m-box, μ-box (with its p), or the THEORY list.
* **rank E_T:** the TripleMW rank; "[r,R], k pt" means uncertified, with k known generators.
* **cycles tested:** the nondegenerate cycles.
* **radius:** the certified ĥ-radius ("—" means no coverage claim).
* **Jac(G_T):** the rank of Jac(G_T). "(s=k)" marks a bound that needs the Cassels pairing, "isogeny" a result
  from the isogeny class, and "upper k, 0 pt" an undetermined rank.
* **T5.3:** excluded by Theorem 9.2.

The "#" of §4.1–§5.3 is a different numbering.

| # | id | found by | m (height) | kind | log₁₀ ht | ĥ(S) | rank E_T | cycles tested | radius | Jac(G_T) | T5.3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `7692f461` | m-box | -1/2 (2) | regular | 1.9 | 0.0 | 0 | 0 | ∞ | rank 0 | **yes** |
| 2 | `7346367b` | m-box | -3/2 (3) | gamma | 2.4 | 2.0 | 1 | 24 | 5000 | genus 0 (Γ) | no |
| 3 | `3ebc714d` | m-box | 3 (3) | sporadic | 3.5 | 4.7 | 1 | 15 | 5000 | rank 0 | **yes** |
| 4 | `d3c458fb` | m-box | 1/4 (4) | sporadic | 3.8 | 3.6 | 2 | 860 | 12000 | rank 1 | no |
| 5 | `3383f8a8` | m-box | -3/4 (4) | sporadic | 4.0 | 4.1 | 2 | 1171 | 12000 | rank 1 | no |
| 6 | `2ff684c0` | m-box | -3/4 (4) | sporadic | 4.6 | 5.0 | 2 | 1172 | 12000 | rank 0 | **yes** |
| 7 | `2944a3ae` | m-box | -31/20 (31) | regular | 4.7 | 0.0 | [0,2], 0 pt | 0 | — | upper 1, 0 pt | no |
| 8 | `8d9dbe53` | m-box | 11/2 (11) | sporadic | 5.5 | 5.8 | 2 | 741 | 12000 | rank 0 (s=2) | **yes** |
| 9 | `527814c3` | m-box | 15/2 (15) | sporadic | 6.3 | 7.4 | 1 | 12 | 5000 | rank 0 | **yes** |
| 10 | `a4af1d62` | m-box | -21/13 (21) | sporadic | 6.3 | 7.7 | 1 | 12 | 5000 | rank 1 | no |
| 11 | `3c4904fd` | m-box | -7/12 (12) | sporadic | 6.6 | 7.6 | 2 | 273 | 12000 | rank 1 | no |
| 12 | `6766af3a` | m-box | 25/8 (25) | sporadic | 6.9 | 6.5 | 2 | 312 | 12000 | rank 0 | **yes** |
| 13 | `2b6ab5df` | m-box | 1/11 (11) | sporadic | 6.9 | 7.8 | 1 | 12 | 5000 | rank 1 | no |
| 14 | `602cc17b` | m-box | -35/26 (35) | gamma | 7.1 | 6.2 | 1 | 13 | 5000 | genus 0 (Γ) | no |
| 15 | `6ee02563` | m-box | -37/23 (37) | sporadic | 7.3 | 6.1 | 2 | 369 | 12000 | rank 0 | **yes** |
| 16 | `46418fad` | m-box | 19/12 (19) | sporadic | 7.4 | 7.2 | 1 | 12 | 5000 | rank 0 | **yes** |
| 17 | `9119f51b` | m-box | 3/8 (8) | sporadic | 7.4 | 8.9 | 1 | 11 | 5000 | rank 1 | no |
| 18 | `3438893f` | m-box | 23/5 (23) | sporadic | 7.6 | 6.6 | 1 | 13 | 5000 | rank 0 (s=2) | **yes** |
| 19 | `c30288f0` | m-box | 13/11 (13) | sporadic | 7.9 | 9.1 | 1 | 11 | 5000 | rank 1 | no |
| 20 | `4095df6a` | m-box | -39/20 (39) | sporadic | 8.0 | 9.4 | 2 | 203 | 12000 | rank 0 (isogeny) | **yes** |
| 21 | `d648e6a3` | m-box | -19/24 (24) | sporadic | 8.2 | 8.0 | 2 | 596 | 12000 | rank 0 | **yes** |
| 22 | `e6576e7e` | m-box | 43/38 (43) | sporadic | 9.8 | 11.2 | 1 | 10 | 5000 | rank 2 | no |
| 23 | `8ba15fd7` | m-box | 29/44 (44) | sporadic | 10.6 | 9.6 | 1 | 10 | 5000 | upper 2, 0 pt | no |
| 24 | `08439ef7` | m-box | 73/36 (73) | sporadic | 11.2 | 11.7 | [2,4], 1 pt | 9 | — | rank 0 (s=2) | **yes** |
| 25 | `258b8184` | m-box | -65/42 (65) | sporadic | 11.3 | 16.4 | 2 | 170 | 12000 | upper 2, 0 pt | no |
| 26 | `23eacaa6` | m-box | 23/78 (78) | sporadic | 11.6 | 15.1 | [1,3], 1 pt | 8 | — | upper 1, 0 pt | no |
| 27 | `c207e4f4` | m-box | -27/68 (68) | sporadic | 11.7 | 15.0 | [1,3], 1 pt | 8 | — | upper 1, 0 pt | no |
| 28 | `27195725` | μ-box p=95 | 91/2 (91) | sporadic | 7.1 | 8.0 | [2,2], 1 pt | 11 | — | rank 1 | no |
| 29 | `8b5fb81b` | μ-box p=114 | -85/57 (85) | sporadic | 9.3 | 10.5 | 2 | 305 | 12000 | rank 0 | **yes** |
| 30 | `0fe4a213` | μ-box p=88 | -81/44 (81) | sporadic | 9.5 | 13.5 | 2 | 204 | 12000 | rank 0 (s=2) | **yes** |
| 31 | `624f10c0` | μ-box p=104 | -93/52 (93) | sporadic | 10.3 | 13.4 | [2,2], 1 pt | 9 | — | rank 0 | **yes** |
| 32 | `373e4f72` | μ-box p=221 | 213/4 (213) | sporadic | 10.7 | 12.9 | [1,3], 1 pt | 9 | — | upper 1, 0 pt | no |
| 33 | `7225c898` | μ-box p=259 | 107/76 (107) | sporadic | 12.0 | 14.8 | 1 | 8 | 5000 | rank 0 (s=2) | **yes** |
| 34 | `b8a0c69d` | μ-box p=272 | -257/136 (257) | sporadic | 12.1 | 15.5 | [3,3], 2 pt | 144 | — | rank 2 (isogeny) | no |
| 35 | `abfb7113` | μ-box p=124 | -109/62 (109) | sporadic | 12.3 | 15.7 | [1,3], 1 pt | 8 | — | upper 2, 0 pt | no |
| 36 | `43c6b1db` | μ-box p=204 | -49/102 (102) | sporadic | 14.2 | 19.2 | [2,2], 1 pt | 7 | — | rank 0 (s=4) | **yes** |
| 37 | `9eff0798` | theory | 161/200 (200) | regular | 8.3 | 0.0 | [1,1], 0 pt | 0 | — | rank 0 (s=2) | **yes** |
| 38 | `6918f5ff` | theory | 529/17220 (17220) | regular | 14.1 | 0.0 | no MW (mw_timeout) | 0 | — | rank 0 (isogeny) | **yes** |
| 39 | `68c4eb5c` | theory | 1687/780 (1687) | gamma | 14.1 | 12.1 | 1 | 9 | 5000 | genus 0 (Γ) | no |

### 9.5 Open items

1. **Almost-septuples.** A per-triple determination needs elliptic Chabauty on a cover of X_T, or a Mordell–Weil
   sieve combining E_T, F_Y and F_Z (§4.4). Neither was attempted, and neither is available in PARI.
2. **The 7 undetermined Jac(G_T).** A 4-descent, or 2-power isogeny descents beyond PARI's Cassels-pairing bound
   (e.g. Magma), could settle them. Each one proved to have rank 0 adds an exclusion.
3. **12 triples with an uncertified rank of E_T** (including C8 n = 3, 4, 5) carry no coverage claim.
4. **More triples.** The μ-box is a height box, and its yield falls with p: 24, 8 and 4 triples in the three
   p-ranges above. It gave 7 new triples at p = 104–272. One triple has n-height 192520, so the n-bound
   (2·10⁵) and not only p limits the box.
5. **The surface 𝒟.** The general-type sketch (§2.7) and the question of more genus ≤ 1 curves (39 triples:
   C8, Γ, and 32 sporadic) are open.
6. **Prior art.** The audit could not read Dujella's 2024 book or Mikić's 2014 thesis, and either may contain an
   order-4 remark (§10).

### 9.6 Recommendation: **stop scaling; keep the cheap parts**

* **Evidence.**
  * 13522 diagonals in production and 47742 more in the review's 4× run: 0 squares.
  * Each triple has finitely many 4-cycle almost-septuples (genus 3) and septuples (genus 9, or 5 on Γ).
  * Septuples are excluded at every height for 19 of the 39 triples.
  * None of the 34 public 20/21 sets contains an order-4 triple (audit).
* **Where hits could still come from.** Only new triples bring new low-height cycles. A new triple costs about
  3–4 CPU-minutes in the μ-box at p ≈ 200–290, and the cost grows with p.
* **Do not scale up** the diagonal search. Nothing computed here points to a square diagonal.
* **Continue only as a low-priority background task**, when CPU is idle: extend the μ-box (larger p and n-bound),
  import, run stage 2, then screen with G_T (Theorem 5.3) and `gt_isogeny.py`. Each new triple costs minutes and
  either gets a Theorem 5.3 exclusion or a few hundred low-height diagonals.
* **Keep** `hubs_order4k.jsonl` (12 certified rank-2 hubs, plus 1 uncertified) as input for other hub-based
  searches.
* **Drop** the rank-0 C_T/D_T/F_Y/F_Z route (§4.2) and deeper coset radii on existing triples; the review's 4×
  radius run found nothing.

### 9.7 Commands to resume (repository root; every step is resumable and idempotent)

```
nice -n 5 python3 -m src.p02.order4 mubox --pmin 2 --pmax 320 --hbound 200000 --budget-seconds 1800  # continues after p = 290
nice -n 5 python3 -m src.p02.order4 mubox --pmin 2 --pmax 150 --hbound 1000000 --budget-seconds 1800 # a new box: larger n-bound
nice -n 5 python3 -m src.p02.order4 search --height 5000 --points 10000 --height-cap 12000 --budget-seconds 1800
nice -n 5 python3 results/P02/order4_theory/screen_build.py                  # G_T screening of new triples
nice -n 5 python3 results/P02/order4_theory/gt_isogeny.py                    # isogeny-class bounds where unsettled
nice -n 5 python3 results/P02/order4_theory/gt_isogeny.py --selmer-settled   # (C, T, s) of the rank-0 cases
nice -n 5 python3 results/P02/order4_theory/gt_isogeny.py --analytic         # analytic-rank cross-check
python3 -m src.p02.order4 verify && python3 -m src.p02.order4 summary && python3 -m src.p02.order4 hubs
nice -n 5 python3 -m src.p02.order4 curves --hmax 100 --budget-seconds 2100 --max-effort 1        # m-box: resumes at m-height 80
python3 tests/p02/test_order4.py                                             # 23 tests, about 4 s
```

State files:
* `results/P02/order4/mubox_state.json`: box `200000:2` has p_done = 290. A different (hbound, pmin) starts a new
  box.
* `results/P02/order4/state.json`: stage 1 of the m-box, not finished at hmax 100; the next index is 7846.
* `search/<id>.json`: one per triple. C8 n = 5's file records `mw_timeout`. To retry it, delete the file and rerun
  with a larger `mw_timeout`, which needs a code parameter. There is little point, since it has no generator.

## 10. Prior art

**Source:** the web prior-art audit `research/P02_ORDER4_PRIOR_ART_2026-09-25.md`. Its searches ran on 2026-09-25/26,
and a skeptical verifier re-read the primary sources on 2026-09-26. Its labels are quoted below; "VF" means the
verifier fetched and read the primary source. The "checked here" items were verified by this workflow (in the
arXiv texts, or by `prior_art_dp_check.py`). **No novelty is claimed.** `NO_PRIOR_STATEMENT_FOUND_2026-09-25` is a
statement about the sources the audit read. It could not read Dujella's 2024 book or Mikić's 2014 thesis, and
either may contain an order-4 remark.

**Notation.** Dujella's papers write E: y² = (ax+1)(bx+1)(cx+1), **P = (0, 1)** and **S = (1/abc, rst/abc)**. On the
monic model E′: y² = (x+ab)(x+ac)(x+bc) they write P′ = (0, abc) and S′ = (1, rst). So **Dujella's S is our R**,
**Dujella's P is our S**, and Dujella–Mikić's R with 2R = S is our R′ of §1.2.

| statement here | prior art | audit label / our check |
|---|---|---|
| order-4 criterion (1+BC)² = BC(A−B)(A−C) (§1.4) | A. Dujella, M. Mikić, *Rank zero elliptic curves induced by rational Diophantine triples*, Rad HAZU (2020), arXiv:2005.11666, **Lemma 1(iii)** | `PRIOR_ART_FOUND` (VF); checked here in the text |
| R of order 4 ⟹ E_T(Q)_tors = Z/2×Z/8, R = 2R′ with R′ of order 8 (§1.4) | Dujella–Mikić 2020 §3 ("the point R, such that 2R = S, is of order 8 and therefore the torsion group of E is Z/2Z×Z/8Z") | `PRIOR_ART_FOUND`; checked here |
| the harmonic form 1/(1+AB) + 1/(1+AC) = 1/(1+BC) (§1.4) | an algebraic reformulation of the Dujella–Mikić factor: numerator = (1+BC)² − BC(A−B)(A−C) | `PRIOR_ART_FOUND` in substance; this exact form was not seen in print |
| the explicit half R′ = ((1+rs+rt+st)/abc, (r+s)(r+t)(s+t)/abc) (§1.2) | Dujella–Mikić 2020 §2 | checked here in the text |
| the R-translation facts (R-edges: x(P ± R) = d∓ and x(P)x(P ± R) + 1 = □; §1.3) | A. Dujella, Acta Arith. 81 (1997), Thm 1 (algebraic form); A. Dujella, JTNB 13 (2001), Prop. 1 and Thm 1 (elliptic-curve form); DKMS 2017 §2, Prop. 1 | `PRIOR_ART_FOUND` (cite both 1997 and 2001) |
| T regular ⟺ R = ±2S (§2.3) | recalled in Dujella–Mikić 2020 §2 ("regular iff S = ∓2P") | known |
| every Z/2×Z/8 curve is induced by a triple | A. Dujella, *On Mordell–Weil groups of elliptic curves induced by Diophantine triples*, Glas. Mat. 42 (2007), arXiv:0705.1875, §6, and Campbell–Goins: triples {2T/(T²−1), (1−T²)/(2T), (6T²−T⁴−1)/(2T(T²−1))} with ab = −1 (R is then 2-torsion) | `PRIOR_ART_FOUND`; §2.1 answers a finer question (the order-4 triples without zero squares on a given curve) |
| the regular order-4 family C8 (§2.3; STRUCTURE §6.3) | A. Dujella, J. C. Peral, *Elliptic curves induced by Diophantine triples*, RACSAM 113 (2019), arXiv:1712.02082, **§5**: "we force the point with the first coordinate 1/abc to be of order 4. The condition becomes −4r⁴+4r²+1 = square", i.e. Y² = X³+X²+X+1, rank 1; Dujella–Mikić 2014, Remark 4, prints the "6P" member | `PRIOR_ART_FOUND` (VF). C8 n = 2 = {−36/35, 49/60, −85/84} is the point r = −2/5 (audit) |
| the Γ **curves** (§2.6) | Dujella–Peral §5, first family (2w⁴+4w³+2w²+1 = □, "equivalent to the family C13 of Lecacheux"), induced there by **regular** triples with R of infinite order | curve of the first Γ-member (T₀ = the probe triple): `PRIOR_ART_FOUND` (Q-isomorphic to the w = 3 curve, audit). Checked here: the second Γ-member's curve is Dujella–Peral's own example curve (w = 26/89); the w-box gives exactly these two curves |
| the order-3 analogue for septuples | A. Dujella, M. Kazalicki, M. Mikić, M. Szikszai, *There are infinitely many rational Diophantine sextuples*, IMRN (2017), **Remark 5**: with S′ = [1, rst] of order 3, "the natural choice for extending the set, the number x(T + 2S′), is already in the set" | `PRIOR_ART_FOUND` (VF); checked here |
| the 19/21 consequence of an order-4 R-orbit (§1.5) | ingredients: DKMS §2, Prop. 1, Remark 5; the Dujella–Mikić criterion; Dujella 1997/2001 | statement `NO_PRIOR_STATEMENT_FOUND_2026-09-25`; ingredients `PARTIAL_PRIOR_ART`. It is a short corollary, which experts may regard as implicit in DKMS Remark 5 |
| the order-4 triples on the Γ curves, and the sporadic order-4 triples (§2.6, §2.7, §9) | — | `NO_PRIOR_STATEMENT_FOUND_2026-09-25` |
| explicit searches of the diagonal conditions (§4.3, §9) | — | `NO_PRIOR_STATEMENT_FOUND_2026-09-25` |
| the Pythagorean parametrisation, D_μ, E″_μ, X_T, F_Y, F_Z, G_T, Theorem 5.3 (§2–§5) | — | not audited separately; nothing found in the sources read |

**Caveat from the audit (§2.2 there): 19/21 is cheap by itself.** Take any sextuple and add the regular fifth
element of one of its sub-quadruples (Dujella 1997, Thm 1). This generically gives a 7-set with exactly 19/21,
whose two missing pairs share a vertex. The order-4 sets differ in these ways:
* the two missing pairs are **disjoint**;
* the 7-set contains **no sextuple**;
* it is a triple plus a circular Diophantine 4-tuple, each of whose members extends T;
* each diagonal alone is a one-condition route to a 20/21 set.

The audit also found **34 publicly known 20/21 sets** (Dujella's `ratio.html` and Rathbun's table). None contains an
order-4 triple, and `known.py` holds 5 of them. The septuple question is `OPEN_CONFIRMED_AS_OF_2026-09-25`
(Dujella's problem list of 2026-09-18).

## 11. Review findings (adversarial review of 2026-09-25) and their disposition

* **F1 (statistics in the BUILD report and the README): FIXED.** The corrected values are in
  `src/p02/ORDER4_README.md` §7.1 (§9.1 here states the m-box range): 9.2% (6 of 65 curves) for m-height < 10, 0.14% for 50–80, histogram 7:7 and
  8:1, and an m-box of 7735 m of height ≤ 79 plus 111 of height 80.
* **F2 (`rigorous_from_quotients` omitted x = −1/B on D_T): FIXED.** `order4.quotient_torsion_x` lists every
  finite x of D_T(Q)_tors, including −1/B (the image of O). The regression test is
  `test_quotient_torsion_x_complete`. The cycle through T_B is degenerate (d₁ = d₃), and the path never ran,
  since no quotient had rank 0. No result changes.
* **F3 (item (3) of the brief has its indices swapped): FIXED in this note** (§1.5, §0 item 1) and in the README.
  The code always tested both diagonals. The probe scripts contain no such statement, so the wrong sentence
  exists only in the brief text.
* **F4 (three different test runtimes): FIXED.** The suite has 23 tests and takes about 4 s.
