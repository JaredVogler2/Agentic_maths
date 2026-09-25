# P02 SG3: parametric families behind seeds 1 and 2

Written 2026-09-25 on branch `claude/optimistic-babbage-asvdof` (workflow step SG3). Code: `src/p02/families.py`.
Tests: `tests/p02/test_families.py` (17 tests, about 10 s; `P02_SLOW=1` adds the 3-minute divisibility
certificate of §4.3). Data and certificates: `results/P02/families/`. Conventions follow
`research/P02_FROZEN_STATEMENT.md` and `research/P02_STRUCTURE.md` (whose notation R3/R4/R5, d±, e±, k, dimV and
δ is used throughout). Labels: `PROOF_DRAFT` (derivation with a symbolic or exact computer check, not refereed),
`VERIFIED_FINITE_RESULT` (exact finite computation), `EXPERIMENTAL_SIGNAL` (heuristic or incomplete search),
`CANDIDATE_CONSTRUCTION`. Nothing here is `SOLVED`. **No septuple was found, and no new almost-septuple.**

```
python3 -m src.p02.families                          # seeds in the new coordinates (instant)
python3 -m src.p02.families --symbolic --seed1-checks # sympy proofs of §2-3, PARI checks of §4 (~7 s)
python3 -m src.p02.families --seed1-certificate 5100  # + the divisibility certificate of §4.3 (~3 min)
python3 -m src.p02.families --seed1-points 1000       # rational points of the seed-1 curve (~4 min)
python3 -m src.p02.families --p4-census 45 100000 --checkpoint C.json   # the P4 census of §3.4 (resumable)
python3 -m src.p02.families --verify                  # certificates + both verifiers
python3 tests/p02/test_families.py -v
```

## 0. Summary

The task asked for explicit one- or two-parameter families of quintuples with two sextuple extensions, starting
with the mechanisms behind seed 2 (type A) and seed 1 (type B), and for the septuple condition on each family.
What was found:

1. **Seeds 1 and 2 have the same six-element core** (`PROOF_DRAFT`, exact check). Both contain a *P4 sextuple*:
   a Diophantine pair {p, q}, four consecutive regular partners v₋₁, v₀, v₁, v₂ of it ("a walk around the pair"),
   and the regular quintuple {q, v₋₁, v₀, v₁, v₂}. Seed 1 is P4 + y with two R4 relations; seed 2 is P4 + y with
   one R5 relation and one accidental square. Type A (seed 2) and type B (seed 1) are two ways of adding a
   seventh element to the same surface.
2. **Walk coordinates** (`PROOF_DRAFT`). The regular quadruples {p, q, u, v} are exactly the steps of a linear map
   M = [[ρ, p], [q, ρ]] (ρ² = pq + 1) acting on the conic q α² − p β² = q − p. This linearises the three R4
   relations of the core.
3. **The P4 surface is explicit** (`PROOF_DRAFT`, sympy). Writing S = v₀ + v₁, the R5 relation becomes an octic in S
   that factors; the component through the seeds is a quadratic in S whose discriminant is a conic in p. The
   resulting surface is **rational**, with coordinates (ρ, u), and the P4 sextuples are exactly the rational points
   (ρ, u) at which two explicit polynomials h₁(ρ, u) and h₂(ρ, u) = h₁(−ρ, −u) are both squares. Each w² = hᵢ is an
   elliptic K3 surface over the ρ-line, so the P4 sextuples are the rational points of a fibre product of two K3
   surfaces, fibred over the ρ-line in curves of genus 5.
4. **Census of P4 sextuples** (`VERIFIED_FINITE_RESULT` for the searched box). The fibration gives an efficient
   search: 26 P4 sextuples up to sign, among them seeds 1 and 2, all accepted by both verifiers. The only
   almost-septuples obtained from them by regular extensions are seeds 1 and 2 themselves.
5. **Seed 1 is sporadic** (`PROOF_DRAFT`). The seed-1 relation curve C₁ (a curve, since dimV = 1) maps onto an explicit
   irreducible plane curve g(ρ, p) = 0 of bidegree (24, 10). Its discriminant has 49 simple roots, so Riemann–Hurwitz
   gives **geometric genus ≥ 16**. Hence (Faltings) there are only finitely many seed-1-type almost-septuples on this
   component, and **no one-parameter family of seed-1 type exists**. The other components of the same resultant have
   genus ≥ 16 and (mod p) ≥ 20. A complete search of the ρ-box |num|, den ≤ 1000 finds only seed 1 and
   nine degenerate points.
6. **Seed 2**: its almost-septuples are the rational points of a double cover Y′ of the P4 surface. Y′ is fibred over
   the ρ-line in curves of genus ≥ 9 (`PROOF_DRAFT`), so it has no family along that fibration. No other curve of low
   genus was found on it (`EXPERIMENTAL_SIGNAL`: searches in §6).
7. **Rational curves on the P4 surface**: every rational curve found (odd sections of the K3 fibration, lines,
   conics in (ρ, u)) is a degenerate locus (a zero or repeated element). No non-degenerate family of P4 sextuples was
   found (`EXPERIMENTAL_SIGNAL`).
8. **DKP a/b** (self-squaring surfaces): reduced to one equation on the twin-d 3-fold (§7). Their geometry, and hence
   the existence of families, is **open**.

So, for the two mechanisms the task singled out, no parametric family exists (seed 1, proved modulo the stated
computations) or none was found (seed 2), and the septuple condition cannot become a single curve through either
seed. The septuple question for seed-1 type is a question about the finitely many rational points of a curve of
genus ≥ 16. The heuristic count of `research/P02_STRUCTURE.md` §5 already predicted this: seeds 1 and 2 have δ_Q = 0.
The mechanisms with δ_Q = 1 (DKP a/b and seed 3) remain the candidates for SG3.

## 1. Walk coordinates (`PROOF_DRAFT`; `families.walk`, `p4_symbolic_checks()["walk_step"]`)

Fix a Diophantine pair {p, q} with pq + 1 = ρ². The rationals u with pu + 1 = α² and qu + 1 = β² are the points of
the conic

  C_{pq}: q α² − p β² = q − p,  u = (α² − 1)/p,

which has the rational point (1, 1) (u = 0). The matrix M = [[ρ, p], [q, ρ]] has determinant ρ² − pq = 1 and preserves
the quadratic form q α² − p β². Since d₊(p, q, u) = p + q + u + 2pqu + 2ραβ (regular.triple_ext), expanding with the
conic relation gives

  p·d₊ + 1 = (ρα + pβ)²,  q·d₊ + 1 = (qα + ρβ)²,

so d₊ is the u-value of M(α, β) and d₋ that of M⁻¹(α, β). Hence the regular quadruples {p, q, u, v} are the edges of
the M-orbits on C_{pq}. Along an orbit v_n = u(Mⁿ(α₀, β₀)):
* consecutive elements satisfy v_n v_{n+1} + 1 = (ρ v_n + α_n β_n)²;
* v_{n−1} + v_{n+1} = 2(p + q) + (4ρ² − 2) v_n, a linear recurrence;
* the "twin-d" square v_{n−1} v_{n+1} + 1 is (v_n − p − q)² − 4pq − 3, which is generally not a square.

The tests check all of this on 25 random walks. The eigenvector coordinate ζ of M (norm 1 in Q(√(pq))) gives the
closed form v = [(q−p)(ζ + ζ⁻¹) − 2(p+q)]/(4pq), with M acting as ζ ↦ (ρ + √(pq))² ζ. This is the classical
Chebyshev description of regular chains, and is not used below.

On the three degenerate fibres ρ ∈ {0, ±1/2}, M has finite order up to sign (pq = −1: period 2; pq = −3/4: period 3,
so v₂ = v₋₁), and ρ = ±1 means pq = 0. These fibres are excluded throughout; the test `test_period_three_at_rho_half`
checks the period-3 collapse.

## 2. The common core of seeds 1 and 2 (`PROOF_DRAFT`, exact)

**P4 sextuple.** K = {p, q, v₋₁, v₀, v₁, v₂} with {p, q} a pair, (v₋₁, v₀, v₁, v₂) consecutive on an M-orbit (three R4
relations), and R5{q, v₋₁, v₀, v₁, v₂}. This is the "P4 pattern" sextuple of `P02_STRUCTURE.md` §3.1 (type
`#cbba2b27`: R5 P, and w = d(h, ·, ·) for three pairs forming a path), with h = q, w = p.

| seed | {p, q} | walk (v₋₁, v₀, v₁, v₂) | seventh element | relations of y |
|---|---|---|---|---|
| seed 1 | {a5, x} = {95/112, 196/45} | (a3, a1, a2, a4) | y = 38269/6480 | R4{v₀,v₁,v₂,y}, R4{v₁,v₋₁,p,y} (y = d(a1,a2,a4) = d(a2,a3,a5)) |
| seed 2 | {a2, a3} = {480/91, 441/260} | (a5, a1, x, a4) | y = 43953/39605 | R5{v₀,p,q,v₂,y} (y = e(a1,a2,a3,a4)); y·v₋₁ + 1 accidental |

In seed 1 the missing pair is (q, y) = (x, y); in seed 2 it is (v₁, y) = (x, y). So the two seeds are the same
sextuple type with the seventh element attached in two different ways. The R5 of the core has hub q: R5{p, walk}
fails at both seeds (tested).

**Square classes on the core.** Let γ = [p v₀] = [q v₀] (the class of v₀ over the pair; every walk element has the
same class). The ten split identities of R5{q, v₋₁, v₀, v₁, v₂} force [v₋₁v₁] = [v₀v₂] = γ and [v₋₁v₂] = 1. So the only
free class of a P4 sextuple is γ, in agreement with k = 1 (`P02_STRUCTURE.md`). For seed 1 the triangle identity of
R4{v₀, v₁, v₂, y} forces γ = 1; for seed 2 the R5 through y does. This is why seed 1 has k = 0 and seed 2 has only the
accidental class [y v₋₁].

## 3. The P4 surface

### 3.1 Reduction to a rational surface (`PROOF_DRAFT`; `p4_symbolic_checks()`, all six identities)

Put S = v₀ + v₁ and P = v₀v₁. The R4 relation {p, q, v₀, v₁} (pairing {pq | v₀v₁}) gives
P = (S − p − q)²/(4ρ²) − 1, and the recurrence gives v₋₁ + v₂ and v₋₁v₂ as polynomials in S. Substituting into
F₅(q, v₋₁, v₀, v₁, v₂), in Dujella's form with {a, b, c} = {q, v₀, v₁}, yields an octic in S over Q(p, ρ), which
factors as

  f(S; p, ρ) · f(S; p, −ρ) · g₄(S; p, ρ)

with

  f = p²(ρ²−1) S² + [−4pρ⁶ − 8p²ρ⁵ + (6p − 4p³)ρ⁴ + 12p²ρ³ + 2p³ρ² − 4p²ρ + 2p³ − 2p] S
      + 4ρ⁸ − (8p² + 11)ρ⁶ − 4pρ⁵ + (4p⁴ + 2p² + 9)ρ⁴ + (8p − 12p³)ρ³ + (4p² − 3p⁴ − 1)ρ² + (4p³ − 4p)ρ − (p² − 1)².

(`families.p4_coeffs`.) At the level of θ = α₀/β₀ the same relation is a polynomial of degrees (16, 32, 24) in
(θ, ρ, p) that factors over Q into two components B, B′ = B(ρ → −ρ) of degrees (4, 9, 6) and two components A, A′ of
degrees (4, 7, 6) (Singular 4.3.2 `factorize`; the exact division by B is re-checked in `seed1_curve_checks`). The
seeds lie on B (seed 1) and on B′ (seed 2), and B, B′ map onto f(S; p, ±ρ) = 0 under θ ↦ S. The components A, A′ map to
g₄. They also carry non-degenerate P4 configurations (numerically checked), but they are not analysed here; §3–§6
concern the B-type only.

The discriminant of f in S is

  16 p² ρ² (ρ² + pρ − 1)² · (ρ² − 1) · [(ρ² − 1)p² + 2ρ³p + ρ²(ρ² − 1)].

Its non-square part (ρ² − 1)[(ρ² − 1)p² + 2ρ³p + ρ²(ρ² − 1)] is quadratic in p. Completing the square gives the conic
w² − X² = ρ²(1 − 2ρ²) with X = (ρ² − 1)p + ρ³. Parametrising it by u = w − X,

  **p = (2ρ⁴ + 2uρ³ − ρ² + u²) / (2u(1 − ρ²))**,  S = p4_S(ρ, u)  (explicit, `families.p4_S`),

so the S-level surface is rational with coordinates (ρ, u).

### 3.2 The two square conditions (`PROOF_DRAFT`; sympy identities `D2` and `gamma`)

From (ρ, u) one gets p, q = (ρ² − 1)/p, S and P. The sextuple is rational and Diophantine iff two squares hold:
* v₀ − v₁ = √D₂ with D₂ = S² − 4P, and D₂ = h₁h₂ / (4u²(ρ²−1)²(ρ+u)²(2ρ³−ρ+u)²);
* the class γ = [pv₀ + 1]. With a = pS/2 + 1 and the explicit c = ρ²(4ρ⁷ − 4ρ⁵ + 10uρ⁴ + (4u²+1)ρ³ − 9uρ² − u²ρ + u³ + 2u)
  / (2u²(ρ²−1)²), one has (pv₀+1)(pv₁+1) = c², 2(a + c) = h₂/(4u²(ρ²−1)²) and 2(a − c) = h₁/(4u²(ρ²−1)²). Since
  pv₀ + 1 = a + (p/2)√D₂, this gives (a + c + (p/2)√D₂)² = 2(a+c)(pv₀ + 1), so γ = [h₂].

Here

  h₁(ρ, u) = u⁴ + (8ρ³ − 4ρ²)u³ + (16ρ⁶ − 16ρ⁵ + 12ρ⁴ + 4ρ³ − 14ρ² + 4)u² + (48ρ⁷ − 40ρ⁶ − 40ρ⁵ + 36ρ⁴ + 8ρ³ − 8ρ²)u
           + 16ρ¹⁰ − 16ρ⁹ − 12ρ⁸ + 16ρ⁷ − 4ρ⁵ + ρ⁴,
  h₂(ρ, u) = h₁(−ρ, −u).

**Theorem (`PROOF_DRAFT`).** Apart from the degenerate loci (a zero or repeated element; the fibres ρ ∈ {0, ±1, ±1/2};
u = 0; ρ + u = 0; 2ρ³ − ρ + u = 0; p = 0), the B-type P4 sextuples are exactly `p4_from_ru(ρ, u)` for the rational
points with h₁(ρ, u) = □ and h₂(ρ, u) = □. The map (ρ, u) ↦ (a_i) is `families.p4_from_ru`. The seeds are at
(ρ, u) = (13/6, −676/27) (seed 1) and (−41/13, −52111/2197) (seed 2). The involution (ρ, u) ↦ (−ρ, −u) swaps h₁ and h₂
and maps a sextuple to its negative {−a_i}.

### 3.3 Geometry (`PROOF_DRAFT`; PARI, `test_k3_invariants`)

* h₁ is monic of degree 4 in u. So X₁: w² = h₁(ρ, u) is a genus-1 fibration over the ρ-line with two rational points at
  infinity. Its Weierstrass model t² = X³ + bX² + (ac − 4d)X + (c² + a²d − 4bd) (a, b, c, d the coefficients of h₁ in u)
  has c₄, c₆, Δ with valuations (4, 6, 12) at ρ = 1, hence is non-minimal there. After that twist deg c₄ = 8,
  deg c₆ = 12 and deg Δ = 20, so χ = 2: **X₁ is a K3 surface**, with singular fibres I₄ (ρ = 0), IV (ρ = −1), IV
  (ρ = −1/2), 2 × I₂ (2ρ² = 1), 4 × I₁ (12ρ⁴ − 8ρ³ − 4ρ + 3 = 0) and I₄ (ρ = ∞). Shioda–Tate bounds its geometric
  Mordell–Weil rank by 20 − 2 − 12 = 6. The fibres at the seeds have ranks 4 (ρ = 13/6) and 5 (ρ = −41/13); ellrank
  bounds agree.
* X₂: w² = h₂ is the same K3 surface pulled back by (ρ, u) ↦ (−ρ, −u).
* The P4 surface is Y = X₁ ×_{A²} X₂. For generic ρ the fibre Y_ρ is a (Z/2)²-cover of the u-line branched at the 4 + 4
  roots of h₁ and h₂, so **Y is fibred over the ρ-line in curves of genus 5** (Riemann–Hurwitz: 2g − 2 = 4·(−2) + 8·2).
  Each fibre has finitely many rational points (Faltings).
* Special fibres: disc_u h₁ = (ρ−1)¹² ρ⁴ (ρ+1)⁴ (2ρ+1)⁴ (2ρ²−1)² (12ρ⁴ − 8ρ³ − 4ρ + 3). The only rational ρ at which h₁
  or h₂ degenerates are the degenerate fibres of §1. At ρ = −1/2, h₁ = (u − 1/2)⁴ and 4w² = u(4u³ + 6u + 1) has rank 1,
  but every point there has v₂ = v₋₁ (the period-3 walk), and likewise at ρ = 1/2.

### 3.4 Census (`VERIFIED_FINITE_RESULT` for the box; `families.p4_census`, `results/P02/families/p4_census.json`)

For every ρ = n/d with max(|n|, d) ≤ H (except the degenerate fibres), `hyperellratpoints` lists the rational points
of w² = h₁(ρ, u) with u of naive height ≤ B. Those with h₂(ρ, u) = □ are then built into sextuples and checked
exactly (Diophantine, three R4, one R5). CENSUS_LINE

Each sextuple is listed with its (ρ, u), and each appears together with its negative. Both verifiers accept all of
them under `--strict` (§9). This box is not complete for the surface: Y_ρ has genus 5, so the points of each fibre
are finite, but the search only lists u of height ≤ B on the elliptic fibre X₁,ρ.

## 4. Seed 1: a curve of genus ≥ 16 (`PROOF_DRAFT`)

### 4.1 The curve

Seed-1 type is P4 + y with y = d(v₀, v₁, v₂) = d(v₁, v₋₁, p) (six relations, dimV = 1, k = 0). In the coordinates
(θ, ρ, p) of the B-component, y is a common root of the two quadratics F₄(v₀, v₁, v₂, Y) and F₄(v₁, v₋₁, p, Y). Their
resultant in Y factors over Q as a constant times p²·Q₂² times one irreducible factor Rm of degrees (16, 32, 28) in
(θ, ρ, p). The factors are stored in `results/P02/families/`: `p4_component_B.txt` is B and
`seed1_resultant_factor_Rm.txt` is Rm. Both divisibilities are re-checked exactly by `seed1_curve_checks()`.

C₁ is therefore a component of {B = 0, Rm = 0}. Eliminating θ (Singular, modulo the primes 1000003, 1000033, 1000037 and
999983; about 6 minutes each) gives Res_θ(B, Rm) of degrees (180, 156) in (ρ, p). Modulo 1000003 it factors as two
curves of bidegree (24, 10), two of bidegree (32, 14), and small factors. Exactly one factor vanishes at seed 1. It was
lifted to Q by the Chinese remainder theorem and rational reconstruction from three primes, and it agrees exactly with
the reduction modulo the fourth. The result is

  **g(ρ, p) = (4096p − 2048)ρ²⁴ + … ,  bidegree (24, 10), total degree 25, 227 monomials, coefficients ≤ 6 digits**

(`results/P02/families/seed1_curve_g.txt`). It is irreducible over Q (PARI). The other (24, 10) factor is
g(−ρ, −p), the negation image.

### 4.2 Genus bound

disc_p g factors over Q as (ρ−1)⁴⁷ ρ¹³ (ρ+1)⁵⁸ (2ρ−1)⁴ (2ρ+1)³⁰ (ρ²+2ρ−1) (4ρ²+ρ−1)² (16ρ²−4ρ−5)² (4ρ³−7ρ−5)⁴
(16ρ³−24ρ²−3ρ+7)² (a degree-7 factor)² · **P₄₉(ρ)** · (a degree-56 factor)². The degree-49 factor P₄₉ is
irreducible, coprime to the leading coefficient lc_p g = (ρ−1)⁵ρ(2ρ+1)⁷(ρ²+2ρ−1), and occurs to the first power.
The factor ρ² + 2ρ − 1 also occurs once, but it divides lc_p g, so it is not counted. At a simple root of the
discriminant that is not a root of lc_p, the fibre of the degree-10 projection (ρ, p) ↦ ρ contains exactly one special
point, a smooth point with ramification index 2. So the projection has at least 49 simple branch points, and
Riemann–Hurwitz for the normalisation gives 2g − 2 ≥ −2·10 + 49, i.e. **g ≥ 16**. The projection to p (degree 24;
70 simple branch points coprime to lc_ρ g = 2p − 1) gives g ≥ 12 independently. `seed1_curve_checks()` recomputes the
first bound.

C₁ maps dominantly onto {g = 0}: its image is an irreducible curve through (13/6, 95/112) inside {Res = 0}, and no
other factor of Res vanishes there. So **genus(C₁) ≥ 16**. Since the relation variety is smooth of dimension 1 at seed 1
(Jacobian rank 6, `P02_STRUCTURE.md`), C₁ is the only component through seed 1, and C₁(Q) is finite (Faltings).

**Consequence.** No one-parameter family of seed-1-type almost-septuples through seed 1 exists. The septuple
condition x·y + 1 = q·y + 1 = □ is a condition on the finitely many points of C₁(Q).

The other components of the same elimination satisfy the same kind of bound. The negation image has genus ≥ 16. For
the two (32, 14) components, the reduction mod 1000003 has 66 simple branch points; if these reductions are
absolutely irreducible, their genus is ≥ 20. These components do not pass through a known point. The components of the
seed-1 relations on the A-type P4 surface are not treated here.

### 4.3 What is proved and what is computed

* B and Rm are exact factorisations over Q (Singular), and their exact divisibility is re-checked in PARI.
* g was reconstructed from modular data, so its correctness needs a certificate. **g divides Res_θ(B, Rm) in Q[ρ, p]**,
  proved by specialisation: g(x, ·) divides Res(x, ·) exactly for 5106 distinct rational x with lc_p g(x) ≠ 0. The
  pseudo-remainder of Res by g has coefficients of ρ-degree ≤ 272 + 199·24 = 5048, using the Sylvester bounds
  deg_ρ Res ≤ 16·9 + 4·32 and deg_p Res ≤ 16·6 + 4·28 = 208. So the pseudo-remainder vanishes identically.
  `seed1_curve_checks(n_certificate=5100)` and the slow test `test_divisibility_certificate` repeat this.
* The genus bound depends only on g (exact) and on the factorisation of its discriminant over Q (exact, PARI 2.15.4).
* What would make it a proof: a referee check of the component bookkeeping (that the seed lies on no other factor, and
  the birationality of the coordinates), and an independent recomputation of the factorisations.

### 4.4 Rational points of C₁ (`VERIFIED_FINITE_RESULT`; `seed1_curve_points`, `results/P02/families/seed1_curve_points.json`)

For every ρ = n/d with |n|, d ≤ 1000, all rational roots p of g(ρ, p) are computed (PARI `nfroots`, 249 s). There
are exactly 10 rational points in this box. Besides seed 1, every point is degenerate: (0,0), (±1,0), (1/4,0), (±1/2,0), (3/4, 7/4), (1/2, 3/4) and (−3/2, −5/4). The last three give
configurations with a zero or repeated element.

## 5. Seed 2 (type A) on the P4 surface

Seed-2 type is P4 + y with y = e±(v₀, p, q, v₂). The quadruple {v₀, p, q, v₂} is Diophantine on Y, since
[v₀v₂] = γ = 1 there. y is then automatically compatible with v₀, p, q and v₂:
* the 7-set is an almost-septuple (missing pair (y, v₁)) iff **h₃ := y·v₋₁ + 1 = □**;
* it is a septuple iff moreover **h₄ := y·v₁ + 1 = □**.

The mirror construction y′ = e±(v₁, p, q, v₋₁) needs y′·v₂ + 1 = □ (`families.seed2_extensions`). h₃ and h₄ are
rational functions on Y (every square root involved is a rational function on Y, through §3.2). So the seed-2-type
almost-septuples are the rational points of a double cover Y′ → Y. Over each ρ it is a double cover of the genus-5
curve Y_ρ, so of genus ≥ 2·5 − 1 = 9: **Y′ has no family along the ρ-fibration** (`PROOF_DRAFT`). Other curves on Y′
would have to come from rational or elliptic curves on Y, and none was found (§6). On the census of §3.4,
`closure_extensions` tests every regular extension (pair, triple and quadruple) of every sub-tuple. It finds exactly
the seed-1 and seed-2 seventh elements (and their negatives), and no septuple (`test_census_closure`).

## 6. Searching for curves on the P4 surface (`EXPERIMENTAL_SIGNAL`)

* **Lines and conics in (ρ, u)** through the census points: none contains three points except the trivial
  centrally symmetric conics forced by the ± pairing.
* **Sections of X₁.** Multiples nP∞ of the point at infinity give sections u = U_n(ρ). On them h₂ has squarefree part
  of degree 22, 58, 114, … (n = 2, 3, 4, …), so these give curves of genus ≥ 10 on Y.
* **Odd sections.** If u(−ρ) = −u(ρ) and h₁(ρ, u(ρ)) is a square, then h₂(ρ, u(ρ)) = h₁(−ρ, u(−ρ)) is automatically a
  square, so an odd section of X₁ is a rational curve on Y. All odd sections of the forms aρ⁵ + bρ³ + cρ + e/ρ,
  (aρ³ + bρ)/(cρ² + e) and aρ³ + bρ + c/ρ + e/ρ³ (a, b, c, e of height ≤ 3) were enumerated: −ρ, −ρ³, −2ρ³ + ρ,
  −4ρ³ + 3ρ, (1 − 2ρ²)/ρ and −4ρ³ + 4ρ − 1/ρ. **Every one is degenerate**: p = 0 on −ρ and −2ρ³ + ρ, and a repeated or
  zero element on the others.
* **Common points.** No two census sextuples share four or more elements.

The surface Y has many small rational points but, as far as these searches go, no rational or elliptic curve of
non-degenerate P4 sextuples.

## 7. The DKP a/b surfaces (status: open)

In walk coordinates, DKP a is a twin-d quintuple W = {p, q, v₋₁, v₀, v₁} (pair {e3, x}, walk (b2, b1, b3)), plus
b₄ = e(q, v₋₁, v₀, v₁) and y = e(p, v₋₁, v₀, v₁), plus one equation F₄(v₋₁, b₄, p, y) = 0. DKP b is the same shape with
pair {b1, y}, walk (b3, b4, e2), b₂ = e(y, walk), and x the common root of R5{b1, b2, b3, e2, x} and R4{b2, b4, e2, x}.
Both are k = 0 surfaces: every rational point is an almost-septuple.

The obstacle is the parametrisation of W. Over a fixed pair its fibre is a genus-3 curve (a (Z/2)³ cover of the
θ²-line branched at 0, ∞, p/q and the two roots of the twin-d quadric). Over a fixed (v₀, p) it is a genus-1 curve.
The extra equation is not symmetric under the walk reversal, so the S-trick of §3.1 does not apply. An exact symbolic
elimination in (θ, ρ, p) (with the product β₀·w of the two square roots as one quadratic irrationality) was attempted
in PARI and abandoned after 15 minutes. The previous run's scan (`dkp_scan`, fixing b1 and ρ) searched a
zero-dimensional slice, so its null result is expected. Recommended next step: compute the slices ρ = const or
p = const modulo primes, bound their genera by the discriminant method of §4.2, and look for a genus-0 or genus-1
fibration.

## 8. Obstructions and answers to the task

| mechanism | variety | result | label |
|---|---|---|---|
| walk + R5 (P4 core) | surface Y = X₁ ×_{A²} X₂, rational S-level model | explicit; 26 sextuples ± in the census box | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` |
| seed 1 (P4 + two R4) | curve C₁, genus ≥ 16 | finitely many; no family; only seed 1 up to ρ-height 1000 | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` |
| seed 2 (P4 + R5 + square) | double cover Y′ of Y, ρ-fibres of genus ≥ 9 | no family along the fibration; none found otherwise | `PROOF_DRAFT` / `EXPERIMENTAL_SIGNAL` |
| order-3 (DKMS) | — | the natural type-A extension collapses (x = y or y = v; frozen statement §4) | `PROOF_DRAFT` (known) |
| DKP a/b (self-squaring) | surfaces V_a, V_b | open | — |

* **"Construct Q(t) with x(t), y(t)"**: not possible for seed-1 type (finiteness), and not achieved for seed-2 type.
* **"Show that the family passes through a known seed (or explain why not)"**: the seed-1 relation curve through seed 1
  has genus ≥ 16; seed 2 lies on the P4 surface Y, whose fibration through seed 2 has genus-5 fibres, and on the double
  cover Y′, whose fibres have genus ≥ 9.
* **Septuple condition**: for seed-1 type it is a question about the finite set C₁(Q). For seed-2 type it is the fourth
  square h₄ on Y′, i.e. a (Z/2)⁴ cover of the (ρ, u)-plane given by h₁, h₂, h₃, h₄.

## 9. Verification record

* `python3 -m src.p02.families --verify` writes `results/P02/families/certs_6.jsonl` (the census sextuples) and
  `certs_7.jsonl` (seeds 1 and 2 rebuilt from their (ρ, u)). It runs `verifiers/p02_verify.py` and `verifiers/p02_verify.c`
  (gcc -O2 -std=c99, -lgmp) in `--stream --strict` mode. VERIFY_LINE Their outputs are stored next to the
  certificates (`verify_{6,7}_{python,c}.out`).
* `python3 tests/p02/test_families.py`: TEST_LINE
* Tools: PARI 2.15.4 (cypari2), sympy 1.14.0, Python 3.11, Singular 4.3.2 (Ubuntu package `singular`,
  1:4.3.2-p10+ds-1.1build1, installed by apt during the interrupted first run of this step; recorded here), gcc 13.3,
  GMP 6.
* Scratch computations (resultants, CRT, the census runs):
  `/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p02_families/`.

## 10. Caveats

* The genus bound of §4 rests on the factorisations of §4.1 (Singular) and on the certificate of §4.3. The
  component bookkeeping (which factor the seed lies on) was done modulo 1000003 and confirmed exactly over Q for g.
* The census of §3.4 is complete for its ρ-box only up to the height bound B on each elliptic fibre. It covers the
  B-type component only; the A-type P4 configurations (§3.1) were not searched.
* "No family" for seed 2 is proved only for the ρ-fibration. Other curves on Y′ are ruled out only by the searches
  of §6.
* Nothing here addresses seed 3, DKP a/b, or the unseen classes of `P02_STRUCTURE.md` §6, beyond §7.
