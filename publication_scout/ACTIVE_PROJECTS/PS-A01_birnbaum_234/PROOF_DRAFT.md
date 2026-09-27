# PROOF_DRAFT — conjecture (2.34) fails for every k ≥ 3

**Status:** `PROOF_DRAFT` (agent-written 2026-09-27; revised the same day after the red-team report
`RED_TEAM/PS-A01_RED_TEAM.md`, which found no fatal error; not checked by a human). The computational checks in
`verify/` support every lemma for 3 ≤ k ≤ 60, but only Theorem 2 depends on computation.

**Revision log (red-team findings addressed):**
* (1) both first-half conventions are treated;
* (6) k = 2 is out of the conjecture's scope and is credited as known;
* (7)–(9) the Galois step is replaced by an explicit formula; simplicity of the roots and conjugate symmetry are
  stated;
* (10) Theorem 2 makes Theorem 1 effective for k ≤ 40;
* (11) Theorem 1′ covers the narrow reading;
* (12) the magnitude notions are defined;
* (13) notation was changed and citation locations were corrected;
* (14) standard ingredients are credited as standard.

## 0. Statement, scope, conventions

Linear consecutive-k-out-of-n:F system (Lin/Con/k/n:F). There are n components in a line, i.i.d. with reliability p,
q = 1 − p, and the system fails iff at least k consecutive components fail. R(m) is the reliability of such a system of
m components (R(m) = 1 for m < k). I_n(i) = ∂R_n/∂p_i is the Birnbaum importance (BI).

Source: Q. Yao, PhD dissertation, University of Tennessee (2011), read in full. The details used here:
* §1.1, p. 3: i ≻c j iff I_n(i) > I_n(j) at p = 1/2. The definition is recalled there from Chang, Chen & Hwang (2002).
* Ch. 2 preamble, p. 10: the "first half" convention, stated as "i ≤ ⌈n/2⌉ … i.e., n ≥ 2i".
* p. 15: the patterns of Ch. 2 concern 2 < k < n/2, "because the BI patterns for the cases of k ≤ 2 or n ≤ 2k have been
  completely identified".
* §2.3.2, (2.34): i ≻c tk + 1 for i > tk + 1 and t ≥ 2. Yao, p. 39, adds that (2.34) is made for p = 1/2 only and may
  "hold for all segments", so t is unbounded.

**Two readings of "first half" (they differ for odd n only):**
* (F) n ≥ 2i, used by default;
* (C) i ≤ ⌈n/2⌉, which also admits the middle component of an odd system.

Every result below is stated for both. The original 2002 statement has not been read (paywall).

**Lemma 0 (standard; proof included for completeness).** I_n(i) = (R(i − 1) R(n − i) − R(n))/q.
*Proof.* If component i works, the system splits into independent systems of lengths i − 1 and n − i. Hence
R_n = p R(i−1)R(n−i) + q R_n(0_i), and I_n(i) = R(i−1)R(n−i) − R_n(0_i) = (R(i−1)R(n−i) − R_n)/q. ∎

**Reduction at p = 1/2 (standard).** R(m) = N(m)/2^m, where N(m) = N_k(m) counts binary strings of length m with no k
consecutive zeros: N(m) = 2^m for m < k and N(m) = N(m−1) + ⋯ + N(m−k) for m ≥ k. With P_n(i) := N(i−1)N(n−i),

  2^{n−1} I_n(i) = 2 P_n(i) − N(n),  so  I_n(i) − I_n(j) = (P_n(i) − P_n(j))/2^{n−2}.  (0.1)

**Remark (k = 2 and k = 1; out of scope).** For k = 2, (2.34) holds for every n. It follows from Yao's Lemma 1(ii)
(uniform patterns 2t+1 ≻u 2t−1 and 2t ≻u 2t−1, which give i ≻u 2t+1 for all i > 2t+1 in the first half). A direct proof:
N_2(m) = F_{m+2}, and F_{c+r}F_{c+s} − F_cF_{c+r+s} = (−1)^c F_rF_s gives
P_n(i) − P_n(2t+1) = F_{i−2t−1}F_{n−i−2t} > 0. This holds under both readings; for n = 2i − 1, s = i − 1 − 2t ≥ 1.
For k = 1 all components are equally important. Neither case is within the conjecture's scope, 2 < k < n/2.

## 1. Roots of the k-bonacci polynomial (k ≥ 3)

ψ(y) = y^k − y^{k−1} − ⋯ − y − 1 and Φ(y) = (y − 1)ψ(y) = y^{k+1} − 2y^k + 1.

**Lemma 2.** Let k ≥ 2.
* (a) ψ has exactly one root φ with |φ| ≥ 1. It is real, lies in (1, 2), and all other roots satisfy |y| < 1.
* (b) All roots of ψ are simple.
* (c) Every root satisfies y^k(2 − y) = 1, hence |y|^k |2 − y| = 1.
* (d) Two roots of equal modulus are equal or complex conjugates.
* (e) The real roots are φ, and for even k exactly one negative root −r. Every non-real root has modulus > r.
* (f) For k ≥ 3, the roots other than φ of maximal modulus form a single non-real conjugate pair {y*, ȳ*}, and
  |y*| > |y| for every other root y ∉ {φ, y*, ȳ*}.

*Proof.*
* **(c)** Φ(y) = y^k(y − 2) + 1.
* **(a)**
  * Descartes' rule applied to Φ (signs +, −, +) allows at most two positive roots. These are y = 1 and φ ∈ (1, 2),
    since ψ(1) = 1 − k < 0 < 1 = ψ(2). And ψ(1) ≠ 0.
  * On |y| = 1 + ε we have |y^{k+1} + 1| ≤ (1+ε)^{k+1} + 1 < 2(1+ε)^k = |2y^k|. This holds because
    (1+ε)^k(1−ε) > 1 for small ε > 0, since its derivative at 0 is k − 1 > 0.
  * By Rouché, Φ has exactly k roots (with multiplicity) in |y| < 1 + ε, and exactly one, φ, outside, counted with
    multiplicity. So φ is a simple root.
  * On |y| = 1, (c) forces |2 − y| = 1, and the circles |y| = 1 and |y − 2| = 1 meet only at y = 1, which is not a
    root of ψ.
* **(b)** φ is simple by (a). A multiple root y of ψ is a multiple root of Φ, so it satisfies
  Φ'(y) = y^{k−1}((k+1)y − 2k) = 0. Then y = 0, which is not a root, or y = 2k/(k+1). In the second case (c) gives
  y^k = 1/(2 − y) = (k+1)/2. But (2k/(k+1))^k ≥ (4/3)^k > (k+1)/2 for k ≥ 2 (true at k = 2, and the left side grows by a
  factor ≥ 4/3 > (k+2)/(k+1) per step). So there is no multiple root.
* **(d)** If |y| = |y'| = s, then (c) gives |2 − y| = |2 − y'| = s^{−k}. So y and y' lie on the circles |z| = s and
  |z − 2| = s^{−k}, which meet in at most a conjugate pair.
* **(e)**
  * Φ(−x) has signs (+, +, +) for odd k, so there is no negative root. For even k the signs are (−, −, +), so there is
    exactly one negative root −r, with r < 1 by (a).
  * If a root y has |y| = s ≤ r, then |2 − y| = s^{−k} ≥ r^{−k} = 2 + r ≥ 2 + s ≥ |2 − y|. Equality forces s = r and
    y = −r.
* **(f)** For k ≥ 3 there are k − 1 ≥ 2 roots other than φ, at most one of them real. So non-real roots exist. They all
  exceed the negative root in modulus by (e), and the maximal modulus is attained by a single conjugate pair by (d). ∎

## 2. Binet coefficients and the relative error

By (b), N(m) = Σ_{j=1}^{k} C_j y_j^m with y_1 = φ.

**Lemma 3.** C_j = y_j^k / ψ'(y_j). In particular C_j ≠ 0, C_1 > 0, and C_{ȳ} = conj(C_y).
*Proof.*
* The generating function is Σ_m N(m)x^m = B(x)/(1 − x − ⋯ − x^k), with B(x) = 1 + x + ⋯ + x^{k−1}. The coefficients
  follow from N(d) = 2^d for d < k.
* Also 1 − x − ⋯ − x^k = Π_j (1 − y_j x). Partial fractions give C_j = y_j^{k−1}B(1/y_j)/ψ'(y_j), and
  y^{k−1}B(1/y) = y^{k−1} + ⋯ + 1 = y^k at every root of ψ.
* y_j ≠ 0 because ψ(0) = −1, and ψ'(y_j) ≠ 0 because the root is simple. ψ'(φ) > 0 because φ is the only positive root
  and ψ(1) < 0 < ψ(2).
* The coefficients of ψ are real, which gives the conjugate symmetry. ∎

Define e(m) := N(m)/(C_1 φ^m) − 1 = Σ_{j≥2} d_j (y_j/φ)^m, with d_j = C_j/C_1. It is real, and
|e(m)| ≤ D r^m, where D = Σ_{j≥2} |d_j| and r = max_{j≥2} |y_j|/φ < 1/φ.

**Lemma 4.** e(tk + s) = Σ_{j≥2} d_j (y_j/φ)^s w_j^t for t, s ≥ 0, where w_j = (2 − φ)/(2 − y_j) and
|w_j| = (2 − φ)|y_j|^k.
*Proof.* By Lemma 2(c), y_j^k = 1/(2 − y_j) and φ^k = 1/(2 − φ). ∎

By Lemma 2(f) the dominant term comes from w* = w(y*) and its conjugate. Write d* = |d*| e^{iϑ₀}, θ = arg w* = −arg(2 − y*)
and z = y*/φ. Then 0 < |θ| < π/2 (because Re(2 − y*) > 1 and y* ∉ ℝ), and |z| < 1/φ < 0.55. With ψ_t := tθ + ϑ₀,

  e(tk + s) = 2|d*| |w*|^t Re(e^{iψ_t} z^s) + O(ρ^t),  ρ < |w*|.  (2.1)

**Arc lemma.** Let I ⊂ ℝ/2πℤ be an open arc of length > |θ|. Then ψ_t ∈ I for infinitely many t. (An arithmetic
progression with step |θ| cannot jump over an arc longer than the step.)

**Lemma 5.** For k ≥ 3:
* (i) e(tk) > 0 for infinitely many t;
* (ii) e(tk + 1) < e(tk) for infinitely many t.

*Proof.*
* (i) Apply the arc lemma to cos ψ > 1/2, an arc of length 2π/3 > π/2 > |θ|.
* (ii) By (2.1), e(tk) − e(tk+1) = 2|d*||w*|^t |1 − z| cos(ψ_t + β) + O(ρ^t), with β = arg(1 − z).
  cos(ψ + β) > 1/2 is an arc of length 2π/3 > |θ|.
* In both cases the leading term dominates the O(ρ^t) remainder for large t. ∎

## 3. From the relative error to BI comparisons

**Lemma 6.** Let j be fixed.
* (i) If i = i(n) with i, n − i → ∞, then (P_n(i) − P_n(j)) / (C_1² φ^{n−1}) → −e(j − 1).
* (ii) If i is also fixed, the limit is e(i − 1) − e(j − 1).

*Proof.* N(m) = C_1 φ^m (1 + e(m)), so P_n(x)/(C_1²φ^{n−1}) = (1 + e(x−1))(1 + e(n−x)), and e(m) → 0. ∎

**Theorem 1 (broad reading).** Let k ≥ 3. For every t ≥ 2 with e(tk) > 0 (infinitely many, by Lemma 5(i)) there is
n_0 such that I_n(⌊n/2⌋) < I_n(tk + 1) at p = 1/2 for all n ≥ n_0. The index i = ⌊n/2⌋ is admissible under both (F) and
(C). Hence (2.34) is false for every k ≥ 3.
*Proof.* Lemma 6(i) with j = tk + 1, together with (0.1). ∎

**Theorem 1′ (narrow reading: i restricted to the next block).** Let k ≥ 3. For every t ≥ 2 with e(tk+1) < e(tk)
(infinitely many, by Lemma 5(ii)) there is n_0 such that I_n(tk + 2) < I_n(tk + 1) for all n ≥ n_0. So (2.34) fails even
if i is restricted to tk + 1 < i ≤ (t+1)k, and even for adjacent components.
*Proof.* Lemma 6(ii) with i = tk + 2 and j = tk + 1. Note that tk + 2 ≤ (t+1)k for k ≥ 2. ∎

(The certified sign pattern of e(tk+1) − e(tk) begins at t = 12, 10, 10, 11, 13 and 20 for k = 3, 4, 5, 8, 12 and 20.)

## 4. Sharp thresholds for 3 ≤ k ≤ 40 (computer-assisted)

**Theorem 2.** For 3 ≤ k ≤ 40, the set of n at which (2.34) fails is:

| reading | failing set |
|---|---|
| (F) n ≥ 2i | {n ≥ N_k} for every k ≠ 11; for k = 11: {256} ∪ {n ≥ 270} |
| (C) i ≤ ⌈n/2⌉ | {n ≥ N_k^C} for every k ∉ {3, 11}; for k = 3: {65} ∪ {n ≥ 71}; for k = 11: {255, 256, 257} ∪ {n ≥ 270} |

N_k and N_k^C are listed in `certificates/exact_threshold_k3-12.json`, `…k13-40.json` and `…k3-40_ceil.json`.
* Reading (F): N_3 … N_12 = 72, 78, 96, 114, 134, 166, 188, 227, 256, 298, and N_40 = 3127.
* Reading (C): the values differ for exactly 14 values of k, namely 3, 4, 5, 7, 11, 12, 14, 16, 20 and 28–32.

*Proof (computer-assisted; `verify/exact_threshold.py`, re-verified independently by `verify/exact_threshold.gp`).*
1. *Exact scan.* For all n below N' we use exact integers and suffix minima of P_n over i, covering every t ≥ 2 and
   every admissible i. This gives the failing set up to N'.
2. *Tail.*
   * For j = t*k + 1 with e(t*k) > 0 and i = ⌊n/2⌋,
     (P_n(i) − P_n(j))/(C_1²φ^{n−1}) ≤ −e(j−1) + B(n), where
     B(n) = D r^{i−1} + D r^{n−i} + D² r^{n−1} + D r^{n−j}(1 + D r^{j−1}).
   * B is non-increasing in n.
   * Arb ball arithmetic certifies upper bounds on D, r and B(N') and a lower bound on e(t*k) with B(N') < e(t*k). So
     (2.34) fails for every n ≥ N'.
   * The program asserts that exactly k − 1 roots lie strictly inside the unit circle.
3. The GP re-verification uses independent code (polroots at 200 + 20k digits and its own exact scan). It confirms
   N_k, the gap counts and B(N') < e(t*k) for all 76 (k, reading) rows.
   * Its first version passed vacuously: a GP function definition swallowed the loop body. Its second version lacked
     precision for k ≥ 37. Both bugs were caught and fixed; the program now counts the rows it processes. ∎

## 5. Remarks (computational; not needed for the theorems)

* **Magnitudes.** At the smallest counterexample the relative BI gap (I_n(j) − I_n(i))/I_n(j) is 10^{−13.71} for
  k = 3 and 10^{−463.53} for k = 40 (reading F). The relative gap in P is smaller: 10^{−14.4} at k = 3. The value
  e(t*k) is smaller again: about 1.3 × 10^{−15} at k = 3.
* **First failing t.** The first t ≥ 2 with e(tk) > 0 is 11, 9, 9, 9, 9, 10, 10, 11, 12, 12, 13, 14, 15 for
  k = 3..15. It equals k − 1 for 16 ≤ k ≤ 41 (certified signs for t ≤ 40). This is the t of the smallest counterexample
  under reading (F) except for k = 11; under reading (C) the exceptions are k = 3 (t = 10 at n = 65) and k = 11.
* **Persistence (k = 3, reading F, n ≤ 600).**
  * For t in the positive runs of e(3t), the failure I_n(⌊n/2⌋) < I_n(3t+1) holds for every n from its onset up to
    600, with exceptions just after onset for t = 37 (n = 227), 49 (n = 300, 301), 62 (n = 380), 63 (n = 383) and
    88 (n = 533) (red-team `rt_interpretation_checks.log`).
  * The positive runs are t = 11–23, 37–49, 62–74, 88–100.
* **History.** Yao reports that Chang et al. computed k = 3..8 at n = 60, 70, …, 200.
  * That grid contains violating pairs, and for k = 3 and 4 a plain double-precision computation detects them
    (red-team finding 2).
  * So the relative smallness of the gaps does **not** explain why they were missed for k = 3 and 4. For k ≥ 5 the
    gaps are below double precision.
  * The actual reason needs the 2002 paper.

## 6. What a human expert must check

1. The exact wording of (2.34) in Chang, Chen & Hwang (2002): quantifiers, n- and t-ranges, the first-half convention,
   strictness, and how they computed.
2. Lemma 2(b) and the arc lemma; the whole proof is elementary.
3. The computer-assisted Theorem 2: code review of `verify/exact_threshold.py` and `.gp`.
