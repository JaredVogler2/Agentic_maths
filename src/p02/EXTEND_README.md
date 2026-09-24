# P02 extension engine (`extend.py`, `mw.py`)

This engine takes a rational Diophantine k-tuple S (k ≥ 3) and finds the x with S ∪ {x} a Diophantine
(k+1)-tuple. It returns them **with a coverage certificate**: every such x whose point on the curve of a
chosen triple has canonical height ≤ `radius` is in the output. The assumptions behind this claim are
listed below and are recorded in every result.

| file | role |
|---|---|
| `src/p02/mw.py` | the curve E_abc, the 2-descent claim (proof in the docstring), Mordell–Weil data (PARI `ellrank`, `elltors`, `ellsaturation`, LLL), exact coordinates in the MW basis, height radii, and the coset enumerators (box and ellipsoid) |
| `src/p02/extend.py` | `extend()`, the engine; `choose_triple()`; three independent cross-checks: `compare_results`/`cross_check` (another triple), `brute_force_extensions`/`brute_force_check` (all x = p/q with \|p\|, q ≤ N), `regular_check` (d± and e±); `bench()`; CLI |
| `tests/p02/test_extend.py` | 25 tests (`python3 tests/p02/test_extend.py`, about 30 s on the loaded VM) |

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
python3 tests/p02/test_extend.py -v
```

Python API: `res = extend(S, triple=(i,j,k) or None, height=B)` for an ellipsoid, or `L=...` for a box.
`res.extensions` maps each x to an `Extension(x, v, t_index, height, zero_square)`. `res.as_json()` gives
the full metadata. `res.certified` means the rank is certified and the enumeration is complete.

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
|vᵢ| ≤ 2L − max|pᵢ|.

Coverage inequality. ĥ(Σ vᵢGᵢ + t) = vᵀHv, where H is the height-pairing matrix (PARI normalisation,
ĥ ≈ log max(|num X|, den X)).
* Box |vᵢ| ≤ Lᵢ. By Cauchy–Schwarz in the H inner product, |vᵢ| ≤ √((H⁻¹)ᵢᵢ · vᵀHv). So
  **ĥ(T) < (Lᵢ+1)²/(H⁻¹)ᵢᵢ for all i ⇒ T is in the box**. The reported `radius` is
  minᵢ (Lᵢ+1)²/(H⁻¹)ᵢᵢ · (1 − 10⁻⁹). The weaker eigenvalue form, **ĥ(T) < λ_min(H)(L+1)² ⇒ |v|∞ ≤ |v|₂ < L+1**,
  is reported as `radius_eig`. It is always ≤ `radius`, since (H⁻¹)ᵢᵢ ≤ 1/λ_min.
* Ellipsoid vᵀHv ≤ B. The engine enumerates it directly with the Fincke–Pohst square completion
  vᵀHv = Σ Rᵢᵢ(vᵢ + Σ_{j>i} Rᵢⱼ vⱼ)², computed at 256 bits. Every interval is widened by a relative
  10⁻⁹ plus an absolute 10⁻⁹, so the visited set contains the ellipsoid; the test
  `test_ellipsoid_visits_every_point_of_height_le_B` checks this on 4 curves. Here `radius` = B. For the
  same certified radius the ellipsoid visits 5–46× fewer points than the box: about 6× at rank 4, 19× at rank 5 and 46× at rank 6 (table below).

Assumptions (listed in `ExtensionResult.assumptions()`):
1. **Rank certified.** The rank counts as certified when `ellrank`, at effort raised up to 3 and passing the
   points already found, returns r independent points and an upper bound equal to r. If `ellrank` finds
   too few points, P and the points of the other tuple elements are tried as extra generators. Otherwise
   the result says `RANK UNCERTIFIED` and makes no completeness claim. PARI's 2-descent upper bound is
   trusted.
2. **Saturation.** `ellsaturation(E, G, Bsat)` proves that the index [E(Q) : ⟨G, E_tors⟩] has no prime
   factor < Bsat (default 1000; recorded). Primes ≥ Bsat are *not* excluded: no index bound is computed
   (see the open issues).
3. **Numerics.** PARI's canonical heights are trusted at 256 bits, and the radii carry the 10⁻⁹ margins
   above.

Extension filter. For T in the region, x = X/k. The engine drops x = 0 (T = ±P) and x ∈ S. It keeps x iff
(A·num + B·den)·B·den is a perfect square for each remaining y, where A = yₙk_d, B = y_dkₙ and X = num/den.
This is exact: u/w is a square iff uw is. Every kept x is re-verified with an independent
Fraction/`isqrt` checker. An x with some y·x + 1 = 0 is kept and flagged `zero_square`, following the
frozen convention; `strict=True` drops it. With `check_triple="all"` the three triple conditions are also
re-tested on every visited point, an exact run-time check of the 2-descent claim; the default "sample"
re-tests every 64th point.

## Results (all certified: rank certified, saturation < 1000, complete enumeration)

| input | triple (rank) | radius | points | extensions found (ĥ on that curve) |
|---|---|---|---|---|
| Gibbs 2016 seed 1 {243/560, 1147/5040, 1100/63, 7820/567, 95/112} | (0,1,3) (4) | 4000 | 268 678 (130 s) | **exactly** 196/45 (9.94), 38269/6480 (15.63) |
| seed 1 | (1,3,4) (4) | 4000 | 357 850 (92 s) | exactly the same two; cross-check agrees |
| Gibbs 2016 seed 2 {7657/420, 480/91, 441/260, 425/1092, 191840/273} | (1,2,3) (4) | 4000 | 369 470 (180 s) | **exactly** 13/105 (5.86), 43953/39605 (14.12) |
| seed 2 | (0,1,2) (4) | 4000 | 298 063 (75 s) | exactly the same two; cross-check agrees |
| Gibbs 1999 sextuple minus aᵢ, i = 1..6 | rank-3 triple (default) | 200 | 124–191 | exactly {aᵢ} in every case |
| {1, 3, 8, 120} | (0,1,2) (1) | 200 | 9 | exactly 777480/8288641 (16.76) |
| {1, 3, 8} | (0,1,2) (1) | 200 | 9 | 120, 777480/8288641, and 6 more (the rank is 1; one x per coset point) |
| Gibbs 2016 quadruple {81/1400, 5696/4725, 2875/168, 4928/3} | (0,1,2) (5) and (1,2,3) (7) | 80 | 422 / 782 | exactly the six extensions in `known.py` (heights up to 39.8 and 45.4) |
| DKP 2018 quadruple {11825/2016, 51200/693, 9163/92160, 497/990} | (0,1,2) (4) and (1,2,3) (5) | 80 | 176 / 448 | exactly the five extensions in `known.py` |

Seed runs at radius 1000 took 1–2.3 s each (16.8k–23.1k points). At radius 4000 the rate was
2–4k points/s: the X numerators there reach ~1700 digits. For the almost-septuple programme, this means the two known sextuple
extensions of each Gibbs 2016 seed are the **only** ones with ĥ ≤ 4000 on the named curves, under
assumptions 1–3. So no third extension exists in that range that could pair up into a septuple.

## Cross-checks

* (i) Another triple of the same S: `compare_results` computes, for every x found by run 1, its height
  on run 2's curve. If that height is ≤ radius₂, run 2 must also contain x, and symmetrically. This
  holds on seed 1, seed 2, {1,3,8,120} and a Gibbs 5-subset in the tests (radius 60), and on both seeds
  at radius 1000 and 4000.
* (ii) Brute force over all x = p/q with |p|, q ≤ N: numpy sieve modulo 20160, 2431, 12673, 47027 and
  107113, then exact `isqrt`. It is independent of PARI and of `mw.py`. Both directions are compared:
  every engine x with max(|p|, q) ≤ N must be found by brute force, and every brute-force x in
  coverage must be found by the engine. All agree:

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

## Performance (VM with 4 shared CPUs at load ≈ 5; one process; `python3 -m src.p02.extend --bench`)

Seed-1 triples (0,1,3) (rank 4), (0,1,2) (rank 5) and (0,3,4) (rank 6). Box |vᵢ| ≤ L. The ellipsoid
column uses the same certified radius (= the box's sharp radius).

| rank | L | box points | box s | box pts/s | radius (sharp) | radius (λ_min) | ellipsoid points | ell. s | ell. pts/s |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 4 | 200 | 0.00 | 48 585 | 49.65 | 31.22 | 41 | 0.00 | 46 667 |
| 4 | 6 | 882 | 0.03 | 29 102 | 97.31 | 61.20 | 162 | 0.00 | 58 224 |
| 4 | 8 | 2 592 | 0.14 | 18 290 | 160.86 | 101.16 | 439 | 0.01 | 46 537 |
| 4 | 10 | 6 050 | 0.50 | 12 031 | 240.29 | 151.12 | 961 | 0.03 | 37 045 |
| 5 | 4 | 1 250 | 0.01 | 83 715 | 39.27 | 27.77 | 75 | 0.00 | 69 719 |
| 5 | 6 | 7 203 | 0.15 | 48 238 | 76.96 | 54.43 | 401 | 0.00 | 90 988 |
| 5 | 8 | 26 244 | 0.87 | 30 174 | 127.22 | 89.98 | 1 388 | 0.02 | 64 256 |
| 5 | 10 | 73 205 | 3.47 | 21 078 | 190.05 | 134.41 | 3 801 | 0.06 | 65 127 |
| 6 | 4 | 4 000 | 0.10 | 41 346 | 41.56 | 19.56 | 122 | 0.00 | 50 639 |
| 6 | 6 | 37 044 | 1.80 | 20 538 | 81.46 | 38.34 | 906 | 0.01 | 62 299 |
| 6 | 8 | 186 624 | 15.17 | 12 302 | 134.66 | 63.38 | 4 072 | 0.07 | 54 772 |

The cost per point is one PARI `elladd` on rationals of about ĥ/2.3 digits, plus a few integer
multiplications and `gmpy2.is_square` calls, most of which reject at the residue test. Throughput
therefore falls with height: about 60–90k points/s at ĥ ≲ 100, about 10–20k at ĥ ≈ 1000, and a few
thousand at ĥ ≈ 4000. The number of points grows like B^{r/2}/(2^{r+1}√Reg). **Always use the
ellipsoid for certified work.** The box is kept because the brief asks for it, and as a cross-check.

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
7. **Scale.** On the rank-6 bench curve, radius 800 is 0.86·10⁶ coset points (95 s exact). The count
   grows like B³, so radius 1000 is ~1.7·10⁶ points and radius 4000 is ~1·10⁸. That is seconds to
   minutes of sieving, compared with hours to days for the exact enumerator at 2–10k points/s. The sieve does not change
   assumptions 1–3; it only removes the exact-arithmetic bottleneck. A higher-level MW sieve (Bruin–Stoll,
   combining primes with smooth n_p to constrain v mod M) could go further for unbounded questions. It is
   not needed for height-bounded coverage.

## Open issues

* **No index bound.** Saturation is proven only below Bsat = 1000. A complete certificate needs a lower
  bound λ₀ for ĥ on non-torsion points (Cremona–Prickett–Siksek) and the Hermite-constant index bound
  [E(Q):⟨G⟩] ≤ √(Reg(G)·γ_r^r/λ₀^r). This is not implemented, and PARI 2.15 has no ready-made routine.
  For these curves the gap between naive and canonical height is about 40 (for example ĥ(7G) = 144.3
  while log max(|num|, den) of X is 181.9), so a naive point search cannot give λ₀. Raising Bsat is
  cheap: for the rank-6 curve `ellsaturation` takes 0.26 s at 1000, 1.0 s at 3000 and 6.5 s at 10⁴
  (`--saturation N`).
* Heights are per curve. The coverage of different triples is not comparable, and there is no
  conversion to the naive height of x (it would need an explicit Silverman/CPS height-difference
  bound).
* The `ellrank` upper bound and the PARI heights are trusted. ellrank is randomised. `TripleMW` calls
  `setrand(1)` first, so its output is deterministic for a fixed PARI version and input, whatever
  was computed earlier in the process. The LLL-reduced generators may differ between PARI versions,
  and the extension set and the coverage statement do not depend on them.
* The known quintuples tested here (Gibbs 1999 subsets, both Gibbs 2016 seeds) have no extensions beyond
  the published ones up to the radii above. This is a VERIFIED_FINITE_RESULT under assumptions 1–3, not a
  proof.
* The exact enumerator is the bottleneck above ĥ ≈ 1000 at rank ≥ 5; see the sieve design above.
