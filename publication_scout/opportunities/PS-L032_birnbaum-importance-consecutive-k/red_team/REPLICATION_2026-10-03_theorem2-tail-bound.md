# Independent replication: PS-L032 Theorem 2 tail bound (`verify/exact_threshold.py`) (2026-10-03)

**Claim attacked:** the tail bound in `work/PS-A01_birnbaum_234/verify/exact_threshold.py` is sound. The bound is the
Part 2 certificate that (2.34) fails for every n >= N', and with the exact scan of [N_k, N') it gives the sharp
thresholds of Theorem 2 for 3 <= k <= 40 under both first-half readings (F) and (C).

**Verdict: reproduced, not refuted.** I found no error. The derivation of the bound is correct, every certified
constant agrees, and an independent exact scan reproduces all 76 threshold rows.

**Caveat: this is correlated evidence.** The replicator is the same model family as the discovery agent. I read the
project's written spec (PROOF_DRAFT §2–4 and the docstring) and its certificate values, but not its algorithms, and the
bound formula is the natural one either agent would derive. Agreement here is weaker evidence than review by a human or
by a different system.

## 1. Re-derivation of the bound (by hand)
Write a = e(i−1), b = e(n−i), c = e(j−1) and d = e(n−j), where N(m) = C1 φ^m (1 + e(m)). Then
Δ(n) = (P_n(i) − P_n(j))/(C1² φ^{n−1}) = (1+a)(1+b) − (1+c)(1+d) = a + b + ab − c − d(1+c),
so Δ ≤ −c + |a| + |b| + |a||b| + |d|(1+|c|).

The envelope |e(m)| ≤ D r^m then gives exactly the project's B(n): the |a||b| term becomes D² r^{n−1}, and the last
term becomes D r^{n−j}(1 + D r^{j−1}).

For i = ⌊n/2⌋, the exponents i−1, n−i = ⌈n/2⌉ and n−1 are non-decreasing in n, and r < 1. So B is non-increasing, and
a single check B(N') < e(t*k) covers all n >= N'.

The witness is admissible:
* i = ⌊n/2⌋ ≤ ⌈n/2⌉, so it is in the first half under both readings;
* i > j, because n >= 2j+3;
* the scope condition k < n/2 holds.

The Binet expansion is valid for every m >= 0 because the numerator degree k−1 is below the denominator degree k. The
failure is strict (I_n(i) < I_n(j)), so it violates i ≻c j under either strictness reading.

## 2. Independent computation (different libraries, language and algorithm)

### `tail_mp.py`: rigorous constants without python-flint/Arb
* **Roots.** numpy seeds, refined by Newton in mpmath. The enclosure is rigorous by **Smith's theorem**: the radius is
  k|ψ(z_i)| / |Π(z_i − z_j)|, evaluated in `mpmath.iv` interval arithmetic with a hand-written complex-rectangle layer.
  The program asserts that the disks are pairwise disjoint and that the k−1 non-φ disks lie inside the unit circle.
* **φ.** Bracketed by an exact-integer sign change of ψ at rationals.
* **Binet coefficient.** The closed form C(y) = y(y−1)/((k+1)y − 2k), obtained from Φ' = (y−1)ψ'. The project uses
  y^k/ψ'(y). The closed form is cross-checked against N(m) for m < 3k.
* **Result.** D_up, r_up, the certified sign of e(tk), t*, and N' come out identical to the certificates for all
  **76/76 rows**: k = 3..40 under each of the two readings (`compare_certs.log`), and D_up, r_up agree to 1e-12.
* **Margins.** The tightest margin is log10(B(N')/e_lo) = −0.0085, which is a certified strict inequality. A tighter
  per-root envelope Σ|d_j||y_j/φ|^m gives N' smaller by 0–12, so the project's N' is conservative.

### `scan.mjs`: exact scan in Node BigInt
* **Method.** A left-to-right *running maximum* of P(j) over admissible j = tk+1 < i; failure iff P(i) ≤ max. The
  project uses suffix minima. A brute-force double loop on 2^{n−1}I_n directly cross-checks every n ≤ 400 (13,525
  cases each reading, 0 disagreements).
* **Coverage.** Every n in [2k+1, N'+300] for k = 3..40 under both readings: 53,564 n per reading.
* **Result.** Failing sets match Theorem 2 exactly (`compare_scan.log`, 76/76 rows, 0 mismatches):
  * (F): {n >= N_k}, except k = 11: {256} ∪ [270, ∞);
  * (C): k = 3: {65} ∪ [71, ∞); k = 11: {255..257} ∪ [270, ∞).
  * N_k, the gap counts and the gap lists all agree.

## 3. Negative controls and boundary tests (`controls.py`, `ties.py`)
1. **k = 2** (out of scope; Yao Lemma 1(ii) says (2.34) holds). There are 0 failures in 556,143 (n, t) cases for
   n ≤ 1500, both readings.
2. **The bound holds against exact gaps.** For k ∈ {3..12, 20, 40} and every n in [2j+3, N'+300] (3,708 pairs):
   * 0 violations of Δ ≤ −e(j−1) + B(n);
   * Δ < 0 at every n >= N'.
3. **Mutation: drop |a| + |b| from B.** The "bound" is then violated 141–160 times per k, so check 2 can detect a wrong
   bound.
4. **Mutation: t = 2.** e(2k) < 0 for every tested k, and the tail search never certifies, so there is no false
   certificate.
5. **Strictness of ≻c.** Over 88,128 (k, reading, n) cases, the strict and non-strict readings give the same failure
   set. There are 0 exact ties.

## 4. Issues (none fatal)
* **Pick of the maximal modulus.** `exact_threshold.py` picks r by `max(..., key=float(upper))`. This is a float key on
  ball endpoints. It is harmless here, because the maximal-modulus roots are a conjugate pair with identical balls and
  my rigorous r_up agrees. Strictly, though, the code should take the max of the upper bounds in Arb.
* **Monotonicity of B.** It is used but not asserted in code. It holds analytically (§1), and I checked it numerically
  over 200 n past N' for every k.
* **The margin is thin for some k** (B(N')/e ≈ 0.98). This is still a certified strict inequality, since both sides are
  outward-rounded intervals.
* **Not checked.**
  * The source wording of (2.34) in Chang–Chen–Hwang 2002 (paywalled). I relied on the frozen statement in the README.
  * The PARI/GP re-verifier, because gp is not installed.

## 5. Compute
About 2 min 10 s for `tail_mp.py`, 20 s for the scans, 84 s for the controls and 35 s for the ties check, all on one
core: under 5 CPU-min in total.
