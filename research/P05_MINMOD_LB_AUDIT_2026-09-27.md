# Audit of Theorem LB (P05 minimum-modulus lower bound), 2026-09-27

Target: `research/P05_MINMOD_LOWER_BOUND_2026-09-27.md` §A, the claim that every IRDCS of [1, n] has
M ≤ λ(n+1) + 2.16 with λ = (2√10 − 4)/9. Artifacts: `results/P05/minmod_lower_bound/`. The audit scripts are in
`results/P05/minmod_lower_bound/audit/`.

**Verdict: SOUND.** The theorem is true as stated. The analytic proof for n ≥ 376 is correct. I re-derived every
step independently and found no mathematical error. The small-n computer part has an **implementation bug**
(medium severity): for 23 values of n ≤ 376 the repo's certificate was checked at the wrong M′. My independent exact
checker covers every n in 2..600 at the correct M′, so the gap is closed. The fix still needs to go into
`verify_lb.py`, and `small.log` needs regenerating.

## Step-by-step verdicts (analytic part, N = n + 1 ≥ 377)
| Step | Verdict | Notes |
|---|---|---|
| Lemma 1 (weak duality) | OK | An IRDCS partitions [1,n], so Σw = Σ over classes ≤ Σ z_{m(class)}. Distinct moduli and z ≥ 0 give ≤ Σ_{m=M}^{n−1} z_m. A class with m ≥ n hits at most 1 point, so it is excluded by definition. Every class has m ≤ n−1, because a + m ≤ n. |
| Lemma 2, h = 2 | OK | a + (N − a − m) = N − m. Also 3m ≥ a + 2m ≥ N. |
| Lemma 2, h = 3 | OK | a + K + (N − a − 2m) = N − 2m + K. Also 4m ≥ N, and 2m ≤ n − 1 because a ≥ 1. |
| Lemma 2, h = 4 | OK | a + s₁ + (N − s₂) + (N − z) = 2N − 4m, checked with sympy. Also 3m ≤ n − 1. |
| h ≥ 5 excluded | OK | This needs 4m ≤ n − 1. But 4M* ≥ 4(1/3 − d*)N = 1.0331N > N − 2. *Wording:* it follows from d < d* < 1/12, not from "d ≤ 1/7" as the text suggests. |
| M*, range of d | OK (tight) | d* − d ∈ (2.16/N, 3.16/N]. d ≥ 1/15 ⟺ 3.16/N ≤ d* − 1/15 = 0.0083827. This holds for N ≥ 377 and fails for N = 376 (0.0084043), so the threshold N ≥ 377 is exactly right. Checked exactly with sympy. |
| Case m < N/3 | OK | Pairs are impossible because 3m < N. Quads and triples are the only classes left. T − Q = 2m − N + K + Θ ≥ N(1/4 − 7d/4) − 1, and this is > 0 because d < d* gives a coefficient of 0.1187 (d ≤ 1/7 alone would give only ≥ −1; same wording point as above). T(N/3) ≥ N(7/12 − 11d/4) − 1 > 0. |
| Case m ≥ N/3 (including m = N/3 exactly) | OK | Quads need 3m ≤ N − 2, so they are impossible. Triples (possible for m ≤ (N−2)/2) are dominated because P − T = m − K + Θ ≥ N(5d/4 − 1/12) ≥ 0 for d ≥ 1/15. So z = max(0, P) is admissible. m = N/3 falls in this case consistently. |
| Choice of κ, θ | OK | sympy confirms that (κ, θ) = ((1−d)/2, 1/12 + 3d/4) is the stationary point of the continuous certificate. |
| Σ T ≤ ∫_{M*−1}^{N/3} T | OK | T is decreasing and linear. The sum stops at ⌈N/3⌉ − 1 ≤ N/3, and T > 0 on that tail. The exact integral with K = κN is (dN+1)(cN+1), where c = 7/12 − 7d/4. The claimed bound exceeds it by exactly 1 (slack). K ≤ κN is used in the correct direction. |
| Σ P⁺ ≤ ∫_{N/3−1}^{N−2Θ} P | OK | P⁺ is nonincreasing, and extending the lower limit is valid because t₀ = (5/6 − 3d/2)N > N/3. The closed form matches exactly. Negative P is handled by the ⁺. |
| Σ G = K(N − K) | OK | Valid for an integer K with 1 ≤ K ≤ N/2. Checked exhaustively for N ≤ 200. The bound K(N−K) ≥ κ(1−κ)N² − dN − 1 is correct (monotone, since K ≥ κN − 1 and both are ≤ N/2). nΘ ≤ θN² is fine. |
| F(d) and the final algebra | OK | C ≥ N²F(d) − N(13/12 − 5d/4) − 7/2, with F = 1/24 − 7d/12 + 3d²/8 = (3/8)(d*−d)(d₂−d). sympy confirms this identity exactly. The slope bound gives F ≥ (√10/6)(d*−d). |
| Margin 0.0551N − 3.5 | OK (cosmetic) | The exact constant is √10/6·2.16 − 13/12 = 0.0550866…, which is slightly *less* than the printed 0.0551. The positivity threshold is still 3.5/0.0550866 = 63.54, so N ≥ 64 is correct. Suggest writing "> 0.0550N − 3.5". |
| Equivalent form for L(M) | OK | (M − 2.16)/λ − 1 = 3.871708M − 9.3629 > 3.8717M − 9.37. |

## Small n and the computer checks
* **Bug (medium): `verify_lb.m_prime` is wrong when its bracket straddles an integer.** It encloses λN + 2.16 in
  [lo, hi) and, when ⌊lo⌋ ≠ ⌊hi⌋, returns ⌊hi⌋ + 1. That is the unsafe direction: if the true value is below ⌊hi⌋,
  the correct M′ is ⌊hi⌋, and certifying non-existence at ⌊hi⌋ + 1 proves only M ≤ ⌊hi⌋, not the theorem's bound.
  - Against a 60-digit mpmath reference, m_prime returns exact + 1 for 12,444 of the N in [3, 200000].
  - For 23 n in [2, 376] this happens: n = 6, 33, 37, 64, 68, 95, 99, 126, 130, 157, 184, 188, 215, 219, 246, 250,
    277, 281, 308, 335, 339, 366, 370. For these n, `small.log` certifies a weaker statement than the one claimed. For
    example, at n = 6 the true value is λ·7 + 2.16 = 3.968, so M′ = 4, but the log uses M′ = 5.
  - `--analytic` is affected the same way at 164 N in [377, 3000]. That mode is only a numerical cross-check, and the
    analytic proof does not depend on it.
  - **Fix:** compute ⌊λN + 2.16⌋ exactly, for example by testing 225k − 486 + 100N ≤ 50√10·N by squaring (as
    `audit_exact.floor_lamN_plus` does). Then regenerate `small.log`.
* **The independent exact checker (`audit_exact.py`) covers the gap.** For every n in 2..600 it computes the exact M′
  and builds exactly the proof's tent: K = ⌊(1−d)N/2⌋, Θ = (1/12 + 3d/4)N. It takes z_m as the true maximum of Σw
  over all classes with ≥ 2 hits, in exact arithmetic, and cross-checks it against a literal Fraction evaluation for
  some n.
  - Results: n = 2, 3, 4 are vacuous. For all 596 n in 5..600 the proof's own tent gives a positive certificate. No
    search was needed and there were **0 failures**.
  - The smallest certificate is 25/3 (n = 6). At the proof's boundary: n = 376 gives 474.3 and n = 377 gives 424.
    This includes all 23 n above.
* The repo's `verify_lb.py --analytic 377 3000` gives 0 failures, and `--small 120` gives 0 failures. With the exact
  M′ patched in, `analytic_exactMp.py 377 3000` also gives 0 failures.
* **Soundness sanity check (`audit_sanity.py`).**
  - All 19 covers in `certs/` and all 36 in `certs51/` are valid IRDCS by the literal definition, and each satisfies
    M ≤ ⌊λN + 2.16⌋.
  - For the 30 covers with n ≤ 80, a full search over (K, Θ) finds best certificate value 0: nothing is certified,
    as required. The Θ candidates were 0, s/h and all pairwise intersections.
* **Emanuel's table.** CP-SAT (1 worker, all moduli ≥ M, modulus M used) gives L(M) = 11, 17, 18, 22, 26, 30, 34 for
  M = 3..9. This matches the table exactly, and every value is ≥ the Theorem LB bound.

## Scripts (`results/P05/minmod_lower_bound/audit/`)
* `audit_symbolic.py`: an independent sympy check of every identity and inequality above.
* `audit_exact.py` (log in `audit_exact.log`): the exact checker for n ≤ 600, with exact M′.
* `check_floor.py`: checks the exact floor against mpmath and lists the N where `m_prime` is wrong.
* `analytic_exactMp.py`: the repo's analytic mode with the exact M′.
* `audit_sanity.py` (log in `audit_sanity.log`): the cover and Emanuel-table checks.

## Recommended edits to the target note
1. Fix `m_prime` and regenerate `small.log`, or cite `audit_exact.py` for n ≤ 375.
2. Say that 4M* > n − 1, T − Q > 0 and T(N/3) > 0 use d < d* (< 1/12), not d ≤ 1/7.
3. Change "0.0551N" to "0.0550N" (or keep the exact constant).

## Follow-up (same day, orchestrating session)
The recommended fix was applied: `verify_lb.m_prime` now uses the exact squared test; it matches
`audit_exact.floor_lamN_plus(N) + 1` for every N in [2, 200000] (0 mismatches). `small.log` was regenerated
(`verify_lb.py --small 376`: 0 failures, about 58 s) and `verify_lb.py --analytic 377 3000` gives 0 failures
(`analytic_fixed.log`). The margin in the note now reads 0.05508…·N.
