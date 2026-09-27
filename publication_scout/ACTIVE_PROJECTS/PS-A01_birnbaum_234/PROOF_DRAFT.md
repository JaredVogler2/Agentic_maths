# PROOF_DRAFT — conjecture (2.34) holds for k = 2 and fails for every k ≥ 3

**Status:** `PROOF_DRAFT` (written by the agent on 2026-09-27; not checked by a human; the computational checks in
`verify/` support every lemma for 3 ≤ k ≤ 60 but are not part of the proof). The statement being tested is frozen in
`README.md` §1.

## 0. Setting and reduction to k-bonacci numbers

Linear consecutive-k-out-of-n:F system with i.i.d. components, reliability p, q = 1 − p, component 1..n. The system fails
iff at least k consecutive components fail. R(m) is the reliability of such a system with m components (R(m) = 1 for
m < k). Birnbaum importance of component i: I_n(i) = ∂R_n/∂p_i.

**Lemma 0 (standard).** I_n(i) = (R(i−1) R(n−i) − R(n)) / q.

*Proof.* Conditioning on component i: if i works, the system splits into independent systems of i − 1 and n − i
components, so R_n(1_i) = R(i−1)R(n−i). By total probability R(n) = p R_n(1_i) + q R_n(0_i), and
I_n(i) = R_n(1_i) − R_n(0_i) = R_n(1_i) − (R(n) − p R_n(1_i))/q = (R_n(1_i) − R(n))/q. ∎

At p = q = 1/2 every state has probability 2^{−m}, so R(m) = N(m)/2^m, where N(m) = N_k(m) is the number of binary
strings of length m with no k consecutive zeros:
N(m) = 2^m (0 ≤ m < k),  N(m) = N(m−1) + N(m−2) + … + N(m−k) (m ≥ k).
(Condition on the position of the last 1: a valid string ends in 1 0^r with 0 ≤ r ≤ k−1, or is 0^m with m < k.)
Write P_n(i) := N(i−1) N(n−i). By Lemma 0,

  I_n(i) − I_n(j) = (P_n(i) − P_n(j)) / 2^{n−2}  at p = 1/2.          (0.1)

So i ≻c j (Yao 2011: I_n(i) > I_n(j) at p = 1/2) iff P_n(i) > P_n(j). Conjecture (2.34) (Chang, Chen & Hwang 2002;
restated as open by Yao 2011, §2.3.2) says: for all t ≥ 2 and all i with tk+1 < i, both i and tk+1 in the first half
(n ≥ 2i),

  P_n(i) > P_n(tk+1).                                                    (2.34')

## 1. The case k = 2: (2.34) is true

For k = 2, N(m) = F_{m+2} (Fibonacci, F_1 = F_2 = 1), since strings with no two consecutive zeros are counted by
Fibonacci numbers (N(0) = 1, N(1) = 2, and the recursion N(m) = N(m−1) + N(m−2)).

**Lemma 1 (Vajda-type identity).** For integers c ≥ 0 and r, s ≥ 0:
F_{c+r} F_{c+s} − F_c F_{c+r+s} = (−1)^c F_r F_s  (with F_0 = 0).

*Proof.* Binet: F_m = (α^m − β^m)/√5 with α + β = 1, αβ = −1. Expanding,
5(F_{c+r}F_{c+s} − F_c F_{c+r+s}) = −α^{c+r}β^{c+s} − β^{c+r}α^{c+s} + α^c β^{c+r+s} + β^c α^{c+r+s}
= (αβ)^c (α^r − β^r)(α^s − β^s) = (−1)^c · 5 F_r F_s. ∎

**Proposition 1.** For k = 2, (2.34) holds for every n: if t ≥ 2, 2t+1 < i and n ≥ 2i, then I_n(i) > I_n(2t+1) at p = 1/2.

*Proof.* P_n(i) = F_{i+1} F_{n−i+2} and P_n(2t+1) = F_{2t+2} F_{n−2t+1}. Apply Lemma 1 with c = 2t+2,
r = i − 2t − 1 ≥ 1, s = n − i − 2t (so c + r = i + 1, c + s = n − i + 2, c + r + s = n − 2t + 1). Since n ≥ 2i,
s ≥ i − 2t ≥ 2. Hence P_n(i) − P_n(2t+1) = (−1)^{2t+2} F_r F_s = F_{i−2t−1} F_{n−i−2t} > 0. ∎

(The proof never uses t ≥ 2; it shows i ≻c j for every odd j = 2t+1 ≥ 1 and every i > j in the first half.)

## 2. The case k ≥ 3: (2.34) is false

### 2.1 Roots of the k-bonacci polynomial

Let ψ(y) = y^k − y^{k−1} − … − y − 1 (the characteristic polynomial of N) and Φ(y) = (y − 1)ψ(y) = y^{k+1} − 2y^k + 1.

**Lemma 2.** For k ≥ 2:
(a) ψ has exactly one root φ = φ_k > 1 (real, 1 < φ < 2), and all other roots satisfy |y| < 1;
(b) ψ is irreducible over ℚ and its roots are distinct;
(c) every root y of ψ satisfies y^k (2 − y) = 1; hence |y|^k |2 − y| = 1;
(d) two roots of ψ with the same modulus are equal or complex conjugates;
(e) if k is odd, φ is the only real root; if k is even, there is exactly one further real root −r (0 < r < 1), and every
    non-real root has modulus > r;
(f) for k ≥ 3, among the roots other than φ, those of maximal modulus form a single pair {y*, ȳ*} of non-real complex
    conjugates, and |y*| > |y| for every other root y ∉ {φ, y*, ȳ*}.

*Proof.* (c) Φ(y) = y^k(y − 2) + 1 vanishes at every root of ψ.

(a) Positive roots: Φ has coefficient signs (+, −, +), so by Descartes' rule at most two positive roots; y = 1 and
the root φ ∈ (1, 2) of ψ (ψ(1) = 1 − k < 0, ψ(2) = 1 > 0) are two of them, and ψ(1) ≠ 0, so φ is the only positive root
of ψ. Rouché on |y| = 1 + ε: |y^{k+1} + 1| ≤ (1+ε)^{k+1} + 1 < 2(1+ε)^k = |−2y^k| holds for small ε > 0, because
(1+ε)^k(1−ε) > 1 for small ε > 0 when k ≥ 2 (its derivative in ε at 0 is k − 1 > 0). So Φ has exactly k roots in
|y| < 1 + ε; letting ε ↓ 0, Φ has k roots in |y| ≤ 1 and one root (φ) outside. On |y| = 1, (c) forces |2 − y| = 1, and
the circles |y| = 1 and |y − 2| = 1 meet only at y = 1, which is not a root of ψ. Hence the k − 1 roots of ψ other than
φ lie in |y| < 1.

(b) If ψ = gh with g, h ∈ ℤ[y] monic of positive degree, the factor not vanishing at φ has all its roots in |y| < 1 by
(a), so its constant term is an integer of absolute value < 1; but the constant terms of g and h multiply to
ψ(0) = −1, a contradiction. (Gauss's lemma reduces factorisation over ℚ to ℤ.) An irreducible polynomial over ℚ is
separable, so the roots are distinct.

(d) If |y| = |y'| = s, then by (c) |2 − y| = |2 − y'| = s^{−k}. So y and y' both lie on the circle |z| = s and on the
circle |z − 2| = s^{−k}. Two circles with distinct centres meet in at most two points, which are symmetric about the
real axis. So y' ∈ {y, ȳ}.

(e) Negative roots of Φ: Φ(−x) = (−1)^{k+1} x^{k+1} − 2(−1)^k x^k + 1. For k odd the signs are (+, +, +): no negative
root. For k even they are (−, −, +): exactly one negative root −r, and r < 1 by (a). If y = s e^{iθ} is a root with
s ≤ r, then by (c) |2 − y| = s^{−k} ≥ r^{−k} = 2 + r ≥ 2 + s ≥ |2 − y|, so equality holds throughout, which forces s = r
and y = −s = −r. Hence every non-real root has modulus > r.

(f) For k ≥ 3, ψ has k − 1 ≥ 2 roots other than φ, of which at most one is real (by (e)). So non-real roots exist and,
by (e), each has modulus larger than the negative real root (if any). By (d) the maximal modulus among the non-φ roots is
attained exactly by one conjugate pair. ∎

### 2.2 Binet form and the relative error at multiples of k

By (b) the roots y_1 = φ, y_2, …, y_k are distinct, so N(m) = Σ_{j=1}^{k} C_j y_j^m for constants C_j ∈ ℂ.

**Lemma 3.** C_1 > 0 and C_j ≠ 0 for every j.

*Proof.* The generating function is Σ_{m≥0} N(m) x^m = B(x)/(1 − x − … − x^k) with B ∈ ℤ[x] of degree < k, and
1 − x − … − x^k = Π_j (1 − y_j x). Partial fractions give C_j = G(y_j) with the fixed rational function
G(y) = y^{k−1} B(1/y)/ψ'(y) ∈ ℚ(y). Since ψ is irreducible (Lemma 2(b)), the Galois group of its splitting field acts
transitively on the roots, and an automorphism σ with σ(y_1) = y_j maps C_1 = G(y_1) to C_j. So C_j = 0 for one j
implies C_1 = 0; then N(m) = O(max_{j≥2} |y_j|^m) = o(1) by Lemma 2(a), contradicting N(m) ≥ 1. Finally
C_1 = lim N(m)/φ^m ≥ 0 (the other terms decay relative to φ^m), and C_1 ≠ 0, so C_1 > 0. ∎

Define the relative error e(m) := N(m)/(C_1 φ^m) − 1 = Σ_{j≥2} d_j (y_j/φ)^m with d_j = C_j/C_1. Then e(m) is real,
and e(m) → 0 geometrically as m → ∞, because |y_j| < 1 < φ.

**Lemma 4 (multiples of k).** e(tk) = Σ_{j≥2} d_j w_j^t for t ≥ 0, where w_j = (2 − φ)/(2 − y_j), and
|w_j| = (2 − φ)|y_j|^k.

*Proof.* By Lemma 2(c), y_j^k = 1/(2 − y_j) and φ^k = 1/(2 − φ), so (y_j/φ)^{tk} = ((2 − φ)/(2 − y_j))^t. The modulus
formula follows from |2 − y_j| = |y_j|^{−k}. ∎

**Lemma 5.** For k ≥ 3, e(tk) > 0 for infinitely many t.

*Proof.* By Lemma 4 and Lemma 2(f), the largest |w_j| (j ≥ 2) is attained exactly by the conjugate pair w* = w(y*),
w̄*, and every other w_j has strictly smaller modulus. So
e(tk) = 2 Re(d* w*^t) + O(ρ^t) = 2|d*| |w*|^t cos(tθ + α) + O(ρ^t), with ρ < |w*|, d* = |d*|e^{iα} ≠ 0 (Lemma 3), and
θ = arg w* = −arg(2 − y*). Since |y*| < 1, Re(2 − y*) > 0, so |θ| < π/2; since y* is not real, θ ≠ 0. The points
tθ + α (mod 2π), t = 0, 1, 2, …, advance by steps of size |θ| < 2π/3, so they cannot jump over the arc
(−π/3, π/3) (mod 2π) of length 2π/3 and therefore land in it for infinitely many t. For those t, cos(tθ + α) > 1/2,
so e(tk) ≥ |d*||w*|^t − O(ρ^t) > 0 once t is large. ∎

### 2.3 From the Binet error to a failure of (2.34)

**Lemma 6.** Fix j ≥ 1. For i = i(n) with i → ∞ and n − i → ∞,
(P_n(i) − P_n(j)) / (C_1² φ^{n−1}) → −e(j − 1).

*Proof.* N(m) = C_1 φ^m (1 + e(m)), so P_n(i)/(C_1² φ^{n−1}) = (1 + e(i−1))(1 + e(n−i)) → 1, and
P_n(j)/(C_1² φ^{n−1}) = (1 + e(j−1))(1 + e(n−j)) → 1 + e(j−1). ∎

**Theorem 1.** Let k ≥ 3. There are infinitely many t ≥ 2 with e(tk) > 0. For each such t there is n_0 = n_0(k, t)
such that for all n ≥ n_0, with i = ⌊n/2⌋ (so tk + 1 < i and n ≥ 2i), I_n(i) < I_n(tk + 1) at p = 1/2. In particular
conjecture (2.34) is false for every k ≥ 3, and for each k ≥ 3 its counterexamples include all sufficiently large n.

*Proof.* Lemma 5 gives infinitely many t (hence infinitely many t ≥ 2) with e(tk) > 0. For such t, Lemma 6 with
j = tk + 1 gives P_n(⌊n/2⌋) − P_n(tk+1) ~ −C_1² φ^{n−1} e(tk) < 0 for large n, and (0.1) converts this to I_n. ∎

**Corollary (resolution of (2.34)).** Conjecture (2.34) holds for k = 2 and fails for every k ≥ 3. (For k = 1 every
component has the same importance, so the strict relation fails trivially.)

## 3. Quantitative remarks (computational, see `verify/`)

* The first t with e(tk) > 0 is 11, 9, 9, 9, 9, 10, 10, 11, 12, 12 for k = 3..12. For every k except 11, this is the t of
  the smallest-n exact counterexample found by exhaustive search. For k = 11 the smallest-n counterexample has t = 11,
  where e(121) < 0 is close to a sign change, and finite-n corrections decide.
* For k = 3, θ = arg w* ≈ 0.245 rad. The sign of e(3t) therefore changes about every π/θ ≈ 12.8 steps: t = 11..23
  positive, 24..36 negative, 37/38..48 positive, and so on. Exact integer computation (n ≤ 600) shows that for every
  t in these positive runs, the failure I_n(⌊n/2⌋) < I_n(3t+1) holds for every n from its onset up to 600.
* The relative size of a violation is about |e(tk)|, which is below 10^{−14} for k = 3 and decreases rapidly with k
  (about 10^{−44} for k = 12). This is why floating-point grid studies did not detect the failures.

## 4. What must be checked by a human expert

1. The reading of (2.34): ≻c means strict inequality of BI at p = 1/2, "first half" means n ≥ 2i, and t ≥ 2 with no
   upper bound on t.
2. The standard facts used: Descartes' rule, Rouché's theorem, Gauss's lemma, the Galois-conjugation argument for
   Binet coefficients. All are proved or cited in-line above; a number theorist should confirm the Galois step
   (Lemma 3) as written.
3. That no earlier source already proves or disproves (2.34) (novelty audit in `NOVELTY_AUDIT.md`).
