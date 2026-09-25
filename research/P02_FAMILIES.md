# P02 SG3: parametric families behind the known almost-septuples

Written 2026-09-25 on branch `claude/optimistic-babbage-asvdof` (workflow step SG3). This version completes the
run that a usage limit interrupted: §1–§6 are that run's results (the P4 census is now finished), §7–§10 are new,
and §11–§13 are updated. It was corrected on 2026-09-25 (about 19:00 UTC) after the independent referee report
`research/P02_FAMILIES_REFEREE.md`: one claim was refuted (the "no rational build" claim for DKP a and b) and seven
were corrected; §14 lists every item and where it was applied. Code: `src/p02/families.py`. Tests:
`tests/p02/test_families.py` (37 tests, about 60 s on an idle machine; `P02_SLOW=1` adds the 3.5-minute
divisibility certificate of §4.3 and a 10-second build search). Data and certificates:
`results/P02/families/`. Conventions follow `research/P02_FROZEN_STATEMENT.md` and `research/P02_STRUCTURE.md`,
whose notation is used throughout (R3/R4/R5 for regular triples, quadruples and quintuples; d±, e±; hub curve E_T with
the points S and R; k for the free square classes; dimV). Labels: `PROOF_DRAFT` (a derivation with a symbolic or exact
computer check, not refereed), `VERIFIED_FINITE_RESULT` (an exact finite computation), `EXPERIMENTAL_SIGNAL` (a
heuristic or an incomplete search), `CANDIDATE_CONSTRUCTION`. Nothing here is `SOLVED`.

**No septuple was found, no new almost-septuple was found, and no one-parameter family of almost-septuples was
constructed.** Nothing was saved under `results/P02/candidates/`.

```
python3 -m src.p02.families                            # seeds 1, 2 in P4 coordinates, DKP a, b in Markov coordinates
python3 -m src.p02.families --symbolic --seed1-checks   # sympy (P4, apex-root, twin-d identities) + seed-1 curve (~15 s)
python3 -m src.p02.families --chain --dkp-slices        # R-chain facts; genus bounds of DKP slices mod p (~40 s)
python3 -m src.p02.families --seed1-certificate 5100    # + the divisibility certificate of section 4.3 (~3 min)
python3 -m src.p02.families --seed1-points 1000         # rational points of the seed-1 curve (~4 min)
python3 -m src.p02.families --p4-census 60 100000 --checkpoint C.json --budget 1500     # the P4 census (resumable)
python3 -m src.p02.families --dkp-search a 19 --checkpoint A.json --budget 1500        # DKP-a surface search (resumable)
python3 -m src.p02.families --chain-search 7            # R-chain squares on small triples (~47 s)
python3 -m src.p02.families --classes                   # self-squaring classes: apexes, rational builds with <= 2 equations (~5 min)
python3 -m src.p02.families --verify                    # certificates + both verifiers
python3 tests/p02/test_families.py -v                   # P02_SLOW=1 adds the 3-minute certificate and a 10 s build search
```

## 0. Summary

The task: for the top-ranked almost-septuple mechanisms, starting with the ones behind seed 2 (type A) and seed 1
(type B), build explicit families of quintuples Q(t) with two sextuple extensions x(t), y(t), and reduce the septuple
condition x(t)y(t) + 1 = □ to an explicit curve. What was found:

1. **Seeds 1 and 2 share a six-element core** (`PROOF_DRAFT`, exact; §2). Both contain a *P4 sextuple*: a pair {p, q},
   four consecutive regular partners of it ("a walk"), and one regular quintuple. The P4 relation has B-type and
   A-type components (§3.1); the seeds lie on the B-type one. The **B-type** P4 sextuples form an explicit surface: a
   rational (ρ, u)-plane with two square conditions h₁ = □ and h₂ = □, the fibre product of two elliptic K3 surfaces
   (§3). The census of that surface is now complete to ρ-height 60: **30 B-type P4 sextuples up to sign**, all
   accepted by both verifiers (`VERIFIED_FINITE_RESULT` for the box). The A-type components also carry
   non-degenerate P4 configurations and were not searched (scope corrected; referee item F6).
2. **Seed 1 is sporadic on its own component** (`PROOF_DRAFT`; §4). The component of its relation curve through
   seed 1 has geometric genus ≥ 16, so it has finitely many rational points (Faltings): **no one-parameter family
   through seed 1** exists. Other components of the seed-1 relation variety (two of bidegree (32, 14), small factors
   of the elimination, the components over the A-type P4 surface) are not covered (scope corrected; referee item
   F12). Up to ρ-height 1000 the only non-degenerate point of the component through seed 1 is seed 1.
3. **Seed 2**: its almost-septuples on the B-type P4 surface are the rational points of a double cover of that
   surface, fibred in curves of genus ≥ 9 over the ρ-line (`PROOF_DRAFT`; §5). No family along that fibration; none
   found otherwise.
4. **Apex-root coordinates** (`PROOF_DRAFT`, sympy; §7). Write every partner x of a fixed element a as x = (X² − 1)/a.
   Then each regular relation through a factors into polynomials in the roots: a regular triple is a translation
   Y = ±X ± a, a regular quadruple is a point of the Markov-type cubic X² + Y² + Z² − 2XYZ = 1 + a², and a regular
   quintuple is a point of (X²−1)(Y²−1)(Z²−1)(W²−1) = a²(X² + Y² + Z² + W² − 2XYZW − a² − 2).
5. **The DKP surfaces are now explicit** (`PROOF_DRAFT` for the models, `VERIFIED_FINITE_RESULT` for the searches;
   §8). In apex-root coordinates a twin-d quintuple is a point (m, n, λ) of a rational 3-space plus one square root
   (the twin-d square). DKP a sits at (m, n, λ) = (481/336, 247/32, 126635/32256), and DKP b at
   (247/176, 143/72, −143491/63360). Over the (m, n)-plane the DKP-a surface V_a has components of degree 20 (four
   up to negation), and the DKP-b surface V_b components of degrees 22 and 24. Every rational point of either
   surface with nonzero, distinct values is an almost-septuple, and a septuple iff one more square holds. A complete
   search of all Markov points with 0 < m, n and max height ≤ 19 finds **no rational point with nonzero, pairwise
   distinct values on either surface** (the known points have Markov height 481 and 247, far outside the box). The
   surfaces do have degenerate rational points in the box, e.g. (m, n, λ) = (17/12, 17/7, −50/21) on V_a, where all
   five relations hold but 13/84 occurs three times (wording corrected from "no rational point"; referee item F21).
   The curves through DKP a and DKP b cut out by fixing one Markov coordinate have genus ≥ 29 to 43 (bounds modulo a
   prime, `EXPERIMENTAL_SIGNAL`).
6. **Single-hub obstruction** (lemma `PROOF_DRAFT`, consequence `EXPERIMENTAL_SIGNAL`; §9.1). On a fixed triple
   curve E_T, a fixed rational w with w·x(P) + 1 = □ for infinitely many coset points P must lie in T (Faltings, via
   a genus-2 double cover). So on one hub with one moving point, the only automatic *fixed* partners of the moving
   point are the elements of T; its automatic partners among the translates x(P + D) are those D with an even
   divisor, and these were not classified (D = ±R is the one known). With only the known translates, the largest
   automatic configurations are the DKMS sextuple (R of order 3) and the 4-cycle with 19/21 squares (R of order 4),
   and an almost-septuple family would need relations on at least two hubs, which is what the self-squaring classes
   provide. Only the fixed-partner half is proved (scope corrected; referee item F26).
7. **Other natural families tried** (§9): R-chains T ∪ {x(S + kR)} (18/21 squares for every triple; the chain-sextuple
   condition is an irreducible polynomial of degrees (10, 6, 6) in (abc, a+b+c, rst); no chain square among 153,020
   small triples); period-3 pair walks (pq = −3/4: an explicit rational two-parameter family of Diophantine
   quintuples, verified by both verifiers at 133 specialisations, whose sextuple condition has fibres of genus 7); DKMS
   sextuples plus regular extensions (15 structural candidates with 4 of 6 squares, none with 5 of 6, in 150
   sextuples).
8. **Relation classes** (§10): of the 181 self-squaring classes, 64 have a vertex that lies in every relation (so
   they are polynomial in apex roots), 20 have a rational build with one equation (the surface is a hypersurface in
   the rational 3-fold of triples), and none is rational by construction (a build with no equation). **146 more
   classes, DKP a and DKP b among them, have a rational build with two equations** (the surface is cut out by two
   equations in a rational 4-fold, with no square root adjoined), and the remaining 15 have none with at most two
   equations (each has one with three). **Refuted claim of the first version:** "DKP a and b have no rational build:
   every build needs a double cover or an elliptic step". That came from a search capped at one equation; the true
   statement is "no rational build with at most one equation" (referee item F31).

So for the two mechanisms the task named, no parametric family through the seed exists (seed 1: proof modulo the
computations of §4, for the component through seed 1 only) or none was found (seed 2). For the top-ranked DKP
mechanism the surfaces are now explicit, but they have no rational points with nonzero, distinct values of small
height and no fibration of genus ≤ 1 is known. The septuple question for each mechanism is now a question about
explicit varieties: the finite set C₁(Q) (seed 1, on its component), a double cover of V_a or V_b (DKP), and the
double cover Y′ of the B-type P4 surface (seed 2). None of them has been reduced to a curve of genus ≤ 1, which is
what the task hoped for.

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

On the degenerate fibres ρ ∈ {0, ±1/2}, M has finite order up to sign (pq = −1: period 2; pq = −3/4: period 3, so
v₂ = v₋₁), and ρ = ±1 means pq = 0. These fibres are excluded from §2–§6. §9.3 uses the period-3 fibre on purpose.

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

(`families.p4_coeffs`.) At the level of θ = α₀/β₀ the same relation is a polynomial N5 of degrees (16, 32, 24) in (θ,
ρ, p) that factors over Q into two components B, **B′ = B(−θ, −ρ, p)** of degrees (4, 9, 6) and two components A, A′
of degrees (4, 7, 6) (Singular 4.3.2 `factorize`, interrupted run; the exact division by B is re-checked in
`seed1_curve_checks`). The substitution (θ, ρ) ↦ (−θ, −ρ) replaces (α₀, β₀) by (−α₀, β₀) and M by −M⁻¹, so it leaves
every v_n unchanged: N5 is invariant up to a constant factor, B′ divides it, and B and B′ carry the same
configurations. (The first version wrote B′ = B(ρ → −ρ); B(θ, −ρ, p) does not divide N5. Referee item F5; the test
`test_second_B_factor` checks both at random (ρ, p).) Seed 1 lies on B at (θ, ρ) = (−655/952, 13/6), and seed 2 lies
on B at (θ, ρ) = (1380/791, −41/13), which is the census's sign of ρ; with the convention ρ > 0 of
`walk_from_elements` it is on B′ at (−1380/791, 41/13). B, B′ map onto f(S; p, ±ρ) = 0 under θ ↦ S. The components A,
A′ map to g₄. They also carry non-degenerate P4 configurations (numerically checked in the interrupted run, and by the
referee at 4 random (ρ, p): relations vanishing to about 10⁻¹⁶, distinct nonzero values), but they are not analysed
here; §3–§6 concern the B-type only.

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
points with h₁(ρ, u) = □ and h₂(ρ, u) = □. The seeds are at (ρ, u) = (13/6, −676/27) (seed 1) and
(−41/13, −52111/2197) (seed 2). The involution (ρ, u) ↦ (−ρ, −u) swaps h₁ and h₂ and maps a sextuple to its negative.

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

### 3.4 Census of the B-type component (`VERIFIED_FINITE_RESULT` for the box; `families.p4_census`, `results/P02/families/p4_census.json`)

For every ρ = n/d with max(|n|, d) ≤ 60, except the degenerate fibres (4,402 values of ρ), `hyperellratpoints` lists
the rational points of w² = h₁(ρ, u) with u of naive height ≤ 10⁵. Those with h₂(ρ, u) = □ are built into sextuples
and checked exactly (Diophantine, three R4, one R5). The result: **60 hits, i.e. 30 B-type P4 sextuples up to sign**,
each listed with its (ρ, u) and each present together with its negative. Both verifiers accept all 60 under `--strict`
(§12). The first 2,450 values of ρ were searched by the interrupted run and the rest in this session, with the same
code; the complete height (every ρ of height ≤ 60 done) is recorded in the file. The 30 sextuples up to sign have
ρ-heights between 9 and 55; seed 1 (ρ = 13/6) and seed 2 (ρ = −41/13) are among them. The box is not complete for the
surface: Y_ρ has genus 5, so each fibre has finitely many points, but the search only lists u of height ≤ 10⁵ on the
elliptic fibre X₁,ρ. The A-type P4 configurations (§3.1) are not in this census. (The referee re-searched 1,530 of the
4,402 fibres on the other model w² = h₂ with independent code and found exactly the census sextuples there.)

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

The resultant Res_p(g, ∂_p g) = −lc_p(g)·disc_p(g) factors over Q as (ρ−1)⁴⁷ ρ¹³ (ρ+1)⁵⁸ (2ρ−1)⁴ (2ρ+1)³⁰
(ρ²+2ρ−1) (4ρ²+ρ−1)² (16ρ²−4ρ−5)² (4ρ³−7ρ−5)⁴ (16ρ³−24ρ²−3ρ+7)² (a degree-7 factor)² · **P₄₉(ρ)** · (a degree-56
factor)², where lc_p g = (ρ−1)⁵ρ(2ρ+1)⁷(ρ²+2ρ−1). The discriminant itself is therefore (ρ−1)⁴² ρ¹² (ρ+1)⁵⁸ (2ρ−1)⁴
(2ρ+1)²³ (4ρ²+ρ−1)² (16ρ²−4ρ−5)² (4ρ³−7ρ−5)⁴ (16ρ³−24ρ²−3ρ+7)² (degree 7)² · P₄₉ · (degree 56)², with no factor
ρ² + 2ρ − 1. (The first version printed the resultant under the name "disc_p g"; referee item F11. Only the
multiplicities at the factors of lc_p g differ, and those are not counted, so the bound below is unaffected; both are
recomputed by `seed1_curve_checks()` and the test `test_discriminant_factorisation`.) The degree-49 factor P₄₉ is
irreducible, coprime to lc_p g, and occurs to the first power. At a simple root of the discriminant that is not a root
of lc_p, the fibre of the degree-10 projection (ρ, p) ↦ ρ contains exactly one special point, a smooth point with
ramification index 2. So the projection has at least 49 simple branch points, and
Riemann–Hurwitz for the normalisation gives 2g − 2 ≥ −2·10 + 49, i.e. **g ≥ 16**. The projection to p (degree 24;
70 simple branch points coprime to lc_ρ g = 2p − 1) gives g ≥ 12 independently. `seed1_curve_checks()` recomputes the
first bound.

C₁ maps dominantly onto {g = 0}: its image is an irreducible curve through (13/6, 95/112) inside {Res = 0}, and no
other factor of Res vanishes there. So **genus(C₁) ≥ 16**. Since the relation variety is smooth of dimension 1 at seed 1
(Jacobian rank 6, `P02_STRUCTURE.md`), C₁ is the only component through seed 1, and C₁(Q) is finite (Faltings).

**Consequence.** No one-parameter family of seed-1-type almost-septuples through seed 1 exists. The septuple
condition x·y + 1 = q·y + 1 = □ is a condition on the finitely many points of C₁(Q).

The other components of the same elimination are not covered by this proof. The negation image g(−ρ, −p) has genus
≥ 16. For the two (32, 14) components there is only a modular indication: the reduction mod 1000003 has 66 simple
branch points, so if these reductions are absolutely irreducible, their genus is ≥ 20. These components do not pass
through a known point. The small factors of Res_θ(B, Rm) and the components of the seed-1 relations on the A-type P4
surface are not treated here. So the result is "no one-parameter family through seed 1", not "no one-parameter
family of seed-1 type" (scope corrected; referee item F12).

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
* Referee status (`research/P02_FAMILIES_REFEREE.md`, F11–F13, §5.2, §7): the irreducibility of g, the smooth point at
  seed 1, both Riemann–Hurwitz bounds (from the true discriminant) and the certificate were re-derived. That the
  component through seed 1 maps onto g = 0 was confirmed by a route independent of B, Rm and Singular: a power-series
  germ of the relation curve at seed 1, computed from the six relations in the seven original coordinates, lies on
  g = 0 to order 8192 modulo two primes (modular evidence, not a proof over Q). The elimination Res_θ(B, Rm) and its
  factorisation mod p were not recomputed.

### 4.4 Rational points of C₁ (`VERIFIED_FINITE_RESULT`; `seed1_curve_points`, `results/P02/families/seed1_curve_points.json`)

For every ρ = n/d with |n|, d ≤ 1000, all rational roots p of g(ρ, p) are computed (PARI `nfroots`, 249 s). There
are exactly 10 rational points in this box. Besides seed 1, every point is degenerate: (0, 0), (±1, 0), (1/4, 0),
(±1/2, 0), (3/4, 7/4), (1/2, 3/4) and (−3/2, −5/4). The last three give configurations with a zero or repeated element.
(The referee's independent search of the other projection, p-height ≤ 1000, found the same 10 points.)

## 5. Seed 2 (type A) on the P4 surface

Seed-2 type is P4 + y with y = e±(v₀, p, q, v₂). The quadruple {v₀, p, q, v₂} is Diophantine on Y, since
[v₀v₂] = γ = 1 there. y is then automatically compatible with v₀, p, q and v₂:
* the 7-set is an almost-septuple (missing pair (y, v₁)) iff **h₃ := y·v₋₁ + 1 = □**;
* it is a septuple iff moreover **h₄ := y·v₁ + 1 = □**.

The mirror construction y′ = e±(v₁, p, q, v₋₁) needs y′·v₂ + 1 = □ (`families.seed2_extensions`). h₃ and h₄ are
rational functions on Y (every square root involved is a rational function on Y, through §3.2). So the seed-2-type
almost-septuples on the B-type component are the rational points of a double cover Y′ → Y. Over each ρ it is a double
cover of the genus-5 curve Y_ρ, so of genus ≥ 2·5 − 1 = 9: **Y′ has no family along the ρ-fibration** (`PROOF_DRAFT`).
Other curves on Y′ would have to come from rational or elliptic curves on Y, and none was found (§6). On the census of
§3.4, `closure_extensions` tests every regular extension (pair, triple and quadruple) of every sub-tuple of all 60
sextuples. It finds exactly the seed-1 and seed-2 seventh elements (and their negatives), and no septuple
(`test_census_closure`).

## 6. Searching for curves on the P4 surface (`EXPERIMENTAL_SIGNAL`; interrupted run, not repeated here)

* **Lines and conics in (ρ, u)** through the census points: none contains three points except the trivial
  centrally symmetric conics forced by the ± pairing.
* **Sections of X₁.** Multiples nP∞ of the point at infinity give sections u = U_n(ρ). On them h₂ has squarefree part
  of degree 22, 58, 114, … (n = 2, 3, 4, …), so these give curves of genus ≥ 10 on Y.
* **Odd sections.** If u(−ρ) = −u(ρ) and h₁(ρ, u(ρ)) is a square, then h₂(ρ, u(ρ)) = h₁(−ρ, u(−ρ)) is automatically a
  square, so an odd section of X₁ is a rational curve on Y. All odd sections of the forms aρ⁵ + bρ³ + cρ + e/ρ,
  (aρ³ + bρ)/(cρ² + e) and aρ³ + bρ + c/ρ + e/ρ³ (a, b, c, e of height ≤ 3) were enumerated: exactly −ρ, −ρ³,
  −2ρ³ + ρ, −4ρ³ + 3ρ and (1 − 2ρ²)/ρ (re-run of the referee's enumeration). The first version also listed
  −4ρ³ + 4ρ − 1/ρ as part of this box. It is an odd section with h₁ and h₂ squares, but it needs the coefficient −4
  in the first or third form, so it lies **outside** the box (corrected; referee item F16). **All six are
  degenerate**: p = 0 on −ρ and −2ρ³ + ρ, and a repeated or zero element on the others (checked again at
  ρ = 7/5, −11/3, 5/13).
* **Common points.** No two census sextuples share an element (re-checked on the 60 sextuples of the finished
  census; the interrupted run had checked "four or more").

The surface Y has many small rational points but, as far as these searches go, no rational or elliptic curve of
non-degenerate P4 sextuples.

## 7. Apex-root coordinates (`PROOF_DRAFT`; `families.apex_symbolic_checks`, exact random checks in the tests)

Fix a ≠ 0, the *apex*, and write each partner x of a (a·x + 1 a square) through its root X = √(ax + 1), so
x = (X² − 1)/a. With F_k the regularity form of `P02_STRUCTURE.md` §1.1, three polynomial identities hold (sympy, and
exactly at 60 random rational points):

  a² F₃(a, x, y)       = (Y² − (X + a)²)(Y² − (X − a)²),
  a² F₄(a, x, y, z)    = M₊ M₋,  M± = X² + Y² + Z² ∓ 2XYZ − 1 − a²,
  a⁶ F₅(a, x, y, z, w) = P₊ P₋,  P± = (X²−1)(Y²−1)(Z²−1)(W²−1) + a²(a² + 2 − X² − Y² − Z² − W² ∓ 2XYZW).

Since X ↦ −X swaps the two factors, a relation through a holds iff the "+" factor vanishes for some choice of the root
signs. So:
* a regular triple {a, x, y} is a translation of roots, Y = ±X ± a. For example Euler's a + x + 2X has root X + a;
* the regular quadruples through a are the rational points of the Markov-type cubic surface X² + Y² + Z² − 2XYZ = 1 + a².
  Its Vieta involutions Z ↦ 2XY − Z are the swaps d₊ ↔ d₋;
* the regular quintuples through a are the points of P₊ = 0, which is quadratic in each root. Its Vieta involutions are
  the swaps e₊ ↔ e₋.

In particular a relation class in which one vertex lies in every relation is a system of multiquadratic polynomial
equations in the apex roots (64 self-squaring classes, §10). The Vieta involution of one root preserves the relation
variety only if that element lies in exactly one relation, and in a self-squaring class every element lies in at least
two. (If an element lay in one relation only, its pairs with the vertices outside that relation would give free square
classes.) So these varieties do not inherit infinite Vieta orbits. We have not checked the identities against the
literature; the Markov-type form of regular quadruples is probably known.

## 8. The DKP surfaces

### 8.1 Twin-d quintuples (`PROOF_DRAFT`; `twind_symbolic_checks`)

A twin-d quintuple is {a; b, c; e, f} with R4{a, b, e, f} and R4{a, c, e, f}, i.e. {b, c} = d±(a, e, f). Let u, v, m, n
be the apex roots of b, c, e, f. Subtracting the two Markov relations of §7 gives (u − v)(u + v − 2mn) = 0, so for
b ≠ c (after a choice of signs):

  u + v = 2mn,  uv = m² + n² − 1 − a²,  s := (u − v)/2,  s² = (m² − 1)(n² − 1) + a² = a²(ef + 1),
  t² := a²(bc + 1) = (uv + 1)² − (u + v)² + a² = ((m − n)² − a²)((m + n)² − a²) + a².

The conic s² − a² = K := (m² − 1)(n² − 1) is rational: with λ = s − a, a = (K/λ − λ)/2 and s = (K/λ + λ)/2. So **the
twin-d quintuples are the double cover t² = ((m−n)² − a²)((m+n)² − a²) + a² of the rational 3-space (m, n, λ)**; t
(the twin-d square bc + 1) is the only square root. The group {λ, −λ, K/λ, −K/λ} acts on it. λ ↦ K/λ is (a, s) ↦ (−a,
s), which negates every element; λ ↦ −K/λ is (a, s) ↦ (a, −s), which exchanges b and c (and λ ↦ −λ does both). This is
one rational model of the DKP surfaces, not the only one: §10 gives, for DKP a and DKP b, builds with two equations in
a rational 4-fold and no square root.

### 8.2 The surfaces V_a and V_b (`PROOF_DRAFT`; exact checks; `dkpa_configurations`, `dkpb_configurations`)

* **DKP a** (apex b1): {b, c} = {b2, b3}, e = e3, f = x = e4; y = e2 = e(a, b, c, e), b4 = e(a, b, c, f), and the one
  extra relation R4{b, b4, e, y}. Q = {a, b, c, b4, e}.
* **DKP b** (apex b4): {b, c} = {b3, e2}, e = y = e1, f = b1; z = b2 = e(a, b, c, e), x = e3 = d(a, z, c), and the one
  extra relation R5{f, z, b, c, x}. Q = {a, b, c, f, z}.

Both surfaces are self-squaring (`P02_STRUCTURE.md` §5), so every rational point with nonzero, distinct values is an
almost-septuple with missing pair (x, y). Four of the five DKP-a relations pass through the apex and are therefore
polynomial in the apex roots (§7); only R4{b, b4, e, y} is not. The known objects sit at

| object | apex a | (m, n, λ) | max height of (m, n) |
|---|---|---|---|
| DKP a | 11825/2016 | (481/336, 247/32, 126635/32256) | 481 |
| DKP b | 497/990 | (247/176, 143/72, −143491/63360) | 247 |

(`DKP_MARKOV`; the tests rebuild both 7-sets exactly from these coordinates.)

**Fibre polynomials** (`dkp_fibre_polynomial`; PARI, exact). Eliminating the added elements by resultants gives, for
fixed (m, n), a polynomial in λ whose rational roots, together with t ∈ Q, are the points of the surface over (m, n):
* V_a: degree 160. At five random (m, n) it factors over Q as 8 × (degree 20), and the negation λ ↦ K/λ pairs the
  eight factors (λ ↦ −λ and λ ↦ −K/λ exchange b and c and map V_a to its mirror image, so they do not act). So
  **over the (m, n)-plane V_a has eight components of degree 20, four up to negation** (Hilbert irreducibility makes
  this the generic picture; it is exact only at the sampled points). At the DKP point one degree-20 factor splits off
  the linear factor of DKP a, and its negation partner splits off −DKP a;
* V_b: degree 212 = λ¹² · (quadratic)⁸ (spurious) · 4 × (degree 22) · 4 × (degree 24) at five random (m, n), again
  paired by negation. DKP b lies on a degree-24 factor.

A second, independent derivation of the V_a polynomial (explicit root formulas and norms instead of resultants, used
by the scratch search below) gives the same factors: 4 × 20 for each of the two sign patterns of (y, b4) modulo t ↦ −t.

### 8.3 Searches (`VERIFIED_FINITE_RESULT` for the box; `dkp_search`, `results/P02/families/dkp{a,b}_search.json`)

For every pair 0 < m, n, m ≠ n, of positive rationals of height ≤ H (m, n > 0 loses nothing: (−m, −n) gives the same
configurations and (−m, n) exchanges b and c), all rational roots λ of the fibre polynomial are found (`nfroots`), t is
tested, and every configuration with nonzero, distinct values is rebuilt and checked exactly.

| surface | box | pairs (m, n) | points with nonzero, pairwise distinct values | cross-check |
|---|---|---|---|---|
| V_a | H = 19 | 56,406 | **none** | the known DKP a is found at its own (m, n) |
| V_b | H = 19 | 56,406 | **none** | the known DKP b is found at its own (m, n) |

The result is "no rational point with nonzero, pairwise distinct values", not "no rational point" (wording
corrected; referee item F21). The fibre polynomials have many rational roots in the box (830 on V_a and 2,244 on V_b
in the referee's pass). Almost all come from degenerate twin-d bases (a zero or repeated value, or a = 0) or from
spurious factors (λ² = K on V_b), and some are genuine degenerate points of the relation surfaces: for example
(m, n, λ) = (17/12, 17/7, −50/21) on V_a gives a = 13/84 and the 7-tuple (b1, b2, b3, b4, e3, x, y) =
(13/84, 279/91, 7840/39, 13/84, 1015/156, 2880/91, 13/84), on which all five DKP-a relations hold and all 21 products
plus one are squares, but 13/84 occurs three times. Re-checked here: exactly, and with both verifiers, which reject
the 7-tuple (`--size 7`: REJECT, reason DUPLICATE, 21 of 21 square pairs) and accept its five distinct values
(`--size 5 --strict`: ACCEPT). It is not a new object: a 7-tuple with a repeated value is not a hit by definition.

Each box was searched twice. V_a: by `dkp_search` (resultant form of the fibre polynomial;
`results/P02/families/dkpa_search.json`) and by the independently written scratch script `dkp/dkpa_search.py`
(explicit root formulas for y and b4 and the norm over t; about 35 minutes). V_b: by the scratch script
`dkp/dkpb_search.py` (the same resultant polynomial, separate reconstruction code; about 45 minutes) and by
`dkp_search` (`results/P02/families/dkpb_search.json`). All found nothing.

A point with fails = [] would be a septuple (and a zero square xy = −1 would appear as a septuple with the
ZERO_SQUARE flag). None occurred.

Caveat (referee item F22): `dkpa_configurations` and `dkpb_configurations` skip a twin-d base with abce = 1 or abcf =
1 (one regular extension at infinity, the other finite), because `regular.quad_ext` raises ValueError there. The
referee's rebuild divides by abce − 1 and abcf − 1 without a guard and completed on all 56,406 pairs of each surface,
so no Diophantine twin-d base of the box has abce = 1 or abcf = 1. The referee also extended both searches to Markov
height 22 (32,100 more pairs per surface): no point with nonzero, pairwise distinct values (`VERIFIED_FINITE_RESULT`
for that box, by the referee; not re-run here).

### 8.4 The septuple condition

On V_a the septuple condition is f·y + 1 = □, i.e. (n² − 1)(η² − 1) + a² = □ where η is the apex root of y: by §7 this
says that the triple {a, x, y} has a rational regular extension d(a, x, y). On V_b it is e·x + 1 = □. Since both
surfaces are self-squaring, **the DKP-type septuples are exactly the rational points of an explicit double cover of V_a
or V_b** (`PROOF_DRAFT`). The locus xy = −1 is a curve on each surface whose points would be ZERO_SQUARE septuples;
the searches of §8.3 cover it within their boxes and found nothing.

### 8.5 Status

The DKP surfaces are explicit, with an effective point search. We did not compute their Kodaira dimension. The curves
through the known points cut out by fixing one coordinate were bounded modulo a prime (`dkp_slice_genus_bound`,
`--dkp-slices`). The slice polynomial is computed over F_ℓ, Singular factors it, and Riemann–Hurwitz is applied to the
simple roots (coprime to the leading coefficient) of the two discriminants of the factor through the known point:

| surface | fixed coordinate | factor through the known point, bidegree | genus ≥ (both projections) |
|---|---|---|---|
| V_a | m = 481/336 | (20, 22) in (λ, n) | 28, 29 |
| V_a | n = 247/32 | (20, 22) in (λ, m) | 29, 30 |
| V_a | ρ² = e3·x + 1 = (1469/880)² (walk coordinates, interrupted run) | (28, 40) in (θ, p) | 38, 38 |
| V_b | m = 247/176 | (24, 26) in (λ, n) | 32, 36 |
| V_b | n = 143/72 | (24, 28) in (λ, m) | 41, 43 |

ℓ = 1000003, and the first four rows give the same numbers modulo 1000033. The genus of a reduction can only be
smaller than the genus of the rational curve, so these are lower bounds for the rational component through the known
point *provided* that component reduces to the factor found (not checked). Label: `EXPERIMENTAL_SIGNAL` (a mod-p
computation), `PROOF_DRAFT` modulo that bookkeeping. In the ρ-slice the interrupted run wrote V_a in walk coordinates
around the pair {e3, x} (θ = α₀/β₀ for v₀ = b1, p = e3), and its bound was recomputed here (scratch
`fam/dkpa_genus_r.py`). So none of these five curves through DKP a or DKP b has genus ≤ 1. No curve of genus ≤ 1 on
V_a or V_b is known, and no rational point with nonzero, pairwise distinct values other than the DKP objects and
their negatives. This is `EXPERIMENTAL_SIGNAL`
that the DKP mechanism is sporadic like seed 1; it is not a proof, since other curves on the surfaces are not
excluded.

## 9. Other natural families, and why they stop short

### 9.1 A single hub: automatic partners (lemma `PROOF_DRAFT`; consequence `EXPERIMENTAL_SIGNAL`)

**Lemma.** Let T = {a, b, c} be a Diophantine triple, E = E_T, and w a nonzero rational. If w·x(P) + 1 is a rational
square for infinitely many points P ∈ S + 2E(Q), then w ∈ {a, b, c}.

*Proof.* On E the function w·x + 1 has divisor (P₀) + (−P₀) − 2(O), where x(P₀) = −1/w. If P₀ is not a 2-torsion point,
the curve z² = w·x(P) + 1 is a double cover of E branched at two points, so it has genus 2 and finitely many rational
points (Faltings). Hence P₀ is 2-torsion, x(P₀) ∈ {−1/a, −1/b, −1/c}, and w ∈ {a, b, c}. ∎

The same argument applies to x(P)·x(P + D) + 1 for a fixed D ∈ E(Q): it is a square for infinitely many P only if its
divisor on E is even. By Dujella's identity this holds for D = ±R, which is why T ∪ {x(P), x(P ± R)} are regular
quintuples. We did not classify all such D; no other automatic translate is known to us (`EXPERIMENTAL_SIGNAL`).

**Consequence** (`EXPERIMENTAL_SIGNAL`: it depends on the classification of automatic translates, which was not
done). Take one hub T and one moving coset point P, and suppose every other element is either fixed or a translate
x(P + D) by a fixed point D. By the lemma the fixed elements lie in T (this half is proved). Two translates are
compatible for infinitely many P only if their difference D has an even divisor in the sense above. *If* the only such
D are the known ones, D = ±R, and D = ±2R exactly when R has order 3 (then 2R = −R; the frozen statement §4), then the
largest configurations are the DKMS sextuple T ∪ {x(P), x(P + R), x(P + 2R)} (R of order 3) and the 4-cycle with
19/21 squares (R of order 4, `P02_STRUCTURE.md` §6.3). An almost-septuple needs one more square, and on a fixed hub that
square holds for finitely many P; the genus-3 obstruction of the frozen statement §4 is the special case of the square
G(T ∪ x(P)). A one-parameter family of almost-septuples therefore needs either an automatic translate not known to us
or relations on at least two hubs, as in the self-squaring classes (§8, §10). (The first version's summary stated the
single-hub consequence as a fact; only the fixed-partner half is proved. Referee item F26.)

### 9.2 R-chains (`PROOF_DRAFT`; `families.chain`, `chain_symbolic`, `chain_search`)

On E_T put c_k = x(S + kR) (or x(S − kR); the sign of y(R) decides, tested against the group law). Then c₀ = 0,
c±₁ = d±(T), every c_k extends T, T ∪ {c_k, c_{k+1}} is a regular quintuple, and the translation by R acts through the
recurrence

  c_{k+1} + c_{k−1} = σ_T(c_k) := 2[(C + c)(Ac + 1) + 2(A + Bc)]/(Ac − 1)²,  c_{k−1}c_{k+1} + 1 = G(T ∪ c_k)/(Ac_k − 1)²

(A = abc, B = ab + ac + bc, C = a + b + c, G = `sextuple_discriminant`). So the chain depends only on (A, C, ρ) with
ρ = rst and B = ρ² − A² − AC − 1, and c₂ = 4ρ(2ρ² + (4A + C)ρ + 2A² + AC − 1)/(2Aρ + 2A² + AC − 1)².

The 7-set T ∪ {c₁, c₂, c₃, c₄} has 18 of its 21 squares for every triple. The other three are c₁c₃ + 1 (then
T ∪ {c₁, c₂, c₃} is a "chain sextuple"), c₂c₄ + 1 and c₁c₄ + 1. So chain almost-septuples are the rational points of a
(Z/2)²-cover of the rational 3-fold of triples, and chain septuples those of a (Z/2)³-cover. The polynomials involved
are large:
* the numerator of G(c₂) (the chain-sextuple condition) is **irreducible of degrees (10, 6, 6) in (A, C, ρ)** (PARI);
* on regular triples (a, r) the three conditions have odd parts of bidegree (16, 32), (28, 56)·(4, 8) and (28, 56)
  (scratch `chain/chain_regular.py`);
* the self-squaring class 175 of §10 (index in `self_squaring_classes.json`) is a chain class. There the relation R5{t₀, t₁, c₁, c₂, c₄} explains c₂c₄ and
  c₁c₄, so every rational point of that surface in triple space is an almost-septuple with missing pair (c₁, c₃), and it
  is a septuple iff T ∪ {c₁, c₂, c₃} is a chain sextuple. Over one sample pair (t₀, t₁) = (3/2, 32/27) the surface has
  degree 168 = 4 × (17 + 25) in the conic parameter of t₂ (scratch `chain/sigma175.py`).

`chain_search(7)` tests the 153,020 non-degenerate triples {a, (r² − 1)/a, c(m)} with a, r, m of height ≤ 7 (47 s;
height 5 gives 22,345). **None has any of the three chain squares** (`VERIFIED_FINITE_RESULT` for this box).

### 9.3 Period-3 pair walks: a rational family of quintuples (`PROOF_DRAFT`; `period3_quintuple`)

For pq = −3/4 (ρ = 1/2) the walk matrix satisfies M³ = −I, so the walk closes after three steps. Hence
**W₃(p, m) = {p, −3/(4p), v₀, v₁, v₂} is a Diophantine quintuple for every p and every conic slope m**, with all ten
squares automatic and the three regular quadruples {p, q, v_i, v_{i+1}}. This is an explicit rational two-parameter
family (derived here; presumably known). Both verifiers accept it under `--strict` at 133 specialisations
(`certs_5.jsonl`: p ∈ {2, 3/2, 5/3, −7/4, 9/5, −11/3}, slopes k/7 with 0 < |k| ≤ 12, minus degenerate ones). W₃ is not a
regular quintuple (at 190 tested points). Its regular candidates are e*(p, q, v_i, v_{i+1}) (missing v_{i+2}) and
e±(p, v₀, v₁, v₂), e±(q, v₀, v₁, v₂) (missing q, resp. p), each compatible with exactly 4 of the 5 elements at the
point tested (scratch `per3/`). The
sextuple condition for e*(p, q, v₀, v₁) has a single odd factor, of bidegree **(20, 16)** in (p, m)
(`period3_sextuple_condition`). So over each p it is a hyperelliptic curve of genus 7: this family does not give a
family of sextuples, let alone almost-septuples.

### 9.4 DKMS sextuples plus one regular extension (`VERIFIED_FINITE_RESULT`; `dkms_candidate_census`)

The DKMS family T(t) ∪ {d, e₊, e₋} is a two-dimensional family of sextuples: an elliptic surface over the t-line. On 150 of its sextuples (the five rank-one t, coset points B + 2kG with |k| ≤ 5 and three coset bases), each
regular candidate (every d± and e± of every sub-triple and sub-quadruple) misses 2, 3 or 4 elements. The counts are
2,250, 5,856 and 4,044, i.e. exactly 15 structural candidates with 4 of 6 squares per sextuple and **none with 5 of 6**.
The fifth square would be one more condition on the elliptic surface, and by §9.1 it is not automatic.

## 10. Relation classes: apexes and rational builds (`VERIFIED_FINITE_RESULT` for the enumeration; `--classes`)

A *build* adds the seven vertices of a relation class one at a time (vertices 0–4 = Q, 5 = x, 6 = y):
* a free vertex constrained by at most two squares with built vertices is a rational parameter (a conic through 0);
* a vertex that is the last vertex of a relation is *determined*, and rational if its determining set is already known
  to be Diophantine;
* relations whose vertices are all built are equations;
* known squares propagate through the square-class identities of the active relations.

A class has a *rational build with e equations* if some build needs no double cover and no elliptic step and has 2 + e
free vertices (`rational_builds`). Only the least e is meaningful: every class has the trivial build with all seven
vertices free and its five relations as equations (e = 5). For the 181 self-squaring classes of `P02_STRUCTURE.md` §6
(5 relations, dimV = 2, k = 0), `results/P02/families/self_squaring_classes.json` records the least e over builds
with at most 4 free vertices (e ≤ 2). The file was regenerated after the referee report: every row now records the cap
in the field `rational_build_max_free` = 4, and only the build fields of the 161 classes without a one-equation build
changed (the patterns, their order, the apexes and the 20 one-equation builds are identical):
* **64 classes have a common apex** (a vertex in all five relations), 9 of them two. For these the whole
  relation variety is a system of multiquadratic equations in apex roots (§7). Neither DKP a nor DKP b is among them:
  R4{b2, b4, e3, e2} misses the apex b1;
* **20 classes have a rational build with one equation** (8 of them also have a common apex). There the surface is a
  hypersurface in the rational 3-fold of triples. Examples (indices in the JSON file): the chain class 175 of §9.2, and
  class 131, whose relation R5{t₀, t₁, c₋₁, c₁, c₃} makes T ∪ {c₋₁, c₁, c₂, c₃} an almost-septuple with missing pair
  (c₋₁, c₂). In both, every relation contains the pair {t₀, t₁};
* **no class has a build with two free vertices**, so no self-squaring class is rational by construction;
* **146 classes, DKP a and DKP b among them, have a rational build with two equations** (51 of them with a common
  apex): the surface is cut out by two equations in a rational 4-fold, and no square root is adjoined. The roots
  needed after the first equation are rational functions on the 4-fold that agree with true square roots on the first
  hypersurface (by the square-class identities of §1.1 of `P02_STRUCTURE.md`, e.g. √((b1b2+1)(e3x+1)) =
  ±(b1 + b2 − e3 − x)/2 on R4{b1, b2, e3, x}). For DKP a (vertices b1, b2, b3, b4, e3, x, y):
  * free: b1; b2; b3 with b1b3 + 1 = □ and b2b3 + 1 = □; e3 with b1e3 + 1 = □ and b3e3 + 1 = □ (each a conic
    through 0);
  * x = d(b1, b3, e3); equation 1: R4{b1, b2, e3, x}, which makes b1b2, b2x and b2e3 squares;
  * b4 = e(b1, b2, b3, x) and y = e(b1, b2, b3, e3); equation 2: R4{b2, b4, e3, y}.

  DKP b has a build of the same shape: b1, b2, b3, b4 free (b1b3, b1b4, b3b4 squares imposed); y = d(b1, b3, b4);
  e2 = the other d of {b1, b4, y}; equation R5{b2, b3, b4, e2, y}; x = d(b2, b4, e2); equation R5{b1, b2, b3, e2, x}.
  So the twin-d model of §8.1 (one square root, one equation over a rational 3-fold) is one description of these
  surfaces, not the only one;
* **15 classes have no rational build with at most two equations** (indices 42, 109, 115, 116, 118, 120, 123, 125,
  126, 168, 171, 174, 178, 179, 180; 9 of them contain an R3 and 5 have a common apex). A search with 5 free vertices
  finds a build with three equations for each of them.

**Refuted claim of the first version** (referee item F31): "the other 161 classes, DKP a and DKP b among them, need a
double cover or an elliptic step", and "DKP a and b have no rational build". It came from `rational_builds` with its
former default cap of 3 free vertices, so it only showed that no build with at most one equation exists. The builds
above were found by `rational_builds` with the cap raised to 4 (now its default) and by the referee's independent
implementation (same distribution 20 / 146 / 15), and the DKP builds are replayed step by step in `TestClasses`.

Whether any of the unseen classes has non-degenerate rational points is not decided here. For the rational-build
classes the fibre over a pair (t₀, t₁) is a univariate polynomial in the conic parameter of t₂ (degree 168 for class
175 at the sample of §9.2), so the search method of §8.3 applies; it was not run beyond that sample.

## 11. Obstructions and answers to the task

| mechanism | variety | result | label |
|---|---|---|---|
| walk + R5 (P4 core), B-type component | surface Y = X₁ ×_{A²} X₂ over a rational (ρ, u)-plane | explicit; 30 B-type sextuples up to sign with ρ-height ≤ 60; the A-type components (which also carry non-degenerate configurations) were not searched | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` |
| seed 1 (P4 + two R4) | the component C₁ through seed 1, genus ≥ 16 | finitely many points on C₁; no family through seed 1 (other components of the seed-1 relation variety not covered); only seed 1 up to ρ-height 1000 | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` |
| seed 2 (P4 + R5 + one square) | double cover Y′ of Y, ρ-fibres of genus ≥ 9 | no family along the fibration; none found otherwise | `PROOF_DRAFT` / `EXPERIMENTAL_SIGNAL` |
| DKP a (self-squaring) | V_a: components of degree 20 over the Markov (m, n)-plane; also two equations in a rational 4-fold (§10) | explicit; no rational point with nonzero, pairwise distinct values and (m, n)-height ≤ 19 (degenerate points exist); the m-, n- and ρ-slices through DKP a have genus ≥ 29, 30, 38 mod p; no family found | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` |
| DKP b (self-squaring) | V_b: degree 22 and 24 over the Markov plane; also two equations in a rational 4-fold (§10) | explicit; no rational point with nonzero, pairwise distinct values and (m, n)-height ≤ 19; the m- and n-slices through DKP b have genus ≥ 36, 43 mod p; no family found | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` |
| one hub, one moving point | E_T | the only automatic fixed partners are the elements of T (proved); automatic translates classified only as far as D = ±R (±2R for R of order 3), and with those, beyond DKMS and the 4-cycle every square is a genus ≥ 2 condition | `PROOF_DRAFT` (lemma) / `EXPERIMENTAL_SIGNAL` (translates, and the consequence) |
| R-chains, class 175 | (Z/2)²-cover of triple space | chain-sextuple condition irreducible of degrees (10, 6, 6); no chain square up to parameter height 7 | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` |
| period-3 walks | rational quintuple family | sextuple condition: genus-7 fibres | `PROOF_DRAFT` |
| DKMS + regular extension | elliptic surface | 15 candidates with 4/6 per sextuple, none with 5/6 in 150 | `VERIFIED_FINITE_RESULT` |
| order 3 (DKMS 3-cycle) | — | the natural type-A extension collapses (x = y or y = v; frozen statement §4) | `PROOF_DRAFT` (known) |

Answers to the task's four requests:
* **Families Q(t) with x(t), y(t).** None was constructed. For seed 1 none exists through seed 1 (finiteness of the
  component through seed 1, §4; other components not covered). For seed 2 and DKP a/b none was found, and §9.1
  explains why constructions on one hub with one moving point cannot give one unless an automatic translate other
  than the known ones exists (not classified). The only explicit rational families produced are building blocks: the
  P4 plane (sextuples after two squares), the twin-d 3-space (one square), the rational 4-folds of the two-equation
  builds (§10), R-chains (rational in the triple), and the period-3 quintuples, which are verified at 133
  specialisations.
* **Passing through a known seed.** Seed 1 lies on a curve of genus ≥ 16 (its own component). Seed 2 lies on Y′, whose
  ρ-fibres have genus ≥ 9. DKP a and DKP b lie on the explicit surfaces V_a and V_b, and the coordinate slices through
  them have genus ≥ 29 (mod-p bounds); no curve of genus ≤ 1 through them is known.
* **The septuple condition.** Seed 1: a question about the finite set C₁(Q). Seed 2: the fourth square h₄ on Y′.
  DKP: an explicit double cover of V_a or V_b (§8.4). None has been reduced to a curve of genus ≤ 1, so no
  squarefree-part/genus/rank computation of a family curve F(t) was possible.
* **Obstructions.** The order-3 collapse (known), the genus bound for the component through seed 1, the ρ-fibration
  bound for seed 2, and the single-hub lemma of §9.1 (its consequence for translates is `EXPERIMENTAL_SIGNAL`).

## 12. Verification record

* `python3 -m src.p02.families --verify` writes `results/P02/families/certs_{5,6,7}.jsonl` and runs
  `verifiers/p02_verify.py` and `verifiers/p02_verify.c` (gcc -O2 -std=c99, -lgmp) in `--stream --size k --strict`
  mode. Their outputs are stored next to the certificates (`verify_{5,6,7}_{python,c}.out`). Verdicts (Python, C):
  * size 5: the 133 period-3 quintuples: ACCEPT, ACCEPT;
  * size 6: the 60 P4 sextuples of the census (30 up to sign): ACCEPT, ACCEPT;
  * size 7: seeds 1 and 2 rebuilt from their P4 coordinates, and DKP a and DKP b rebuilt from their Markov coordinates:
    REJECT, REJECT, each with nonsquare_list = [[6, 7]] exactly and no zero square.

  SHA-256 of the certificate files: `certs_5.jsonl` a0bb546f6c4f8a0632db2a4cc04382e779b77ae64ece359b4971131008644575,
  `certs_6.jsonl` cd21759ceadd0928b666857252e47712cd8e01fc2bc7048885a0c9839abbf6ad, `certs_7.jsonl`
  b8ecc1f893d08685650b10d6cda0d5a9f7f4969f4c4f6d553c039e4a34cbb238. The verifiers are unchanged from
  `P02_STRUCTURE.md` §8 (`p02_verify.py` 4d0c6c5efd1e3fc81b88bf545036d78fa4b1b4eae2138558bc83d151c5d8ccf0,
  `p02_verify.c` ce279b794fa602e611bf643e948ad23861661150b6087a27aee7b2d1c2030352).
* `python3 tests/p02/test_families.py`: 31 tests OK (1 skipped) on 2026-09-25, in 182 s on the loaded VM (about 50 s
  when idle), with PARI, sympy, Singular and both verifiers available; with `P02_SLOW=1` the divisibility-certificate
  test also passes (214 s). After the referee corrections (§14): 37 tests OK (2 skipped, both `P02_SLOW`) in 177 s on
  the loaded VM, on 2026-09-25 at about 18:48 UTC; the two slow tests (the certificate and the three-equation build of
  class 42) were run separately with `P02_SLOW=1` and pass. The certificates `certs_{5,6,7}.jsonl` were not
  regenerated (their hashes above are unchanged); the class table was (§10, §14). The tests re-derive
  the walk, P4, apex-root, twin-d, chain and period-3 identities with their own F_k, square test and group law; rebuild
  the seeds and the DKP objects from their coordinates; re-verify every stored census and search record; and run both
  verifiers on every certificate.
* Tools: PARI 2.15.4 (cypari2), sympy 1.14.0, Python 3.11, gcc 13.3, GMP 6. Singular 4.3.2 (Ubuntu package `singular`,
  1:4.3.2-p10+ds-1.1build1) was installed by apt in the interrupted first run of this step and used for the
  factorisations of §3.1 and §4.1; nothing was installed in this session.
* Scratch (census checkpoints, search logs, exploratory scripts):
  `/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p02_families/`.

## 13. Caveats

* The genus bound of §4 rests on the factorisations of §4.1 (Singular) and on the certificate of §4.3. The component
  bookkeeping (which factor the seed lies on) was done modulo 1000003 and confirmed exactly over Q for g (and by the
  referee's germ computation, modulo two primes). It concerns the component through seed 1 only; the other components
  of the seed-1 relation variety are not covered (§4.2).
* The census of §3.4 is complete for its ρ-box only up to the height bound 10⁵ on each elliptic fibre. It covers the
  B-type component only; the A-type P4 configurations (§3.1) were not searched.
* "No family" for seed 2 is proved only for the ρ-fibration. Other curves on Y′ are ruled out only by the searches
  of §6.
* The degree statements of §8.2 for "generic" (m, n) are exact at the sampled points only. The DKP searches are complete
  for their boxes, which are far below the heights of the known points, and only for points with nonzero, pairwise
  distinct values (degenerate rational points exist); bases with abce = 1 or abcf = 1 are skipped by the builders
  (none occurred in the box, §8.3).
* §9.1 classifies the automatic fixed partners rigorously, but automatic translates only as far as Dujella's identity
  (D = ±R) goes, so the single-hub consequence is `EXPERIMENTAL_SIGNAL`.
* The rational-build analysis of §10 searches builds with at most 4 free vertices (at most two equations): "no build"
  there means none with at most two equations, never "no rational build" (every class has the trivial one with five).
* Nothing here addresses seed 3 (dimV = 3, k = 4) beyond the general remarks of §9.1, and the unseen classes of §10
  were classified but not searched.
* Computations that exploded and were replaced (scratch logs in `dkp/` and `chain/`):
  * the full DKP-a relation as one polynomial in (m, n, a, s) (PARI, stopped after a few minutes). It was replaced by the
    fibre polynomials over fixed (m, n) of §8.2, which take 0.02–0.1 s each;
  * the bivariate m-slice of V_a through DKP a over Q (PARI, stopped after about 10 minutes). Modulo a prime it takes
    under a second, which is how §8.5 bounds it;
  * the class-175 fibre over a pair: 132 s for one pair (degree 168). So no search of that surface was run;
  * the first build analysis of the 3-relation classes with elliptic steps (stopped after 15 minutes). It was
    replaced by the rational-build analysis of the self-squaring classes (§10).

## 14. Referee corrections (2026-09-25)

The independent referee report `research/P02_FAMILIES_REFEREE.md` checked 32 claims of this note (F1–F32) and 25 of
`research/P02_STRUCTURE.md` (S1–S25; listed in its §10). For this note: 24 confirmed as stated, 7 corrected (F5, F6,
F11, F12, F16, F21, F26) and 1 refuted (F31). Every item was reproduced before it was applied (scripts and logs in
the scratch directory `p02_families/apply/`, next to the referee's `p02_families/referee/`). No item is disputed.

| item | referee finding | reproduced here | disposition | where changed |
|---|---|---|---|---|
| F31 | **REFUTED**: "DKP a and b have no rational build; the other 161 classes need a double cover or an elliptic step". With a cap of 4 free vertices DKP a and DKP b have builds with two equations, as do 146 of the 161; 15 have none with at most two | `rational_builds(…, max_free=4)` on DKP a and DKP b (the builds of §10), then the whole table regenerated by `--classes`: 20 / 146 / 15 classes with one / two / no (≤ 2) equations, the 15 at the referee's indices; with 5 free vertices each of the 15 has a build (three equations); with 7 every class has the trivial one | APPLIED | §0 item 8, §8.1, §10, §11 (table, answers), §13; code: `rational_builds` default cap 4 (`BUILD_MAX_FREE`) and docstring, `self_squaring_class_table` (field `rational_build_max_free`), `build_summary`, the `--classes` summary and help; `results/P02/families/self_squaring_classes.json` regenerated (SHA-256 d0d9173a…; patterns, R3 counts, apexes and the 20 one-equation builds unchanged); tests `test_builds_of_known_patterns`, `test_dkp_builds_with_two_equations`, `test_dkp_a_build_is_rational_on_the_known_point`, `test_trivial_build`, `test_three_equations_for_class_42` (slow), `test_class_table_file` |
| F5 | CORRECTED: B′ = B(−θ, −ρ, p), not B(θ, −ρ, p); seed 2 lies on B at (1380/791, −41/13), on B′ only with ρ > 0 | the referee's `p4_Bprime.py` re-run (4 random (ρ, p)): B(−θ, −ρ, p) divides N5, B(θ, −ρ, p) does not; seed membership evaluated exactly; the invariance of the walk under (θ, ρ) ↦ (−θ, −ρ) re-derived | APPLIED | §3.1; test `test_second_B_factor` |
| F6 | CORRECTED (scope): "the P4 sextuples form an explicit surface … 30 P4 sextuples" holds for the B-type component only | the referee's `p4_Atype.py` re-run at 4 random (ρ, p): the roots of both A-type quartics give walks on which the three R4 and the R5 vanish to about 10⁻¹⁶ (to 10⁻³ at the fourth, badly conditioned sample), with distinct nonzero values | APPLIED | §0 item 1, §3.1, §3.4, §11 table |
| F11 | CORRECTED (terminology): the printed "disc_p g" is Res_p(g, ∂_p g) = −lc_p(g)·disc_p(g); the count 49 is unaffected | PARI: Res = −lc·disc exactly; the true discriminant has (ρ−1)⁴², ρ¹², (2ρ+1)²³ and no factor ρ²+2ρ−1; 49 simple branch points from both | APPLIED | §4.2, §4.3; code: docstring of `seed1_curve_checks`, new outputs `resultant_is_minus_lc_times_disc` and `simple_branch_points_from_disc`; tests `test_curve_checks_and_genus_bound`, `test_discriminant_factorisation` |
| F12 | CORRECTED (scope): the genus bound covers the component through seed 1 (and its negation image), not every component of seed-1 type | logic re-read (the (32, 14) components have a mod-p bound only; small factors and A-type components untreated) | APPLIED | §0 item 2 and closing paragraph, §4.2, §4.3, §11 (table, answers), §13; `P02_STRUCTURE.md` §0, §7 |
| F16 | CORRECTED: −4ρ³ + 4ρ − 1/ρ lies outside the stated coefficient box; all six sections are degenerate | the referee's `odd_sections_ref.py` re-run: exactly five sections in the box; all six make h₁, h₂ squares and are degenerate at ρ = 7/5, −11/3, 5/13 | APPLIED | §6 |
| F21 | CORRECTED (wording): "no rational points at all" → no rational point with nonzero, pairwise distinct values; degenerate points exist | the V_a point (17/12, 17/7, −50/21) rebuilt exactly (all five relations, 13/84 three times); both verifiers: size 7 REJECT (DUPLICATE, 21/21 squares), its 5 values ACCEPT at size 5 | APPLIED | §0 item 5 and closing paragraph, §8.3, §8.5, §11 table, §13; code: docstrings of `dkpa_configurations`, `dkp_search`; `P02_STRUCTURE.md` §0, §7 |
| F26 | CORRECTED (scope): the single-hub consequence depends on the unclassified automatic translates; only the fixed-partner half is proved | logic re-read | APPLIED | §0 item 6, §9.1 (title and Consequence), §11 (table, answers), §13 |
| F22 (remark) | CONFIRMED for the box, with a caveat: the DKP builders skip bases with abce = 1 or abcf = 1 | code path checked (`regular.quad_ext` raises ValueError at abcd = 1, caught by the builders) | APPLIED (caveat stated) | §8.3, §13; docstrings of `dkpa_configurations`, `dkpb_configurations` |
| F10, F13, F21 (referee extensions) | independent re-search of 1,530 P4 fibres on w² = h₂; seed-1 points up to p-height 1000; DKP searches to Markov height 22: nothing new | not re-run (attributed to the referee) | recorded | §3.4, §4.4, §8.3 |
| F20, F24, F29 (remarks) | "generic" DKP factor degrees stay `EXPERIMENTAL_SIGNAL`; the ρ-slice bound 38 was not recomputed; DKMS candidates re-run on 60 of the 150 sextuples (the stored totals imply 6 candidates with 3 instead of 4 missing among the other 90) | — | no change needed (already labelled) | — |
| novelty (referee §6) | the Markov-type cubic, the walk/Chebyshev description and the period-3 family are presumably classical | cannot be checked offline | no change needed (already flagged as presumably known) | — |
| F1–F4, F7–F9, F14, F15, F17–F19, F23, F25, F27, F28, F30, F32 | CONFIRMED | — | no change needed | — |

The families *report* of the workflow (not a repository file) contained the wordings "for seed 1 no such family
exists", "there are no rational points at all", "the most you get for free is …" and "DKP a and b always need an
extra square root"; this note carries the corrected statements.
