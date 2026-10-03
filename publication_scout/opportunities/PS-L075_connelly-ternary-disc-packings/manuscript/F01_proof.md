# Connelly's conjecture fails for the ternary cases 78 and 123

Draft written proof of finding F01 (PS-L075), 2026-10-03. Status: computer-assisted proof written by an AI agent.
It has not been reviewed by a human. Every computational step has been run in two independent implementations, and
both implementations were written by agents of the same model family, so the evidence is correlated (see §8).
Code and outputs are in `verification/exact_algebraic/`.

---

## 1. Statement being tested

Source S1 (Fernique–Pchelina, SoCG 2023), Conjecture 3: *"(Connelly, 2018). If a finite set of discs allows a
triangulated saturated packing, then the density of packings by these discs is maximized on a triangulated packing."*
In S1 a packing is *triangulated* "if the graph formed by connecting the centers of every pair of tangent discs is a
triangulation", and *saturated* if "no more discs from this set can be added".

Fernique–Hashemi–Sizova (FHS21) list 164 pairs (r, s), 1 > r > s, for which the discs {1, r, s} allow a triangulated
packing that uses all three sizes. We number the cases as in the authors' `cases.csv` (repository
tooticki/ternary_triangulated_disc_packings, commit 9c0e7249). Pchelina's thesis (2023, Sec. 5.1) lists **case 78**
among the 18 open "two coronas" cases and **case 123** among the 50 open "empty polyhedra" cases. Neither case is
among the 45 counterexamples of the thesis (Thm 3.2) or of the 2026 survey.

## 2. Definitions used

* A **packing** is a set P of closed discs in R² whose interiors are pairwise disjoint. A *packing by the discs
  {1, r, s}* is one in which every radius lies in {1, r, s}. A size need not be used.
* **Density.** For a packing P and a point c, set δ_R(P, c) = |B(c,R) ∩ ∪P| / (πR²), where B(c,R) is the closed disc
  of radius R about c. The **upper density** is δ⁺(P) = limsup_{R→∞} sup_c δ_R(P, c). Every usual notion of density
  (a limit, a limsup or a liminf about a fixed centre) is at most δ⁺(P). For a periodic packing all of these notions
  coincide (Lemma 2). Our upper bound (Theorem B) is stated for δ⁺, and our lower bound (Theorem A) is for periodic
  packings, so the result does not depend on which notion is chosen.
  *Square-based density (the definition of S1/S2), added 2026-10-03 after red-team GAP-1c.* S1 and S2 define
  δ(P) = limsup_n |[−n,n]² ∩ ∪P| / |[−n,n]²|. This is also at most δ⁺(P): for any bounded measurable Q and any R > 0,
  |Q ∩ ∪P| = (πR²)⁻¹ ∫ |B(c,R) ∩ Q ∩ ∪P| dc ≤ (πR²)⁻¹ ∫_{Q+B_R} |B(c,R) ∩ ∪P| dc ≤ |Q + B_R| · sup_c δ_R(P, c),
  where the first equality is Fubini (each point of Q lies in B(c,R) for a set of centres c of area πR²). With
  Q = [−n,n]², |Q + B_R| / |Q| → 1 as n → ∞ for fixed R, so the square density is at most sup_c δ_R(P, c) for every R,
  hence at most δ⁺(P). For a periodic packing the square density equals the cell density by the same cell-count
  argument as in Lemma 2 (a square of side 2n is covered by the translates of a fundamental cell meeting it, and the
  cells meeting its boundary number O(n)).
* **Contact graph.** The vertices are the centres of the discs, with a straight segment between the centres of every
  two tangent discs. It is a plane graph: two such segments never cross (Lemma 1).
* **Triangulated packing** (our reading of S1). The contact graph is a triangulation of the plane, meaning every face
  is a bounded triangle bounded by exactly three edges. Since every radius is at least s > 0, the graph is locally finite.
  So (i) every face is the triangle of three mutually tangent discs; (ii) around every vertex v the incident faces form
  a cycle f_1, …, f_k (consecutive faces share an edge), and their angles at v sum to 2π; (iii) there are no rattlers,
  because an isolated vertex inside a face would contradict "every face is a triangle".
* **Corona.** For a disc v with radius x in a triangulated packing, the corona is the cyclic sequence of its neighbours
  w_1, …, w_k. Consecutive neighbours are tangent to each other. Its **count vector** m(v) ∈ N⁶ counts the faces around
  v by the unordered pair of radii {ρ(w_i), ρ(w_{i+1})} ∈ {11, 1r, 1s, rr, rs, ss}.
* **Tangent triangle data.** For radii a, b, c, the triangle of three mutually tangent discs has sides a+b, b+c, c+a.
  * Its area (Heron) is A_{abc} = √(abc(a+b+c)).
  * Its angle at the a-vertex is θ_a(b,c), with cos θ_a(b,c) = 1 − 2bc/((a+b)(a+c)). Equivalently,
    tan(θ_a/2) = √(bc/(a(a+b+c))).
  * The area covered by the three discs inside the triangle is D_{abc} = ½(a²θ_a + b²θ_b + c²θ_c).
  * Its density is D_{abc}/A_{abc}. If a = b = c, this density is π/√12 = 0.9068996821.

## 3. The radii

| case | r: minimal polynomial (irreducible over Q) | r | s: minimal polynomial (irreducible over Q) | s |
|---|---|---|---|---|
| 78 | 9r⁴ − 180r³ + 174r² − 36r + 1 | 0.72959351463695055321724138361 | 9s⁴ − 108s³ + 390s² − 492s + 169 | 0.54506912693327589833720576790 |
| 123 | 8r¹¹ + 67r¹⁰ + 160r⁹ + 40r⁸ − 104r⁷ + 78r⁶ − 256r⁵ + 496r³ − 633r² + 336r − 64 | 0.73304622708081681583139277480 | s¹¹ + 39s¹⁰ + 164s⁹ + 540s⁸ + 1390s⁷ + 2450s⁶ + 2884s⁵ + 1644s⁴ + 89s³ − 769s² − 176s − 64 | 0.54548010918447888324506503218 |

The polynomials come from the authors' `cases.csv`. Irreducibility was checked by flint and by sympy. The radii are
the real roots in exact rational isolating intervals of width < 10⁻⁴⁰ (sympy), refined by arb (`results_A.json`).

In both cases r ∈ Q(s). For case 78, r = (9s³ − 93s² + 235s − 99)/4. For case 123, r is a degree-10 polynomial in s,
given in `closure_bound_A_output.txt`. Both identities were checked exactly: m_r(P(s)) ≡ 0 mod m_s, and P(s) lies in
the isolating interval of r. PARI's `nfroots` gives the same polynomials.

## 4. The competitor packings (Theorem A)

**Construction.** Let T(c₁ρ₁, c₂ρ₂; ρ) be the unique point c such that |c − c₁| = ρ₁ + ρ and |c − c₂| = ρ₂ + ρ, and
c lies to the left of the directed line c₁ → c₂. This is the centre of a disc of radius ρ tangent to both given discs,
the "stick" of Fernique's `lower_bound.sage`. With x = s:

* **Case 78** (the r9↔r2 flow of Fernique 2022, at ratio s):
  * Discs: c₀ = (0,0) with radius 1; c₁ = (1+s, 0) with radius s; c₂ = T(c₀,c₁; s); c₃ = T(c₂,c₁; s);
    c₄ = T(c₂,c₃; 1); c₅ = T(c₃,c₁; 1). Radii of c₂…c₅: s, s, 1, 1.
  * Two further points c₆ = T(c₄,c₅; 1) and c₇ = T(c₀,c₄; 1) define the lattice, with u = c₆ − c₀ and v = c₇ − c₅.
* **Case 123** (the r2↔1 flow at ratio s):
  * Discs: c₀ = (0,0), c₁ = (2,0) and c₂ = T(c₀,c₁; 1) = (1, √3), all of radius 1; c₃ = T(c₂,c₁; s);
    c₄ = T(c₃,c₁; s); c₅ = T(c₃,c₄; s), all of radius s.
  * Two further points c₆ = T(c₅,c₄; 1) and c₇ = T(c₃,c₅; 1) define the lattice, with u = c₆ − c₂ and v = c₇ − c₀.

The packing is P = {disc(c_i + ku + lv, ρ_i) : i = 0..5, k, l ∈ Z}. It has 3 unit discs and 3 discs of radius s per
cell. Numerical values (30 digits, from the exact towers) are below. Exact expressions lie in a tower of quadratic
extensions of Q(s).

| case 78 | x | y | ρ |
|---|---|---|---|
| c₀ | 0 | 0 | 1 |
| c₁ | 1.54506912693327589833720576790 | 0 | s |
| c₂ | 1.16049040750018225125347164972 | 1.02004932287728928822816898602 | s |
| c₃ | 2.23616839394157676065083484748 | 0.843079602222591911612736654569 | s |
| c₄ | 1.93302497096682020042207453367 | 2.35811843740454963728378081175 | 1 |
| c₅ | 3.00870295740821470981943773143 | −0.494989512304668437442875171157 | 1 |
| u | 3.68211517685834787804643515936 | 1.38823006668638636203433832667 | |
| v | −3.04330009247694987772589142161 | 2.49469024947636726054511931947 | |

| case 123 | x | y | ρ |
|---|---|---|---|
| c₀ | 0 | 0 | 1 |
| c₁ | 2 | 0 | 1 |
| c₂ | 1 | 1.73205080756887729352744634151 | 1 |
| c₃ | 2.52048105122714139383005711511 | 1.45520041341334101009858809355 | s |
| c₄ | 3.35192350883770272851385298281 | 0.748873550165061366294326057727 | s |
| c₅ | 3.54789928698080941753358336885 | 1.82208727186491358143214226823 | s |
| u | 3.87240456006484412234391009792 | −0.706326863248279643804262035821 | |
| v | 2.54789928698080941753358336885 | 3.00043729112271830810187211382 | |

**Lemma A1 (P is a packing).** For all i, j and all lattice vectors w = ku + lv with (i, w) ≠ (j, 0), we have
|c_j + w − c_i| ≥ ρ_i + ρ_j.

*Proof (finite check).*
1. **Reducing to finitely many translates.** Let g₁₁ = |u|², g₂₂ = |v|², g₁₂ = u·v. By Gershgorin,
   |ku + lv|² ≥ λ_min(k² + l²) with λ_min ≥ min(g₁₁, g₂₂) − |g₁₂|. This bound is 7.74 for case 78 and 7.75 for case 123.
2. If |w| > D + 2, where D = max|c_i − c_j| (3.05 for case 78, 3.99 for case 123), then
   |c_j + w − c_i| > 2 ≥ ρ_i + ρ_j. So only |k|, |l| ≤ 2 (case 78) or ≤ 3 (case 123) need checking: 318 and 462
   ordered triples (i, j, w).
3. **Tangent pairs.** For each triple we compute g = |c_j + w − c_i|² − (ρ_i + ρ_j)² exactly in the field. Exactly
   30 ordered triples (15 unordered contacts per cell) have g = 0 as an algebraic identity:
   * Case 78: (0,1), (0,2), (0,4−u−v), (0,4−u), (0,5−u), (0,5+v), (1,2), (1,3), (1,5), (2,3), (2,4), (3,4), (3,5),
     (4,5+v), (4,5+u+v).
   * Case 123: (0,1), (0,2), (0,3−v), (0,4−u), (0,5−v), (1,2), (1,3), (1,4), (1,5−v), (2,3), (2,4−u), (2,5−u), (3,4),
     (3,5), (4,5).
4. **All other pairs.** For every other triple, g > 0 is certified by ball arithmetic. The smallest value of g is
   > 7.1·10⁻⁴ for case 78 and > 4.7·10⁻³ for case 123. ∎

Two implementations, sharing no code:
* **Method A** (`tower_exact.py`): an explicit tower Q(s)(q₁)…(q_k) of quadratic extensions over python-flint. A zero
  normal form proves g = 0. For four contacts of case 123 that have non-canonical normal forms, the proof is a
  characteristic-polynomial certificate: every irreducible factor of the characteristic polynomial of g except X is
  shown to be nonzero at the arb ball of g. Signs are certified with arb at 3000 bits.
* **Method B** (`pari_check.gp`): PARI/GP absolute number fields built with `rnfequation`. Here `g == 0` is exact
  polmod equality. Both methods give the same counts.

A third, rational check (the earlier `verification/verify_packing.py` and the red team's `rt_packing.py`) verifies
the packing dilated by a factor 1 + 10⁻⁹ in exact rational arithmetic. That check does not need the exact tangencies.

The contact graph of P has 6 vertices and 15 edges per cell, so (Euler on the torus) it has 9 faces per cell: 6
triangles and 3 quadrilaterals. P is therefore not triangulated, as expected for a flow packing.

**Lemma 2 (density of a periodic packing).** If P has a lattice Λ with fundamental cell area |det(u,v)| and discs of
radii ρ₀..ρ_{n−1} per cell, then δ_R(P, c) → π Σρ_i² / |det(u,v)| uniformly in c, so every density notion equals this value.

*Proof.* The cells c + ku + lv + F (F a fundamental parallelogram of diameter d) that meet B(c,R) lie in B(c, R+d).
Those that meet B(c, R−d) lie inside B(c,R). So the number of cells meeting B(c,R) is πR²/|det| + O(R), and the
same holds for the cells contained in B(c,R). Each disc of radius ≤ 1 is assigned to the cell of its centre, so
|B(c,R) ∩ ∪P| = (πR²/|det|)·πΣρ_i² + O(R). ∎

**Theorem A.** P has density δ(P) = π·α, where α = (3 + 3s²)/|det(u,v)| is algebraic:

* **Case 78.** α has minimal polynomial (degree 16)
  1364224X¹⁶ + 1206724608X¹⁵ − 8273249594592X¹⁴ + 513595574949312X¹³ + 74703951934714305X¹² +
  1400239635491437848X¹¹ − 8378780894914720626X¹⁰ + 2619579451015585368X⁹ + 15911248129844255055X⁸ +
  11328606980013276432X⁷ + 2904994383634835460X⁶ − 4491756433515763440X⁵ + 5091620263008163551X⁴ +
  1244763483520466520X³ − 539945968512582450X² − 812644183445913000X + 219497895461300625.
  It has 10 real roots, and α is the one in [147110377463746682/506984478035574629, 108376876236203821/373497743510843744].
  So α = 0.290167418998228351522135702816… and **δ(P₇₈) = 0.9115878318359455909055547429861…**.
  The cell area |det(u,v)| = 13.4105375194834319367… is algebraic of degree 16.
* **Case 123.** α is algebraic of degree 88. The polynomial is in `results_A.json` under key `alpha.minpoly`.
  α = 0.290094211940433751723113524891… lies in [95452317707123882/329039028626753513, 175963973113258773/606575263726358614],
  so **δ(P₁₂₃) = 0.9113578450809871527661763933…**. The cell area 13.4185567595779060031… has degree 88.

*How the minimal polynomials were obtained, and their cross-checks.*
* **Method A.** The characteristic polynomial is obtained by successive norms down the tower and a resultant with
  m_s (flint). It is factored, and the unique irreducible factor that vanishes at α is identified: all other factors
  are certified nonzero at the arb ball of α.
* **Method B.** PARI computes `charpoly` in the absolute field and checks that it is irreducible.
* The two polynomials are **identical** (`pari_check_output.txt`: "identical to the Method A minimal polynomial: 1").
* The isolating interval comes from sympy's exact real-root isolation. The arb ball of α meets only that interval.
* `final_compare.py` re-identifies the root independently, by flint's rigorous root enclosures matched against a
  100-digit evaluation of the original floating-point construction.

## 5. Every triangulated packing (Theorem B)

### 5.1 Local facts

**Lemma 1 (non-crossing).** In a packing, two contact segments [c₁c₂] and [c₃c₄] cannot cross at a point that is
interior to both.

*Proof.* [c₁c₂] ⊂ D₁ ∪ D₂, since |c₁ − c₂| = ρ₁ + ρ₂. A common interior point p would lie in, say, D₁ ∩ D₃, hence on
∂D₁ ∩ ∂D₃. On [c₁c₂], the only point of ∂D₁ is the tangency point t₁₂ of D₁ and D₂, so p = t₁₂. Near t₁₂ the
complement of D₁ ∪ D₂ consists of two cusps of opening angle 0, so a disc D₃ of positive radius cannot have t₁₂ on its
boundary while keeping its interior outside D₁ ∪ D₂. ∎

**Lemma 3 (sectors lie in their faces).** Let f = c_v c_a c_b be a face. The sector of D_v between the rays c_v c_a
and c_v c_b is contained in f.

*Proof.* Suppose a point p of the sector lies beyond the line c_a c_b. Then [c_v p] meets the segment [c_a c_b] at a
point q with |q − c_v| < |p − c_v| ≤ ρ_v, so q is in the interior of D_v. But [c_a c_b] ⊂ D_a ∪ D_b, since the two
discs are tangent. So the interior of D_v meets D_a or D_b, and therefore meets its interior, which is impossible. ∎

**Consequences.**
* The faces around v have angles summing to 2π, so D_v is the union of its sectors, and each sector lies in its own face.
* For any region X, |X ∩ ∪P| ≤ Σ_{faces f meeting X} D_f.
* Around v, Σ_p m(v)_p θ_x(p) = 2π, where x = ρ(v) and p runs over the six pairs.

**Lemma 4 (admissible coronas; computer-assisted).** For each of the two cases and each x ∈ {1, r, s}, the only count
vectors m ∈ N⁶ with Σ_p m_p θ_x(p) = 2π are the following two.

| case | centre | hexagonal | special corona (count vector) | example word |
|---|---|---|---|---|
| 78 | 1 | {11:6} | {11:2, 1s:2, rr:1, rs:2} | |
| 78 | r | {rr:6} | {1r:2, 1s:2, rr:1, ss:1} | 1rr1ss |
| 78 | s | {ss:6} | {11:1, 1r:2, rs:2} | 11rsr |
| 123 | 1 | {11:6} | {1r:4, rr:1, rs:2} | |
| 123 | r | {rr:6} | {11:1, 1r:1, 1s:1, rs:3} | 11rsrs |
| 123 | s | {ss:6} | {1r:2, rr:3} | 1rrrr |

*Proof.* Every angle θ_x(p) is at least θ_1(s,s) = 0.7211, so Σ m_p ≤ 8.
1. Enumerate all count vectors coordinate by coordinate. Prune as soon as a certified lower bound of the partial sum
   exceeds 2π. This is complete, because the partial sums of a solution never exceed 2π.
2. Discard every vector whose angle sum is certified ≠ 2π.
3. Results: case 78 tests 2486 / 1212 / 741 vectors for centres 1 / r / s, and 2 survive for each centre. Case 123 tests
   2465 / 1227 / 733, and again 2 survive for each centre.
4. The two implementations are independent: arb at 300 bits with θ = arccos(1 − 2bc/((a+b)(a+c))), and mpmath interval
   arithmetic with θ = 2·atan(√(bc/(a(a+b+c)))). They give identical lists (`tri_bound_exact.py`).

The survivors are an over-approximation of what can occur, which is all the argument needs. In fact all six special
coronas close exactly:
* The product of e^{iθ} over the corona equals 1 as an algebraic identity in Q(s, Heron roots).
* The arb angle sum lies within 1 of 2π.
* Both facts were checked by python-flint (`closure_bound_A.py`) and PARI (`closure_bound_B.gp`).
* The hexagonal coronas close trivially, since 6·(π/3) = 2π. ∎

**Consequence (possible face types).** A face type t can occur only if, for each of its vertices x, some admissible
x-corona contains the pair t∖{x}.
* **Case 78:** possible types are 111, 11s, 1rr, 1rs, rrr, rss, sss. The types 11r, 1ss and rrs are impossible.
* **Case 123:** possible types are 111, 11r, 1rr, 1rs, rrr, rrs, sss. The types 11s, 1ss and rss are impossible.

### 5.2 Counting with boundary control

Fix a triangulated packing P by {1, r, s}, a centre c and R ≥ 2.
* F_R is the set of faces meeting B(c,R), and n(t) is the number of faces of type t in F_R.
* A vertex is *interior* if all its incident faces lie in F_R. I is the set of interior vertices.
* For v ∈ I and a face type t, c_v(t) is the number of type-t faces at v. It is determined by the corona of v.
* k_x(t) is the multiplicity of x in t.

**Lemma 5 (incidence identities).** For every face type t and every x ∈ t:

k_x(t)·n(t) = Σ_{v ∈ I, ρ(v) = x} c_v(t) + e_{x,t},  with 0 ≤ e_{x,t} ≤ 8·(8R + 8)/s².

*Proof.* Count incidences (v, f) with f ∈ F_R of type t and v a vertex of f of radius x. Counting by faces gives
k_x(t)n(t). Counting by vertices gives, for v ∈ I, exactly c_v(t). The other vertices (boundary vertices) contribute
between 0 and 8 each, since the degree is at most 8.

A boundary vertex v lies in some f ∈ F_R and in some f' ∉ F_R. Since f' does not meet B(c,R), v ∉ B(c,R). Since f
meets B(c,R) and faces have diameter ≤ 2, |v − c| ≤ R + 2. The discs of the boundary vertices are disjoint, have area
≥ πs², and lie in B(c,R+3) ∖ B(c,R−1). So there are at most ((R+3)² − (R−1)²)/s² = (8R + 8)/s² of them. ∎

In what follows, O(R) denotes a quantity bounded in absolute value by a constant (depending only on r, s) times R.

**Lemma 6 (bundle structure).** Let N_x be the number of v ∈ I of radius x with the special corona.
* **Case 78:** n(11s), n(1rr), n(rss) = N_s + O(R); n(1rs) = 2N_s + O(R); n(rrr) ≥ N_s/3 − O(R);
  n(111) ≥ 2N_s/3 − O(R); and n(11r), n(1ss), n(rrs) = O(R).
* **Case 123:** n(11r) = 2N_s + O(R); n(1rr) = N_s + O(R); n(1rs) = 2N_s + O(R); n(rrs) = 3N_s + O(R); and
  n(11s), n(1ss), n(rss) = O(R).

*Proof.* Apply Lemma 5 with the corona table. The pair p at centre x gives the face type {x} ∪ p.

*Case 78.* The special corona data are c*_1 = {111:2, 11s:2, 1rr:1, 1rs:2}, c*_r = {1rr:2, 1rs:2, rrr:1, rss:1} and
c*_s = {11s:1, 1rs:2, rss:2}. The hexagonal coronas only give 111, rrr, sss.
* (t, x) = (11s, s): n(11s) = N_s + O(R).
* (1rs, s): n(1rs) = 2N_s + O(R).
* (rss, s): 2n(rss) = 2N_s + O(R).
* (rss, r): n(rss) = N_r + O(R), hence N_r = N_s + O(R).
* (1rr, r): 2n(1rr) = 2N_r + O(R).
* (1rr, 1): n(1rr) = N_1 + O(R), hence N_1 = N_s + O(R).
* (rrr, r): 3n(rrr) = N_r + 6H_r + O(R) ≥ N_s − O(R).
* (111, 1): 3n(111) = 2N_1 + 6H_1 + O(R) ≥ 2N_s − O(R).
* Impossible types: (11r, 1): 2n(11r) = 0 + O(R); (1ss, 1): n(1ss) = O(R); (rrs, r): 2n(rrs) = O(R).

*Case 123.* The special corona data are c*_1 = {11r:4, 1rr:1, 1rs:2}, c*_r = {11r:1, 1rr:1, 1rs:1, rrs:3} and
c*_s = {1rs:2, rrs:3}.
* (1rs, s): n(1rs) = 2N_s + O(R).
* (rrs, s): n(rrs) = 3N_s + O(R).
* (rrs, r): 2n(rrs) = 3N_r + O(R), hence N_r = 2N_s + O(R).
* (11r, r): n(11r) = N_r + O(R) = 2N_s + O(R).
* (1rr, r): 2n(1rr) = N_r + O(R), hence n(1rr) = N_s + O(R).
* Impossible types: (11s, 1), (1ss, 1) and (rss, r) give O(R). ∎

**Theorem B.** Define the bundle densities:
* B₇₈ = (D_{11s} + 2D_{1rs} + D_{rss} + D_{1rr} + ⅓D_{rrr} + ⅔D_{111}) / (A_{11s} + 2A_{1rs} + A_{rss} + A_{1rr} + ⅓A_{rrr} + ⅔A_{111}),
* B₁₂₃ = (2D_{11r} + D_{1rr} + 2D_{1rs} + 3D_{rrs}) / (2A_{11r} + A_{1rr} + 2A_{1rs} + 3A_{rrs}).

Then every triangulated packing by the discs {1, r, s} of case 78 (resp. 123) has δ⁺(P) ≤ B₇₈ (resp. B₁₂₃).

*Proof.* Let B be the bundle density and E_t = D_t − B·A_t. By the definition of B, the bundle combination of the E_t
is 0. The types 111, rrr and sss have density π/√12 = 0.90690 < B, so E_t < 0 for them. By Lemma 3,
|B(c,R) ∩ ∪P| ≤ Σ_{f∈F_R} D_f = B·Σ_{f∈F_R} A_f + Σ_t n(t)E_t. Substitute Lemma 6.

*Case 78:*

Σ_t n(t)E_t = N_s·[E_{11s} + 2E_{1rs} + E_{rss} + E_{1rr} + ⅓E_{rrr} + ⅔E_{111}]
  + (n(rrr) − N_s/3)E_{rrr} + (n(111) − 2N_s/3)E_{111} + n(sss)E_{sss} + O(R).

The bracket is 0. The next three terms are ≤ O(R), because each is a quantity ≥ −O(R) times a negative number. So
Σ_t n(t)E_t ≤ O(R).

*Case 123:*

Σ_t n(t)E_t = N_s·[2E_{11r} + E_{1rr} + 2E_{1rs} + 3E_{rrs}] + (n(111)E_{111} + n(rrr)E_{rrr} + n(sss)E_{sss}) + O(R) ≤ O(R).

The faces in F_R have disjoint interiors and lie in B(c, R+2), so Σ_{f∈F_R} A_f ≤ π(R+2)². Hence
δ_R(P,c) ≤ B(R+2)²/R² + O(1/R). The O(·) constants do not depend on c, so δ⁺(P) ≤ B. ∎

*Boundary effects vanish.* All error terms come from the at most (8R+8)/s² boundary vertices (Lemma 5), each changing
any count by at most 8. They contribute O(R) against an area of order R². This is the only place the infinite
(non-periodic) structure enters. No periodicity is assumed.

### 5.3 Exact values of the bounds

All six special coronas close exactly (Lemma 4). The bundle is therefore the face set of N special discs of each
radius class (case 78: one each of 1, r, s; case 123: one 1, two r, one s), each with total angle 2π. So the numerator
of B equals π times the sum of the squared radii:

* **Case 78:** B₇₈ = π(1 + r² + s²) / (√(s(2+s)) + 2√(rs(1+r+s)) + s√(r(r+2s)) + r√(1+2r) + (r² + 2)/√3).
  Here B₇₈/π = β₇₈ has minimal polynomial **6656X⁴ + 1471488X³ + 81951072X² + 807807744X − 240959673**, with root
  β₇₈ ∈ [4384911373593443446/15134569825042800539, 1134593445007337499623/3916061752104983093226]. So
  **B₇₈ = 0.910207922469612302221096499463…** The ternary triangulated packing of case 78 has density
  0.9099307703 < B₇₈, so this bound is not attained. The supremum over triangulated packings lies in
  [0.9099307703, 0.9102079225].
* **Case 123:** B₁₂₃ = π(1 + 2r² + s²) / (2A_{11r} + A_{1rr} + 2A_{1rs} + 3A_{rrs}). Here β₁₂₃ = B₁₂₃/π has degree 11,
  and its minimal polynomial is **identical** to the csv "minpoly density" of the ternary packing, which is
  1048576X¹¹ − 356364288X¹⁰ − … + 2838263888. So **B₁₂₃ = δ_T(123) = 0.909454863703801757004379085137…** is attained by
  the case's ternary triangulated packing. A by-product: in case 123 the ternary packing is densest among triangulated packings.

**Cross-checks of these values:**
* Method A (python-flint tower + resultant + factor) and Method B (PARI `charpoly` + `factor`) give identical minimal
  polynomials.
* The sector form (with arccos) and the closed form agree in arb.
* An LP over corona count vectors (`tri_bound_exact.py`, scipy/HiGHS, search only) gives the same optimum, 0.9102079225
  and 0.9094548637.
* The LP's dual gives a second, purely mechanical proof of Theorem B at rational levels λ. Its conditions are:
  * (T) D_t − λA_t + Σ_{x∈t} k_x(t)·y_{x,t} < 0 for all ten face types, checked in arb and in mpmath.iv;
  * (C) Σ_t c(t)·y_{x,t} ≥ 0 for every admissible corona, checked in exact Fractions;
  * (T) and (C) imply δ⁺ ≤ λ by the same boundary argument.
* Certified levels: λ = 1821/2000 = 0.9105 and λ = 227551981/250000000 = 0.910207924 (case 78);
  λ = 91/100 and λ = 454727433/500000000 = 0.909454866 (case 123). The y vectors are in `results_bound.json`.

## 6. Comparison (Theorem C)

**Exact rational comparison** (`closure_bound_A.py`). The isolating intervals give:
* Case 78: α ≥ 147110377463746682/506984478035574629 = 0.290167418998228… > 0.289728180204887… ≥ β₇₈ (upper end of
  β's interval).
* Case 123: α ≥ 0.290094211940434… > 0.289488474154852… ≥ β₁₂₃.

**Independent comparison** (`final_compare.py`). Flint root enclosures give disjoint balls:
* Case 78: π(α − β) ∈ [0.001379909366 ± 3.4·10⁻¹³].
* Case 123: π(α − β) ∈ [0.001902981377 ± 1.9·10⁻¹³].

So δ(P₇₈) − B₇₈ > 1.37·10⁻³ and δ(P₁₂₃) − B₁₂₃ > 1.90·10⁻³.

**All three sizes.** In an N×N block of cells of P, replace one unit disc by the concentric disc of radius r. This is
still a packing and uses 1, r and s. Its density is πα − π(1 − r²)/(N²|det|). This exceeds B for N = 9 (case 78:
0.9102352 > 0.9102079) and N = 8 (case 123: 0.9096654 > 0.9094549). Both inequalities were checked in arb. The
conclusion therefore also holds under the stricter reading "a packing by these discs uses all three sizes".

## 7. Main theorem

**Theorem.** Let (r, s) be the radii of case 78 (resp. 123) of FHS21 (§3).
1. There is a periodic packing by discs of radii 1 and s (§4) of density πα, where α is algebraic of degree 16
   (resp. 88): δ = 0.91158783183594559090… (resp. 0.91135784508098715276…).
2. Every triangulated packing by discs with radii in {1, r, s} has upper density at most πβ, where β is algebraic of
   degree 4 (resp. 11): πβ = 0.91020792246961230222… (resp. 0.90945486370380175700…, which equals the density of the
   ternary triangulated packing of case 123).
3. πα > πβ. The same holds for a periodic packing that uses all three sizes.

Consequently, for these two triplets the density of packings by the discs {1, r, s} is **not** maximized on a
triangulated packing. Since both triplets allow a triangulated saturated packing (see G3 below), Connelly's
conjecture (S1, Conjecture 3) fails for case 78 and for case 123.

**Novelty class (§10 of the programme brief):** *new result*, namely the refutation of two cases of a published
conjecture that the latest sources list as open (Pchelina's thesis, 2023, Sec. 5.1; the 2026 survey). It updates
their status table but does not correct a published claim, because the sources do not claim that these cases hold.
The conjecture was already known to be false in 45 other ternary cases, so this adds two cases and does not change
the general picture.

## 8. Gaps, dependencies and caveats

* **G1 (definition; reading, not a gap in the argument).** We read "triangulation" as "every face of the straight-line
  contact graph is a triangle" for packings of the whole plane, so there are no rattlers and the graph is locally
  finite. If the intended definition were weaker (for example, allowing rattlers inside triangular faces), Lemma 3 and
  the fan property would need an extra argument: the sector covering, and the bound |X ∩ ∪P| ≤ Σ D_f, would have to
  account for rattler discs. We have not treated that variant.
* **G2 (computer-assisted steps).** Three steps rest on computation:
  * the exhaustive corona enumeration (Lemma 4);
  * the finite non-overlap check and the algebraic tangency identities (Lemma A1);
  * the minimal polynomials and isolating intervals.

  Each was done twice with independent code: arb and mpmath.iv; python-flint towers and PARI/GP. Both were written by
  AI agents of one model family, so the agreement is correlated evidence, not independent confirmation. No human has
  re-run the code. A referee can check Lemma A1 by hand-sized arithmetic, using the 30-digit table and the stated
  margins (smallest non-contact g > 7·10⁻⁴). The enumeration in Lemma 4 is the step that most needs an independent
  human re-run.
* **G3 (hypothesis of the conjecture, taken from the literature).**
  * That cases 78 and 123 *allow a triangulated saturated packing* is taken from FHS21 and the thesis (both are among
    the 149 saturated cases). The ternary periodic packings are those recorded in `cases.csv`. We did not rebuild them
    geometrically. For case 123 our exact bound B₁₂₃ coincides with the csv density, which is consistent with them.
  * Saturation is straightforward in any case: a free disc of radius ρ in a triangulated packing lies in one curvilinear
    triangular hole. By Descartes' theorem its radius is at most 1/(3 + 2√3) = 0.1547 < s, so no disc of the set can
    be added.
* **G4 (data identification).** The case numbers and radii come from the authors' `cases.csv` (commit 9c0e7249). The
  red team checked that all 328 csv coronas of the 164 cases close (`red_team/`).
* **G5 (novelty).** The journal version (Computational Geometry 115, 2023, 102032) has been read only at metadata
  level. Rediscovery risk: the original authors may know this privately.
* No step of Theorem B assumes periodicity. The boundary control (Lemma 5) is written out above.

## 9. Reproduction

From the folder `verification/exact_algebraic/` (the data are fetched by `work/A1_binary_flow_competitors/fetch_data.sh`):

```
python3 tower_exact.py        # Method A: competitor packings, contacts, alpha minpolys      (~10 s)
gp -q pari_check.gp           # Method B: same in PARI/GP absolute number fields              (~8 min, 2 threads)
python3 tri_bound_exact.py    # corona enumeration (arb + iv), LP, rational dual certificates (~2 s)
python3 closure_bound_A.py    # r in Q(s), exact corona closure, beta minpolys, exact comparison (~5 s)
gp -q closure_bound_B.gp      # PARI re-check of closure and beta                               (~1 s)
python3 final_compare.py      # independent root identification, comparison, all-three-sizes variant
python3 controls_exact.py     # 10 negative controls on the exact machinery (all must be REJECTED)
```

Negative and positive controls:
* `controls_exact.py` runs 10 controls, and all 10 are rejected: a wrong minimal polynomial, an s-disc relabelled as
  a unit disc, a lattice shrunk by 10⁻⁶, a false tangency claim, and a fake α below β.
* `tri_bound_exact.py` runs 8 controls, and all 8 are rejected: λ set 10⁻⁶ below the LP optimum, corrupted dual
  vectors, and λ = 0.8.
* A positive control in `tri_bound_exact.py` sets s := r₂, the b2 ratio. The method then finds b2's coronas,
  reproduces δ(b2) = 0.9116274775, and refuses to certify 0.9115.

`run_all.sh` runs all of them. The outputs are the `*_output.txt` files and the `results_*.json` files.
