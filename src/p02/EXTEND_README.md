# P02 extension engine (`extend.py`, `mw.py`)

This engine takes a rational Diophantine k-tuple S (k ≥ 3) and finds the x with S ∪ {x} a Diophantine
(k+1)-tuple. Each result states whether it is **certified**: the rank of the chosen triple's curve is
certified (A1 below) and the enumeration ran to completion. Only a certified result carries a coverage
certificate: every such x whose point on that curve has canonical height ≤ `radius` is in the output,
under assumptions (A1)–(A3) below, which are recorded in every result. An uncertified result lists only
exactly verified extensions. Its `radius` is `None`, and its coverage statement begins
`NO COVERAGE CLAIM`.

| file | role |
|---|---|
| `src/p02/mw.py` | the curve E_abc, the 2-descent claim (proof in the docstring), Mordell–Weil data (PARI `ellrank` on E and on its isogeny class, `elltors`, `ellsaturation`, LLL), an independent 2-saturation check (φ-rank), exact coordinates in the MW basis, height radii, and the coset enumerators (box and ellipsoid) |
| `src/p02/extend.py` | `extend()`, the engine; `choose_triple_mw()`; three independent cross-checks: `compare_results`/`cross_check` (another triple), `brute_force_extensions`/`brute_force_check` (all x = p/q with \|p\|, q ≤ N), `regular_check` (d± and e±); `provenance()`; `bench()`; CLI |
| `tests/p02/test_extend.py` | 41 tests (`python3 tests/p02/test_extend.py`, about 40 s) |
| `results/P02/censuses/` | stored runs behind every number below: the seed censuses (`seed{1,2}_B{1000,4000}.json` and `.log`, driver `run_censuses.sh`), `readme_audit.py` / `.json` / `.log` for all other numbers, and the mutation log; index in its `README.md` |

Dependencies: PARI 2.15.4 through `cypari2`, `gmpy2`, and `numpy` (brute force only). Square decisions are
exact integer tests. Floats appear only in height bounds, with explicit margins.

## Commands

```
python3 -m src.p02.extend 243/560 1147/5040 1100/63 7820/567 95/112 --height 60
python3 -m src.p02.extend 243/560 1147/5040 1100/63 7820/567 95/112 --triple 0,1,3 --box 4 --cross 1,3,4
python3 -m src.p02.extend 1 3 8 --height 40 --brute 2000          # regular check is automatic for k = 3, 4
python3 -m src.p02.extend 1 3 8 120 --height 100 --json /tmp/out.json
python3 -m src.p02.extend --bench                                  # points/second, ranks 4, 5, 6
python3 -m src.p02.mw 1 3 8                                        # MW data of one curve
bash results/P02/censuses/run_censuses.sh                          # the seed censuses (resumable)
python3 -u results/P02/censuses/readme_audit.py                    # every other number of this file
python3 tests/p02/test_extend.py -v
python3 tests/p02/test_extend.py --mutants                        # each review-r2 bug must be caught (~1 min)
```

Other CLI options: `--saturation N` (Bsat, default 1000), `--rand-seed`, `--max-effort` (ellrank,
default 3), `--no-isogeny`, `--max-points N` (the result is then uncertified), `--strict`,
`--check-triple all|sample|none`, `--cross-height`. `--cross` must name a triple other than the main
run's. `--json` writes strict JSON (no `Infinity`), atomically. The file holds the command line, the
result with its provenance, the cross-check and brute-force reports, `mismatch`, and the wall-clock
start, end and duration. The exit status is 1 if a cross-check finds a mismatch, and 2 for a usage error.

Python API: `res = extend(S, triple=(i,j,k) or None, height=B)` for an ellipsoid, or `L=...` for a box.
* `res.extensions` maps each x to an `Extension(x, v, t_index, height, zero_square)`.
* `res.certified` is true iff the rank is certified and the enumeration is complete.
* `res.radius` (alias `res.certified_radius`) is the certified coverage radius: B, or the box radius
  below, or +∞ for a certified rank 0. It is `None` unless `res.certified`.
* `res.region_radius` is the radius of the enumerated region inside the sub-coset P + 2⟨G, E_tors⟩
  (a lattice statement, always true, but a coverage claim only when certified). `res.bound` is the
  requested region.
* `res.coverage_statement()` and `res.assumptions()` give the claim and its assumptions in words.
* `res.as_json()` returns strict JSON with the full metadata: curve and MW data, the TripleMW
  parameters (`rand_seed`, `effort`, `max_effort`, `saturation_bound`, `isogeny_search`), the choice
  of triple, and the provenance (source commit, whether the engine files differ from it, SHA-256 of
  `extend.py` and `mw.py`, argv, versions of Python/PARI/cypari2/gmpy2/numpy, host, start time).

## Mathematics (full proofs in the `mw.py` docstring)

Model. For a triple {a,b,c} ⊂ S let D be the lcm of the denominators of ab, ac and bc. Then

    E_abc : Y² = (X + D²bc)(X + D²ac)(X + D²ab),   X = k x,  Y = D k y,  k = D²abc,  P = (0, D³abc).

This is an integral model of y² = (ax+1)(bx+1)(cx+1), with X + D²bc = D²bc(ax+1).

2-descent claim (verified here). For T ≠ O with x = X(T)/k:

    T ∈ P + 2E(Q)  ⇔  ax+1, bx+1, cx+1 are all rational squares (0 = 0² included).

The map φ(T) = (X−e₁, X−e₂, X−e₃) mod squares has kernel 2E(Q), and φ(P) = (bc, ac, ab). This gives the
claim at every non-2-torsion point. At the 2-torsion point x = −1/a (ax+1 = 0), the convention
φ = ((e₁−e₂)(e₁−e₃), e₁−e₂, e₁−e₃) = (bc(a−b)(a−c), c(a−b), b(a−c)) shows that the claim still holds,
with "0 is a square". So the triage statement is correct, and it extends to the 2-torsion points. The
test `test_claim_both_directions_on_box` checks both directions on every point of a small box, with all
torsion translates, on 6 curves covering ranks 0–4 and torsion Z/2×Z/2, Z/2×Z/4, Z/2×Z/6 and Z/2×Z/8.

Coset parametrisation. Suppose E(Q) = ⊕ Z Gᵢ ⊕ E_tors, and P = Σ pᵢGᵢ + t_P, where p and t_P are computed
by `TripleMW.coords` and verified by exact point arithmetic. Then

    P + 2E(Q) = { Σ vᵢGᵢ + t :  v ≡ p (mod 2),  t ∈ t_P + 2E_tors }.

The translates t_P + 2E_tors number |2E_tors|: 1, 2, 3 or 4 for Z/2×Z/2m with m = 1, 2, 3, 4. A term
"2·torsion" is therefore needed whenever m > 1, and the enumerator includes it. In the notation
P + 2Σnᵢ Gᵢ + 2s this is v = p + 2n. The engine's box is on v (|vᵢ| ≤ L). It is symmetric under T → −T,
so only lexicographically positive v are visited (x(T) = x(−T)). An n-box |nᵢ| ≤ L contains the v-box
|vᵢ| ≤ 2L − max|pᵢ|. If the generators found do not generate E(Q) (rank not certified, or a saturation
index), the same formula describes only the sub-coset P + 2⟨G, E_tors⟩.

Rank certification (A1). `ellrank(E, effort)` returns bounds r ≤ rank ≤ R and a list of independent
points. `TripleMW` raises the effort (up to `max_effort`, default 3, passing the points found) until it
has R points. If it still has fewer, it tries the known coset points P and T_y (y ∈ S outside the
triple). If there are still too few, it runs `ellrank` on every curve E′ of `ellisomat(E)`, cheapest
effort first. Isogenous curves have the same rank, so each upper bound R′ also bounds rank E(Q), and
`rank_upper` is the minimum over the class. Before its bound is used, each E′ must pass a sanity check of
PARI's output: a_p(E′) = a_p(E) at the first 30 odd primes of good reduction. Points of E′ are mapped to E
by an isogeny from `ellisomat(E′)` followed by an exactly computed isomorphism, and are checked to lie on
E. The rank is certified when the number of independent points reaches `rank_upper`. `setrand(rand_seed)`
precedes every `ellrank` call, so all of this is deterministic for a fixed PARI version and input. The
isogeny search is what certifies rank 1 on the T(2/23) family curve {521/92, −2100/11983, 11799/2084}
(torsion Z/2×Z/6): `ellrank` on E finds no point up to effort 3, and isogenous curve 7 (degree 6) gives
the generator (ĥ = 227.73).

2-saturation check (φ-rank). φ is injective on E(Q)/2E(Q), and E_tors/2E_tors has dimension 2. So
Λ = ⟨G, E_tors⟩ is 2-saturated (2Q ∈ Λ ⇒ Q ∈ Λ) iff dim_F₂ φ(Λ) = r + 2. `TripleMW` computes this
dimension with exact integer square tests, independently of `ellsaturation`, and raises if it is not
r + 2. With (A1) this proves that the index [E(Q) : Λ] is odd.

Coverage inequality. ĥ(Σ vᵢGᵢ + t) = vᵀHv, where H is the height-pairing matrix (PARI normalisation,
ĥ ≈ log max(|num X|, den X)).
* Box |vᵢ| ≤ Lᵢ. By Cauchy–Schwarz in the H inner product, |vᵢ| ≤ √((H⁻¹)ᵢᵢ · vᵀHv). So
  **ĥ(T) < (Lᵢ+1)²/(H⁻¹)ᵢᵢ for all i ⇒ T is in the box**. The box radius is
  minᵢ (Lᵢ+1)²/(H⁻¹)ᵢᵢ · (1 − 10⁻⁹). The weaker eigenvalue form, **ĥ(T) < λ_min(H)(L+1)² ⇒ |v|∞ ≤ |v|₂ < L+1**,
  is `radius_eig`. It is always ≤ the box radius, since (H⁻¹)ᵢᵢ ≤ 1/λ_min.
* Ellipsoid vᵀHv ≤ B. The engine enumerates it directly with the Fincke–Pohst square completion
  vᵀHv = Σ Rᵢᵢ(vᵢ + Σ_{j>i} Rᵢⱼ vⱼ)², computed at 256 bits. Every interval is widened by a relative
  10⁻⁹ plus an absolute 10⁻⁹, so the visited set contains the ellipsoid; the test
  `test_ellipsoid_visits_every_point_of_height_le_B` checks this on 4 curves. The region radius is B.
* Rank 0. The sub-coset is finite and is visited completely, so the region radius is +∞. It is a
  coverage claim only when rank 0 is certified.

The ellipsoid covers the same certified height with fewer points than the box. The ratio of their
volumes is V_r / (2^r √(det H · Πᵢ(H⁻¹)ᵢᵢ)) ≤ V_r/2^r, with V_r = π^{r/2}/Γ(r/2+1) the volume of the
unit r-ball. The bound V_r/2^r (0.31 at rank 4, 0.16 at rank 5, 0.08 at rank 6) is attained only for
diagonal H. On the benchmark curves below the box visits about 6× (rank 4), 19× (rank 5) and 46× (rank 6)
more points than the ellipsoid of the same radius.

Assumptions (listed in `ExtensionResult.assumptions()`):
1. **(A1) Rank certified**, as above. PARI's 2-descent upper bounds are trusted. Otherwise the result says
   `RANK UNCERTIFIED`, and there is no coverage claim.
2. **(A2) Saturation.** `ellsaturation(E, G, Bsat)` proves that the index [E(Q) : ⟨G, E_tors⟩] has no
   prime factor < Bsat (default 1000; recorded), and the φ-rank proves it again at p = 2. Primes ≥ Bsat
   are *not* excluded: no index bound is computed (see the open issues).
3. **(A3) Numerics.** PARI's canonical heights are trusted at 256 bits, and the radii carry the 10⁻⁹
   margins above.

A run that stops at `max_points` is incomplete. It says `ENUMERATION INCOMPLETE`, and it too makes no
coverage claim.

Default triple (`choose_triple_mw`). All triples of S are ranked by (effort-0 `ellrank` upper bound R,
"effort 0 already found R points" first, indices). A `TripleMW` is built for each in turn, and the first
one whose rank certifies is used. If none certifies, the first candidate is used, and the result says so
in `triple_choice` and in its assumptions. The low-rank preference only saves work, since heights on
different curves are not comparable. The choice is recorded in `as_json()["triple_choice"]`, with every
candidate tried.

Extension filter. For T in the region, x = X/k. The engine drops x = 0 (T = ±P) and x ∈ S. It keeps x iff
(A·num + B·den)·B·den is a perfect square for each remaining y, where A = yₙk_d, B = y_dkₙ and X = num/den.
This is exact: u/w is a square iff uw is. Every kept x is re-verified with an independent
Fraction/`isqrt` checker. An x with some y·x + 1 = 0 is kept and flagged `zero_square`, following the
frozen convention. `strict=True` drops such x, and it rejects an input S that itself contains a zero
square (ValueError). With `check_triple="all"` the three triple conditions are also re-tested on every
visited point, an exact run-time check of the 2-descent claim; the default "sample" re-tests every 64th
point.

## Results

Every row is certified (rank certified, complete enumeration) and was re-run for this revision. Each
row's source is named in its last column.

| input | triple (rank) | radius | points | extensions found (ĥ on that curve) | source |
|---|---|---|---|---|---|
| Gibbs 2016 seed 1 {243/560, 1147/5040, 1100/63, 7820/567, 95/112} | (0,1,3) (4) | 4000 | 268 678 (138 s) | **exactly** 196/45 (9.94), 38269/6480 (15.63) | `seed1_B4000.json` |
| seed 1 | (1,3,4) (4) | 4000 | 357 850 (101 s) | exactly the same two (8.42, 14.70); cross-check agrees | `seed1_B4000.json` |
| Gibbs 2016 seed 2 {7657/420, 480/91, 441/260, 425/1092, 191840/273} | (1,2,3) (4) | 4000 | 369 470 (188 s) | **exactly** 13/105 (5.86), 43953/39605 (14.12) | `seed2_B4000.json` |
| seed 2 | (0,1,2) (4) | 4000 | 298 063 (83 s) | exactly the same two (7.60, 16.44); cross-check agrees | `seed2_B4000.json` |
| seed 1, seed 2 | the same triples | 1000 | 16 807 / 22 367 and 23 093 / 18 628 (1.2–2.6 s each) | exactly the same pairs; cross-checks agree | `seed{1,2}_B1000.json` |
| Gibbs 1999 sextuple minus aᵢ, i = 1..6 | rank-3 triple (default) | 200 | 124–191 | exactly {aᵢ} in every case | `readme_audit.json` |
| {1, 3, 8, 120} | (0,1,2) (1) | 200 | 9 | exactly 777480/8288641 (16.76) | `readme_audit.json` |
| {1, 3, 8} | (0,1,2) (1) | 200 | 9 | 120, 777480/8288641, and 6 more (the rank is 1; one x per coset point) | `readme_audit.json` |
| Gibbs 2016 quadruple {81/1400, 5696/4725, 2875/168, 4928/3} | (0,1,2) (5) and (1,2,3) (7) | 80 | 416 / 786 | exactly the six extensions in `known.py` (heights up to 39.8 and 45.4) | `readme_audit.json`; test |
| DKP 2018 quadruple {11825/2016, 51200/693, 9163/92160, 497/990} | (0,1,2) (4) and (1,2,3) (5) | 80 | 172 / 467 | exactly the five extensions in `known.py` | `readme_audit.json`; test |

The seed runs (`run_censuses.sh`) used `--saturation 5000` and `--check-triple all`: the three triple
conditions were re-tested exactly on every one of the points. All four seed curves have torsion
Z/2×Z/2 and φ-rank 6 = r + 2. At radius 4000 the rate was 1.9–3.6k points/s (two jobs at once on the
shared VM): the X numerators there reach ~1700 digits. Each JSON file records the exact command line,
the provenance (commit `f404fd0` plus uncommitted engine files with SHA-256 `c395c228…` for `extend.py`
and `e081738a…` for `mw.py`), the TripleMW parameters and the wall-clock times; `SHA256SUMS` lists the
files' hashes.

**Claim** (`VERIFIED_FINITE_RESULT`, conditional on (A1)–(A3), with Bsat = 5000). For each Gibbs 2016 seed,
its two known sextuple extensions are the **only** x with S ∪ {x} Diophantine (0 accepted as a square)
whose point has ĥ ≤ 4000 on either named curve. So no third extension exists in that range that could
pair up into a septuple. The claim is conditional: (A2) is proven only for primes < 5000 (and at 2 by the
φ-rank), and the `ellrank` bound and the PARI heights are trusted. It is not a proof that no other
extension exists.

## Cross-checks

* (i) Another triple of the same S: `compare_results` computes, for every x found by run 1, its height
  on run 2's curve. If that height is ≤ radius₂, run 2 must also contain x, and symmetrically. It needs
  two different triples and two certified runs, and otherwise reports `agree = False` with a reason.
  This holds on seed 1, seed 2, {1,3,8,120} and a Gibbs 5-subset in the tests (radius 60), and on both
  seeds at radius 1000 and 4000 (`results/P02/censuses/`).
* (ii) Brute force over all x = p/q with |p|, q ≤ N: numpy sieve modulo 20160, 2431, 12673, 47027 and
  107113, then exact `isqrt`. It is independent of PARI and of `mw.py`. Both directions are compared:
  every engine x with max(|p|, q) ≤ N must be found by brute force, and every brute-force x in
  coverage must be found by the engine. All agree (`readme_audit.json`):

  | tuple | N | brute-force x (all in coverage, radius 40) |
  |---|---|---|
  | {1, 3, 8} | 2000 | 120 |
  | {3, 8, 120} | 3000 | 1, 429/2809 |
  | {−49/32, 57/224, 2/7} (Z/2×Z/4) | 2500 | −24/7, −2175/896 |
  | {−16/21, 15/14, 7/6} (Z/2×Z/6) | 1200 | −6/7 (zero square: 7/6·(−6/7) + 1 = 0), −910/1083, 624/847 |
  | {2, 4, 12} | 1000 | 420 |
  | {−16/21, 15/14, 7/6, −910/1083} | 3500 | −1680/3481, 624/847 (= the engine's full set at radius 40) |
* (iii) Regular extensions: d± for triples and e± for quadruples, derived again in `extend.py` and
  compared with `src/p02/regular.py`. The nonzero ones are always found when in coverage. e₋ = 0 of
  {1,3,8,120} is correctly excluded.
* `known.py`'s independent box reconstructions agree with the certified engine (table above).

## Performance (VM with 4 shared CPUs, Intel Xeon @ 2.80 GHz, load ≈ 2–3; one process; `python3 -m src.p02.extend --bench`)

Seed-1 triples (0,1,3) (rank 4), (0,1,2) (rank 5) and (0,3,4) (rank 6). Box |vᵢ| ≤ L. The ellipsoid
column uses the same certified radius (= the box's sharp radius). Point counts and radii are exact
reproductions; the times depend on the load (`readme_audit.json`, section `bench`).

| rank | L | box points | box s | box pts/s | radius (sharp) | radius (λ_min) | ellipsoid points | ell. s | ell. pts/s |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 2 | 18 | 0.00 | 25 767 | 17.87 | 11.24 | 6 | 0.00 | 15 534 |
| 4 | 4 | 200 | 0.00 | 43 023 | 49.65 | 31.22 | 41 | 0.00 | 42 035 |
| 4 | 6 | 882 | 0.03 | 27 317 | 97.31 | 61.20 | 162 | 0.00 | 50 481 |
| 4 | 8 | 2 592 | 0.15 | 17 295 | 160.86 | 101.16 | 439 | 0.01 | 40 988 |
| 4 | 10 | 6 050 | 0.52 | 11 622 | 240.29 | 151.12 | 961 | 0.03 | 32 232 |
| 5 | 2 | 81 | 0.00 | 67 262 | 14.14 | 10.00 | 7 | 0.00 | 17 230 |
| 5 | 4 | 1 250 | 0.02 | 69 126 | 39.27 | 27.77 | 75 | 0.00 | 56 335 |
| 5 | 6 | 7 203 | 0.16 | 43 823 | 76.96 | 54.43 | 401 | 0.01 | 77 906 |
| 5 | 8 | 26 244 | 0.90 | 29 082 | 127.22 | 89.98 | 1 388 | 0.02 | 70 645 |
| 5 | 10 | 73 205 | 3.60 | 20 331 | 190.05 | 134.41 | 3 801 | 0.07 | 58 443 |
| 6 | 2 | 108 | 0.00 | 53 735 | 14.96 | 7.04 | 5 | 0.00 | 11 269 |
| 6 | 4 | 4 000 | 0.11 | 36 164 | 41.56 | 19.56 | 122 | 0.00 | 46 557 |
| 6 | 6 | 37 044 | 1.85 | 20 045 | 81.46 | 38.34 | 906 | 0.02 | 54 905 |
| 6 | 8 | 186 624 | 15.34 | 12 166 | 134.66 | 63.38 | 4 072 | 0.09 | 43 106 |

The cost per point is one PARI `elladd` on rationals of about ĥ/2.3 digits, plus a few integer
multiplications and `gmpy2.is_square` calls, most of which reject at the residue test. Throughput
therefore falls with height: about 40–80k points/s at ĥ ≲ 100 (table above), 9–16k at ĥ ≈ 1000 and
2–3.6k at ĥ ≈ 4000 (the censuses, which also re-test the triple conditions on every point). The number
of coset points in the ellipsoid of radius B is about

    |C| · V_r · B^{r/2} / (2^{r+1} √Reg),

where |C| = |t_P + 2E_tors| is the number of torsion translates, V_r the volume of the unit r-ball and
Reg = det H: the lattice p + 2Zʳ has covolume 2ʳ, and the sign symmetry halves the count. For example,
seed 1 (0,1,3) at B = 4000 gives 268 756 against 268 678 counted, and the rank-6 curve at B = 800
gives 854 718 against 854 922 counted (`readme_audit.json`, sections `growth_formula` and
`rank6_B800`). **Always use the ellipsoid for certified work.** The box is kept because the brief asks
for it, and as a cross-check.

## Design sketch: C/numpy mod-p Mordell–Weil sieve (not implemented)

Goal: filter the lattice points v of the region *before* any exact point arithmetic, and keep full
soundness.

1. **Primes.** Take primes p ∤ 2·Δ(E)·num(k)·Π num(y)·den(y), over the y ∈ S \ {a,b,c}. PARI
   `ellgroup(E, p, 1)` gives E(F_p) ≅ Z/n₁ × Z/n₂ (n₂ | n₁) with generators. Replace them by a Smith basis:
   the triage prototype `mwsieve.py` shows that PARI's generators need not be one. Discrete logs
   ℓ_p: E(F_p) → Z/n₁ × Z/n₂ come from `elllog` or baby-step giant-step. Check the homomorphism on
   random relations such as ℓ(P + 2(G₁ − G₂)).
2. **Tables.** For each group element g, set ok_p[g] = True iff g = O, or x̄ = X(g)/k̄ satisfies
   (y·x̄ + 1 | p) ∈ {0, 1} for every remaining y. g = O must pass: then p divides the denominator of x, and
   the condition cannot be tested mod p. This is the only soundness subtlety. About 2^{−(k−3)} of the
   entries pass: 1/4 for quintuples, 1/8 for sextuples.
3. **Images.** Store c_p(v) = ℓ_p(P) + Σ vᵢ ℓ_p(Gᵢ) (+ ℓ_p(t)) as a pair of residues. In the innermost
   Fincke–Pohst loop vᵢ steps by 2, so c_p changes by the constant 2ℓ_p(G₁): one add and one conditional
   subtract per prime per point, with no big numbers anywhere.
4. **Filtering.** numpy version: for each outer (v₂..v_r), take the arithmetic progression of v₁. Compute
   the index vector (start + j·step) mod n for the first prime, gather ok_p, compress, and move to the
   next prime while survivors remain. Estimated 50–100 M candidate·prime evaluations per second per core.
   C version: bitset over the v₁-line, one bit per candidate, ANDed across 30–60 primes (64 candidates
   per word op), ≈ 10⁹ candidate·prime/s per core. The line bitset of prime p is periodic with period
   n_p/gcd(n_p, 2ℓ(G₁)), so it can be stamped from a precomputed pattern.
5. **Exact phase.** For every survivor, build T = Σ vᵢGᵢ + t with PARI and run the same exact test as
   `extend()`. After about 40 primes, false positives are ≈ (1/4)⁴⁰ ≈ 10⁻²⁴ per point for quintuples.
6. **Validation.** On the same region, the sieve must return exactly `extend()`'s extension set: identical
   sets on the seeds, the Gibbs subsets and random triples, plus a mutation test in which one ok-table
   entry is flipped for a known extension and the sieve must then lose it. Record in the coverage
   metadata the primes used, the table-construction checks and the survivor counts.
7. **Scale.** On the rank-6 bench curve, radius 800 is 0.85·10⁶ coset points (854 922; 83 s exact,
   `readme_audit.json`). The count grows like B³, so radius 1000 is ~1.7·10⁶ points and radius 4000 is
   ~1·10⁸. That is seconds to minutes of sieving, compared with
   hours to days for the exact enumerator at 2–10k points/s. The sieve does not change assumptions
   1–3; it only removes the exact-arithmetic bottleneck. A higher-level MW sieve (Bruin–Stoll, combining
   primes with smooth n_p to constrain v mod M) could go further for unbounded questions. It is not
   needed for height-bounded coverage.

## Open issues

* **No index bound.** Saturation is proven only below Bsat (1000 by default, 5000 in the censuses) and
  at p = 2 by the φ-rank. A complete certificate needs a lower bound λ₀ for ĥ on non-torsion points
  (Cremona–Prickett–Siksek) and the Hermite-constant index bound [E(Q):⟨G⟩] ≤ √(Reg(G)·γ_r^r/λ₀^r). This
  is not implemented, and PARI 2.15 has no ready-made routine. A naive point search cannot supply λ₀
  cheaply here. The gap between the naive height log max(|num X|, den X) of a point and ĥ depends on the
  model. On the engine's model of seed 1 (0,1,3) (105-digit discriminant) it is 36–38 for the
  generators G₀, G₁ and their multiples 7Gᵢ (ĥ(7G₀) = 144.3 against 181.9) and 24–26 for 20Gᵢ. On the
  minimal model (52-digit discriminant) it is 15–18 and 5.7–6.8 (`readme_audit.json`, section
  `height_gap`). The earlier "about 40" was the engine-model value. An index bound would need a proven
  bound (CPS), not these samples. Raising Bsat is cheap (`--saturation N`): on the rank-6 curve
  `ellsaturation` takes 0.30 s at Bsat = 1000, 1.1 s at 3000, 2.1 s at 5000 and 6.6 s at 10⁴, and the
  regulator does not change (`readme_audit.json`, section `saturation_timing`).
* Heights are per curve. The coverage of different triples is not comparable, and there is no
  conversion to the naive height of x (it would need an explicit Silverman/CPS height-difference
  bound).
* The `ellrank` upper bounds, `ellisomat` (sanity-checked by a_p) and the PARI heights are trusted.
  `ellrank` is randomised, but `TripleMW` calls `setrand(rand_seed)` before every call, so its output is
  deterministic for a fixed PARI version and input, whatever was computed earlier in the process. The
  LLL-reduced generators may differ between PARI versions; the extension set and the coverage
  statement do not depend on them.
* Some curves stay uncertified. The reviewer's random sample of 30 tuples had 3 uncertified runs on
  the triple it named. All 3 stay uncertified with the isogeny search. Each has `ellrank` bounds [4, 4]
  but only 3 independent points on E, and no isogenous curve supplies a 4th; an example is the triple
  {720/841, 2093/5046, −1157614634000/7076072564427} of the quintuple
  {−2/3, −7/6, 720/841, 2093/5046, −1157614634000/7076072564427}. The engine reports these runs with
  `NO COVERAGE CLAIM`, and in all 3 tuples the default triple certifies (`readme_audit.json`, section
  `reviewer_uncertified_cases`). `ellheegner` (rank 1 only) is not used: on the T(2/23) curve
  (11-digit conductor) it did not finish within a 300 s alarm, while the isogeny search took about 2 s
  (sections `family_T2_23` and `ellheegner_T2_23`).
* The known quintuples tested here (Gibbs 1999 subsets, both Gibbs 2016 seeds) have no extensions beyond
  the published ones up to the radii above. This is a `VERIFIED_FINITE_RESULT` conditional on
  (A1)–(A3), not a proof.
* The exact enumerator is the bottleneck above ĥ ≈ 1000 at rank ≥ 5; see the sieve design above.

## Review history

Adversarial review r2 of the engine (findings F1–F12) was fixed as follows. Each code fix has a
regression test that fails when the bug is re-introduced: `python3 tests/p02/test_extend.py --mutants`
applies 16 such mutations to a temporary copy of `src/p02`, and all 16 are caught
(`results/P02/censuses/test_extend_mutants.log`).
* F1 (critical): an uncertified rank-0 run reported radius = ∞. Now the coverage radius is `None` unless
  the rank is certified and the run complete, `box_radius` returns (0, 0) for an uncertified rank unless
  `lattice_only=True`, and the isogeny-class search certifies the reviewer's curve T(2/23). With it, the
  6 extensions the review found missing (ĥ 910.9 and 3643.6) are found at radius 4000
  (`readme_audit.json`, section `family_T2_23`).
* F2: the coverage statement and radius were unconditional. Now there is `NO COVERAGE CLAIM` for
  uncertified or incomplete runs, and `requested_bound`, `region_radius` and `certified_radius` are
  separate fields.
* F3: `choose_triple` ranked on `r_lower == R`. It now ranks on the number of points found, and uses
  the first candidate whose `TripleMW` certifies.
* F4: the quadruple rows had stale point counts (422/782, 176/448); they are 416/786 and 172/467.
* F5: the finite results had no artifacts. Now `as_json()` records the provenance, and
  `results/P02/censuses/` holds the stored runs, logs and command lines. The claim is labelled
  conditional on (A1)–(A3).
* F6: `strict=True` accepted an input with a zero square. It now raises ValueError; the brute force
  raises a clear error instead of a bare assert.
* F7, F8, F11: the volume ratio, the point-count formula and the height gap are corrected above.
* F9: numpy integers are accepted as a box, the JSON is strict, the CLI gives usage errors, and
  identical triples are rejected in cross-checks.
* F10: tests added for all of the above (25 → 41 tests).
* F12: the `src/p02/__init__.py` docstring lists `mw` and `extend` and their dependencies.
