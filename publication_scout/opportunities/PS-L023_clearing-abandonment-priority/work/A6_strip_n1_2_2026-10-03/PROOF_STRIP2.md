# Strip n1 = 2 for γ1 = γ2: affine reduction to the edge-A sequence, and a proof draft of (ii) on {n1 ≤ 2} outside two open parameter bands

PS-L023 · 2026-10-03 · theorist session (agent; run claude/jolly-faraday-8pbn9a) · proposed label `PROOF_DRAFT`.
Checks: `verify_strip2.py` (this folder; outputs `sym_output.txt`, `exact_output.txt`, `dp_output.txt`,
`neg_output.txt`), `general_check.py` (`general_check_output.txt`), `coverage.py` (`coverage_lt_output.txt`).
Folder `exploration/` holds scratch scripts that are not part of the evidence. Some of them evaluated sympy lambdas
on Fractions, which can silently turn into floats.

## 0. Setting, inputs, notation

Normalise γ1 = γ2 = 1. Write a = µ1, b = µ2, r = w1/w2, c0 = b/a, c1 = (b+1)/(a+1), F = b(a−b)/a, so that (C) ⇔
r ≥ max(c0, c1). Further notation:
* g(k) = Σ_{j<k} b/(b+j).
* β_c = Beta(c, 1), with density c s^{c−1}.
* Λ_c(m) := L(m; b, c) = Σ_{j<m} (b/(b+j)) Π_{i=j+1}^{m} i/(i+c). Its recursion is
  Λ_c(m) = (m/(m+c)) (Λ_c(m−1) + b/(b+m−1)), Λ_c(0) = 0.
* Λ := Λ_a is exactly F08's edge-A sequence L. Also D(m) := (b+m)Λ(m)/m − c0 and D*(m) := F/(a(m+b−1)+b), as in F08.

**Inputs used (all from earlier findings, red-teamed SURVIVES):**
* (I1) F10 §A / F11: SP1 is optimal from every initial state of a downward-closed set iff G ≥ 0 there.
  G(n1, n2) = w1 L(n1) − w2 B(n1, n2), where L(n1) = L(n1; a, b) and
  B(n1, n) = 1 + E g(Bin(n−1, p P_{K1})) − E g(Bin(n, P_{n1})), with p ~ β_b, K1 | p ~ Bin(n1, p),
  P_k ~ Beta(a, k) and P_0 ≡ 1.
* (I2) F04 Lemma B: survivors of m waiting jobs during an Exp(c) service (unit abandonment rate) are distributed as
  Bin(m, β_c), with P(K ≤ j) = Π_{i=j+1}^{m} i/(i+c).
* (I3) F08 Lemma 4 (and its mirror for F < 0): for m ≥ 2, D*(m) ≤ D(m) if a > b, and D(m) ≤ D*(m) if a < b.
  D*(1) = D(1) exactly.
* (I4) F08 Theorem A / Corollary: (ii) holds on the edge n1 = 1, and F07 proves it on the edge n2 = 1.

## 1. Mixture calculus and the affine reduction (all n1)

**Lemma 1.** If S ~ β_c, then E g(Bin(m, S)) = g(m) − Λ_c(m). The identity extends linearly to signed finite
mixtures Σ α_c β_c with Σ α_c = 1.
*Proof.* By (I2), E g(K) = Σ_{j<m} (b/(b+j)) P(K > j) = g(m) − Σ_{j<m} (b/(b+j)) Π_{i>j} i/(i+c). ∎

**Lemma 2.** For independent β_c and β_d with c ≠ d, the law of their product is (c β_d − d β_c)/(c − d).
*Proof.* Both sides have Mellin transform cd/((c+z)(d+z)). ∎ (sym: F2)

**Lemma 3.** Beta(a, k) = Σ_{i<k} C_i β_{a+i}, with C_i = (−1)^i binom(k−1, i) (a)_k / ((k−1)! (a+i)).
For example, Beta(a, 2) = (a+1) β_a − a β_{a+1}. ∎ (sym: Mellin check for k ≤ 4)

**Lemma 4 (closed forms in c).**
(a) Λ_b(m) = m/(m+b).
(b) Λ_{c+1}(m) = ((c+1−b) Λ_c(m) + b m/(c+1)) / (m+c+1).
*Proof.* (a) Substitute into the recursion. (b) The homogeneous solutions are related by
h_{c+1}(m) = ((c+1)/(m+c+1)) h_c(m), where h_c(m) = m!/(c+1)_m. Hence
(j+c+1)/(b+j) = 1 + (c+1−b)/(b+j) splits the particular sum. The leftover sum is
Σ_{j<m} (c+1)_j/j! = (c+2)_{m−1}/(m−1)!, so h_c(m) · that sum = m/(c+1). An induction check of the recursion is in
sym (F3, F4). ∎

**Proposition 5 (affine reduction).** Fix n1 ≥ 1 and a − b ∉ {1, …, n1}. Then there are explicit rational
functions R_{n1}(n) and S_{n1}(n) of (a, b, n) such that for all n ≥ 1
  **B(n1, n) = R_{n1}(n) + S_{n1}(n) Λ_a(n−1).**
*Proof.*
* By Lemma 3, P_{n1} is a mixture of β_{a+i} (i < n1).
* The law of p P_{K1} is Σ_k binom(n1, k) [p^k (1−p)^{n1−k} b p^{b−1}] ⊗ Beta(a, k). The bracket expands into β_{b+k+j}
  terms, and Lemma 2 turns each product β_{b+k+j} · β_{a+i} into β_{b+k+j} and β_{a+i} terms. The condition
  a − b ∉ {1..n1} keeps every pair distinct.
* By Lemma 1, B is then a combination of g's and Λ_c's. The g's sum to 1 + g(n−1) − g(n) = (n−1)/(b+n−1).
* Lemma 4(a) and iterated Lemma 4(b) express Λ_{b+j} rationally and Λ_{a+i}(m) affinely in Λ_a(m).
* Finally Λ_a(n) = (n/(n+a))(Λ_a(n−1) + b/(b+n−1)). ∎

For n1 = 2 (`derive_output.txt`):
* The deviation law is
  S_dev = β_b + (2b/(a−b−1)) β_{b+1} + (b(b+1)/((a−b−1)(a−b−2))) β_{b+2}
          − (b(a² − ab − b − 3)/((a−b−1)(a−b−2))) β_a + (ab/(a−b−1)) β_{a+1}.
* The coefficient of Λ_a(n−1) is S_2(n) = κ̃(n) / ((a+n)(a+n+1)(a−b−1)(a−b−2)), where
  **κ̃(n) = A2 n² + A1 n + A0**, with
  * A0 = ab(a+1)(b+1)(a−b−1),
  * A2 = (a−1)(a(a−b−1) − 2),
  * A1 = 2a³b + a³ − 2a²b² − 3a²b − 2a² − ab − a + 2.

  κ̃ is, up to a constant factor, the κ that F10 §D fitted.

Checks:
* The representation agrees exactly with the SP1 policy evaluation (F10 code) at 930 states for n1 = 1..4
  (`general_check_output.txt`).
* It agrees at every state of the n1 = 2 exact run, up to n2 = 500 (`exact_output.txt`).
* G(2, n) = w2(r L(2) − B(2, n)) agrees with the red team's independent optimal DP at 3,600 states
  (`dp_output.txt`).

**Corollary 6 (the n2-recurrence, derived).** Fix a constant c and set Z_c(n) := B(2, n) − c L(2). Then for all
n ≥ 2 and all a, b > 0:
  **(n+a+1)(n+b+1) κ̃(n−1) Z_c(n) = (n−1)(n+b+1) κ̃(n) Z_c(n−1) + σ_c(n).**
The forcing terms are:
* σ_{c0}(n) = 2b(a−b) ℓ(n), with ℓ(n) = a²b + a²n + a² − ab² − abn − 2ab − an + a − 2b − 2n.
* σ_{c1}(n) = −2(a−b) N1(n) / ((a+1)²(b+1)(b+2)), with N1 a polynomial (`derive_output.txt`).

*Proof.* Write Z_c(n) and Z_c(n−1) in terms of Λ(n−2) using Proposition 5 and the Λ recursion. The left side minus
the first right-hand term is then free of Λ(n−2) (sym: "recurrence LHS is independent of Lam(n-2)"). This is a
rational identity for a − b ∉ {1, 2}. Z_c(n) is a value of the finite SP1 recursion, whose denominators µ + j1 + j2
are positive, so it is continuous in a. The identity therefore extends to a − b ∈ {1, 2}. ∎
This turns F10 §D's fitted recurrence for n1 = 2 into a derived one, and the same derivation works for every n1
(Proposition 5).

**Affine form against D.** With H_c(n) := c L(2) − B(2, n) = −Z_c(n) and Λ(n−1) = (n−1)(D(n−1) + c0)/(b+n−1),
  H_c(n) = α_c(n) + β(n) D(n−1),   β(n) = −(n−1) κ̃(n) / ((a+n)(a+n+1)(b+n−1)(a−b−1)(a−b−2)).   (sym)

## 2. Theorem A (µ1 < µ2): T(2, n) < c0 = max(c0, c1) for every n ≥ 1

Let 0 < a < b and Z := Z_{c0}. The claim is Z(n) < 0 for all n ≥ 1.

1. **Start.** Z(1) = 2(a−b)(ab+2a+2) / (a(a+1)(a+2)(b+1)(b+2)) < 0. (sym; this is F07's edge B at n1 = 2)
2. **The sign set of κ̃ is an initial segment.** κ̃(0) = A0 < 0, because a − b − 1 < 0.
   * If a ≥ 1, then A2 ≤ 0 (since a(a−b−1) − 2 < 0), and A1 < 0 (CERT: −A1 has 11 nonneg coefficients at a = 1+w,
     b = a+t). Hence κ̃(n) < 0 for every n ≥ 0.
   * If a < 1, then A2 > 0 (both factors are negative), so κ̃ is convex, and {n ∈ ℕ : κ̃(n) < 0} is an interval
     containing 0.
   * In both cases, κ̃(n) < 0 implies κ̃(n−1) < 0.
3. **Forcing.** ℓ(n) < 0 for every n ≥ 1 (CERT: −ℓ(k+1) at b = a+t has 10 nonneg coefficients, at least one
   positive). Hence σ_{c0}(n) = 2b(a−b)ℓ(n) > 0.
4. **Induction, n ≥ 2.**
   * *Case κ̃(n) < 0.* Then κ̃(n−1) < 0 by step 2. Corollary 6 gives
     Z(n) = [(n−1) κ̃(n) / ((n+a+1) κ̃(n−1))] Z(n−1) + σ_{c0}(n) / ((n+a+1)(n+b+1) κ̃(n−1)).
     The first coefficient is ≥ 0 and Z(n−1) < 0. The second term is < 0. So Z(n) < 0.
   * *Case κ̃(n) ≥ 0* (possible only when a < 1). Here (a−b−1)(a−b−2) > 0, so β(n) ≤ 0. By (I3) with F < 0,
     D(n−1) ≤ D*(n−1). Therefore H(n) ≥ α(n) + β(n) D*(n−1) =: H0*(n). The sym check gives
       H0*(n) = −b(a−b) P0(a, b, n) / [a(a+n)(b+n)(a−b−1)(a−b−2)(a+n+1)(b+n−1)(b+n+1)(a(b+n−2)+b)].
     **CERT-LT:** P0(a, a+t, k+2) has 79 monomials, all with nonneg coefficients. So P0 > 0 for a, t > 0 and
     n ≥ 2, every factor of the denominator is positive, and −b(a−b) > 0. Hence H(n) > 0, i.e. Z(n) < 0.

   This route needs no information about Z(n−1).

Hence T(2, n) = B(2, n)/L(2) < c0 for all n ≥ 1. ∎

**Corollary A.** If γ1 = γ2, µ1 < µ2 and (C) hold, then SP1 is optimal from every initial state (n1, n2) with
n1 ≤ 2. *Proof.* Apply (I1) on the downward-closed strip {n1 ≤ 2}:
* G(1, ·) ≥ 0 by (I4).
* G(2, n) = w2 L(2)(r − T(2, n)) > 0, since r ≥ c0 > T(2, n).
* States with n1 n2 = 0 have a single action. ∎

Remarks:
* This is the side that F10's interchange route cannot reach: N2 there shows D12 < 0 for a < b at most states.
* It is also the side whose binding constant c0 is approached only at the slow rate n^{−a}.
* The two-route scheme above generalises F08's proof of edge A: the case κ_n > 0 uses the recurrence (★), and the
  case κ_n ≤ 0 uses the first integral together with the sign of D.

## 3. Theorem B (µ1 > µ2, proved sub-bands): T(2, n) < c1 = max(c0, c1) for every n ≥ 1

Let a > b and Z := Z_{c1}. The start value is Z(1) = −2(a−b) / ((a+1)²(a+2)(b+2)) < 0 (sym).
In each band below, Corollary 6 gives Z(n) = [positive] · Z(n−1) + [≤ 0] for every n ≥ 2, so Z(n) < 0 by induction.

* **Band a ≥ b+2.**
  * CERT-GT1a: κ̃(k) at a = b+2+u has 33 nonneg coefficients and κ̃(0) > 0, so κ̃(k) ≥ κ̃(0) > 0 for k ≥ 0.
  * CERT-GT1b: N1(k+2) at a = b+2+u has 97 nonneg coefficients, so σ_{c1}(n) ≤ 0 for n ≥ 2.
  * Coefficient (n−1)κ̃(n)/((n+a+1)κ̃(n−1)) > 0; forcing σ_{c1}/(… κ̃(n−1)) ≤ 0. ✓
* **Band b < a < b+1 with a ≥ 1** (substitution a = 1+w, b = a − 1/(1+s)).
  * CERT-GT2a: −κ̃(k) has 35 nonneg coefficients and −κ̃(0) > 0.
  * CERT-GT2b: −N1(k+2) has 135 nonneg coefficients, so σ_{c1} ≥ 0 and κ̃(n−1) < 0.
  * The forcing is ≤ 0 and the coefficient is > 0. ✓
* **Line a = b+1.**
  * κ̃(n) = −2bn(b+n+2) < 0 for n ≥ 1.
  * CERT-GT3: −N1(k+2) has 15 nonneg coefficients, so σ_{c1}(n) ≥ 0 for n ≥ 2.
  * The recurrence for n ≥ 2 only uses κ̃(n−1) with n−1 ≥ 1. ✓

**Corollary B.** If γ1 = γ2 and (C) hold, and either µ1 ≥ µ2 + 2γ, or µ2 < µ1 ≤ µ2 + γ with µ1 ≥ γ, then SP1 is
optimal from every initial state with n1 ≤ 2. (Same proof as Corollary A, using c1 = max(c0, c1).) With µ1 = µ2
(CGL Theorem 1) and Corollary A, **Conjecture 1(ii) for γ1 = γ2 holds on the strip {n1 ≤ 2} for all parameters
except the two open bands**
  (O-A) µ2 < µ1 < γ  and  (O-B) µ2 + γ < µ1 < µ2 + 2γ.

## 4. What blocks the open bands (precise)

In (O-A) and (O-B), κ̃ changes sign on ℕ for some parameters:
* In (O-A), κ̃(0) < 0 and κ̃ is convex.
* In (O-B), κ̃(0) > 0, and A2 < 0 when a(a−b−1) < 2.

Let n_c be the first index with sign(κ̃(n_c)) ≠ sign(κ̃(0)). For n ≥ n_c the two routes fail as follows:
* **Recurrence route.** At n = n_c the coefficient of Z(n−1) is negative. After n_c the forcing σ_{c1}(n) has the
  wrong sign for a window of indices, so "Z(n−1) ≤ 0 ⇒ Z(n) ≤ 0" fails.
* **Affine route.** β(n) has the sign that needs an *upper* bound on D(n−1) (a > b, so D ≥ D* is the wrong side).
  The only parameter-uniform upper bound available is D(n−1) ≤ D(1), which is too weak.

Exact windows of n (indices covered by neither route) appear in both bands. In `exact_output.txt` (20 sets per band,
n ≤ 500) there are 21 window states in (O-A), e.g. (a, b) = (0.977, 0.3605) at n = 18–20, and 28 in (O-B), e.g.
(31.539, 30.5) at n = 51, 52. T ≤ c1 holds exactly at every one of them, so the conjectured inequality is not
violated; the proof scheme simply does not reach these states. The exploratory scans also found only short windows
of consecutive indices.

Margins in the windows can be very small. The H-threshold for D(n−1) exceeds D(n−1) by only 1.1% at
(a, b) ≈ (26.29, 25.25), n = 25 (exploratory, float-level). This makes it unlikely that a simple supersolution of the form F/(αm + β0) closes (O-B)
uniformly, though it is not proved impossible. For α = a−1 and the largest β0 the base case allows, the invariance
condition reduces to (n−1)·2(b−a+1) ≥ 0, i.e. a ≤ b+1.

Upper bounds from the complete monotonicity of c ↦ Λ_c(m) (signed divided differences at the nodes b, …, b+3) were
also tried. They are far too weak: the needed inequality failed at 14,407 of 16,590 tested states (exploration).

A full proof of the bands needs one of the following:
(i) a sharper parameter-uniform upper bound on F08's D(m) for a > b (D(m) ~ F/((a−1)m) for a > 1, ~ m^{−a} for
    a < 1);
(ii) a second invariant tying Z to D at two consecutive indices, like F08's first integral; or
(iii) the D12 interchange route (F10 §C(i)) specialised to n1 = 2. D12(2, n) is not rational in n (exploration).

## 5. Beyond n1 = 2 (observations; the a < b scheme looks general)

* Proposition 5 holds for every n1. It was checked exactly for n1 ≤ 4: 930 states, 0 mismatches.
* For µ1 < µ2 the three ingredients of Theorem A are:
  * (α) H0* ≥ 0;
  * (β) the set where the normalised κ̂ = κ̃/Π_{i ≤ n1}(a−b−i) is negative is an initial segment;
  * (γ) the forcing has the right sign there.
* (α) is **certified for n1 = 1, 2, 3, 4**: the numerator of H0* at b = a+t, n = k+2 has a single coefficient sign,
  (−1)^{n1}, with 27, 110, 301 and 643 monomials. The denominator carries Π(a−b−i), whose sign is (−1)^{n1}.
* (β) and (γ) are proved here only for n1 = 2, and for n1 = 1 (F08).
* Route coverage, meaning every n is covered by one of the two routes, held at every tested state for n1 = 1, 3, 4
  and µ1 < µ2: 60 sets each, n ≤ 50, 0 uncovered (`coverage_lt_output.txt`). This is `OBSERVED_PATTERN`.
* A proof of (β) and (γ) for all n1 would prove Conjecture 1(ii) for γ1 = γ2, µ1 < µ2 at every state.
