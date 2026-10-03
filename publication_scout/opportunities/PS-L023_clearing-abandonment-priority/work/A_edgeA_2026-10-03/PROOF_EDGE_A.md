# Edge A (n1 = 1) for γ1 = γ2, all n: proof draft

PS-L023 · 2026-10-03 · theorist session (agent) · Label proposed: `PROOF_DRAFT` · Checks: `verify_edgeA.py`
(this folder). Builds on F07 (`findings/F07_common-lifetime-edge-reduction/DERIVATION.md`), whose edge-A identity
is used as the input. That identity was red-teamed and checked exactly against independent DPs. It is re-checked here
against the red team's DP at 690 more states.

## 0. Setting and what is proved

Normalise γ1 = γ2 = 1. Write a = µ1, b = µ2 (in general a = µ1/γ, b = µ2/γ), r = w1/w2, and

* c0 = b/a (the C1 threshold), c1 = (b+1)/(a+1) (the C2 threshold), F = b(a−b)/a,
* κ_j = (a−1) j + a b (j ≥ 0), so κ_0 = ab > 0,
* L(0) = 0, L(n) = n (L(n−1) + b/(b+n−1)) / (n+a)  (n ≥ 1),
* U(1) = 0, U(n) = ((n−1) U(n−1) + b L(n−1)) / (n+b)  (n ≥ 2) (the formula also gives U(1) = 0 at n = 1),
* X(n) = (b+1)(L(n) − U(n)) = (b+1) M(n),  Q̃(n) = (b+n) L(n)/n,
* D(n) = Q̃(n) − c0,  Z(n) = X(n) − c0.

**Input (F07, edge-A identity).** If SP1 is optimal at (1,k) for every 1 ≤ k < n, then
Δ(1,n) = w2 [ r/(b+1) − M(n) ] = (w2/(b+1)) (r − X(n)).

**Theorem A (betweenness).** For all real a, b > 0 and every n ≥ 1, X(n) lies between c0 and c1:
(a−b)(X(n) − c0) ≥ 0 and (a−b)(X(n) − c1) ≤ 0. If a ≠ b, the first inequality is strict for every n, and the
second is an equality only at n = 1. If a = b, then X(n) = 1 = c0 = c1.

**Corollary (Conjecture 1(ii) on edge A, γ1 = γ2).** If γ1 = γ2 and (C) holds, then SP1 is optimal (Δ ≥ 0) from
every initial state (1, n), n ≥ 0. With F07's edge-B theorem, SP1 is optimal on both edges {n1 ≤ 1} and
{n2 ≤ 1}.

The key step is an exact **first integral** of the two-dimensional (L, U) recursion (Lemma 5). It ties U(n) to L(n)
and reduces the problem to a one-dimensional recursion for Z (Lemma 7). In that recursion the sign of Z/κ_n is
invariant.

## 1. Lemmas on Q̃ and D (one-dimensional; mirror of F07 edge B)

**Lemma 1 (D recursion).** D(1) = F/(b(a+1)) = (a−b)/(a(a+1)), and for n ≥ 2
  (n+a)(b+n−1) D(n) = (b+n)(n−1) D(n−1) + F.
*Proof.* L(1) = 1/(1+a), so Q̃(1) = c1 and D(1) = c1 − c0 = (a−b)/(a(a+1)) = F/(b(a+1)). For n ≥ 2, L(n−1) =
(n−1)Q̃(n−1)/(b+n−1), and the L recursion gives (n+a)(b+n−1)Q̃(n) = (b+n)[(n−1)Q̃(n−1) + b]. Substitute
Q̃ = D + b/a. The constant term is (b/a)[(b+n)(n−1) − (n+a)(b+n−1)] + b(b+n) = (b/a)[−a(n+b−1) − b] + b(b+n)
= b − b²/a = F. ∎ (sym: "Lemma 1", with n, L(n−1) symbolic.)

**Lemma 2 (Z recursion).** Z(1) = D(1), and for n ≥ 2
  (n+b) Z(n) = (n−1) Z(n−1) + (b+1)( n D(n) − (n−1) D(n−1) ).
*Proof.* (n+b)M(n) = (n+b)L(n) − (n−1)U(n−1) − bL(n−1). Substituting U(n−1) = L(n−1) − M(n−1) gives
(n+b)M(n) = (n−1)M(n−1) + (n+b)L(n) − (n+b−1)L(n−1) = (n−1)M(n−1) + nQ̃(n) − (n−1)Q̃(n−1). Multiply by b+1 and
subtract (n+b)c0 − (n−1)c0 = (b+1)c0 from both sides. Z(1) = (b+1)L(1) − c0 = c1 − c0 = D(1), since U(1) = 0. ∎
(sym: "Lemma 2".)

**Homogeneity.** D and Z are linear in F: D(n) = F δ(n) and Z(n) = F ζ(n), where δ and ζ solve the same recursions
with F replaced by 1 (the start values D(1) = Z(1) = F/(b(a+1)) are proportional to F). So when a = b we get
D ≡ Z ≡ 0, i.e. X ≡ c0 = c1 = 1. From now on assume a ≠ b. All statements for F < 0 are those for F > 0 with every
inequality reversed, and the proofs are identical. We write them for F > 0 (a > b).

**Lemma 3 (fixed point).** Let p_n = (b+n)(n−1)/((n+a)(b+n−1)) and D*(n) = F/(a(n+b−1)+b) for n ≥ 2. Then
0 ≤ p_n < 1, since (1−p_n)(n+a)(b+n−1) = a(n+b−1) + b > 0. Also D(n) − D*(n) = p_n (D(n−1) − D*(n)). The
denominator of D* grows by a at each step, so for F > 0 the sequence D*(n) is positive and strictly decreasing.
*Proof.* D(n) = p_n D(n−1) + F/((n+a)(b+n−1)), and D*(n) is the fixed point of this affine map. ∎ (sym: the four
lines the script labels "Lemma 4", which cover this Lemma 3 and the base case of Lemma 4.)

**Lemma 4 (monotone betweenness of D).** For F > 0 and all n ≥ 2: D*(n) ≤ D(n) ≤ D(n−1) ≤ D(1). In particular
0 < D(n) ≤ D(1), and n ↦ D(n) is non-increasing.
*Proof.* Induction claim H(n): D(n−1) ≥ D*(n). For H(2): D(1) = F/(ab+b) ≥ F/(ab+a+b) = D*(2). Given H(n),
Lemma 3 gives D(n) − D*(n) = p_n(D(n−1) − D*(n)) ≥ 0, so D(n) ≥ D*(n) > D*(n+1), which is H(n+1). It also gives
D(n) − D(n−1) = (D(n) − D*(n)) − (D(n−1) − D*(n)) = −(1−p_n)(D(n−1) − D*(n)) ≤ 0. ∎
(This is F07's edge-B betweenness lemma with a and b swapped, strengthened to monotonicity.)

## 2. The first integral of the (L, U) recursion

**Lemma 5 (key linear identity).** For all a, b > 0 and n ≥ 1,
  Y_n := (b+1−a)(b+n) Z(n) − (b+1)( F − κ_n D(n) ) = 0.
*Proof.* n = 1: Z(1) = D(1) and F = b(a+1)D(1), so Y_1 = (b+1)D(1)[(b+1−a) − b(a+1) + (a−1+ab)] = 0.
Step n ≥ 2: let R_D and R_Z be the residuals of Lemmas 1 and 2 (left minus right side; both are 0). Then, as a
polynomial identity in a, b, n, Z(n), Z(n−1), D(n), D(n−1),
  (n+b−1) Y_n − (n−1) Y_{n−1} = (b+1−a)(n+b−1) R_Z + b(b+1) R_D.
By hand, with Y_n = (b+1−a)(b+n)Z(n) − (b+1)F + (b+1)κ_nD(n):
* Z terms: (b+1−a)(n+b−1)[(b+n)Z(n) − (n−1)Z(n−1)] = (b+1−a)(n+b−1)[R_Z + (b+1)(nD(n) − (n−1)D(n−1))].
* F terms: −(b+1)F[(n+b−1) − (n−1)] = −b(b+1)F.
* D(n) coefficient, all terms collected: (b+1)(n+b−1)[(b+1−a)n + κ_n] = (b+1)(n+b−1)·b(n+a), because
  κ_n + (b+1−a)n = b(n+a).
* D(n−1) coefficient: −(b+1)(n−1)[(b+1−a)(n+b−1) + κ_{n−1}] = −(b+1)(n−1)·b(n+b), because
  κ_{n−1} + (b+1−a)(n+b−1) = b(n+b).
The sum is (b+1−a)(n+b−1)R_Z + b(b+1)[(n+a)(n+b−1)D(n) − (n−1)(n+b)D(n−1) − F]
= (b+1−a)(n+b−1)R_Z + b(b+1)R_D. Hence
Y_{n−1} = 0 implies Y_n = 0, because n+b−1 > 0. ∎ (sym: "Lemma 5 step" with multiplier λ = b² + b found and
verified, plus both κ identities; exact: 30,000 (set, n) checks, see §5.)

So, unconditionally, (b+1−a)(b+n) Z(n) = (b+1)(F − κ_n D(n)). Written in L and U this is one affine relation
between L(n) and U(n) for each n. It is the invariant that turns the two-dimensional recursion into a
one-dimensional one.

**Lemma 6 (telescoping numerator).** N_n := (n+a)(b+n−1)κ_{n−1} − (n−1)(b+n)κ_n − κ_nκ_{n−1} = a(b+1−a)(b+n−1).
(Polynomial identity; sym "Lemma 6".)

**Lemma 7 (first-order recursion for Z).** For all a, b > 0 and n ≥ 1 (the Z(0) term vanishes at n = 1),
  (★)  (n+a)(b+n) κ_{n−1} Z(n) = (b+n)(n−1) κ_n Z(n−1) + a(b+1) F.
*Proof.* n = 1: (1+a)(b+1)·ab·F/(b(a+1)) = a(b+1)F. For n ≥ 2 there is the polynomial identity (sym, "Lemma 7
certificate")
  (b+1−a)(b+n−1)·[ a(b+1)F − (n+a)(b+n)κ_{n−1}Z(n) + (b+n)(n−1)κ_nZ(n−1) ]
     = (b+1)κ_nκ_{n−1} R_D − (n+a)(b+n−1)κ_{n−1} Y_n + (b+n)(n−1)κ_n Y_{n−1}.
The right side is 0 by Lemmas 1 and 5. Since b+n−1 > 0, (★) holds whenever a ≠ b+1. For a = b+1, note that Z(n)
and Z(n−1) are rational functions of a whose denominators are products of the factors a, a+j and b+j. These do
not vanish for a, b > 0, so both sides of (★) are continuous in a on (0, ∞), and the identity extends to a = b+1. ∎
(Lemma 6 is how the certificate was found. Expanding the F terms of the right side gives (b+1)F·N_n.)

**Corollary 7′ (closed form).** If κ_n > 0, then κ_j > 0 for all 0 ≤ j ≤ n (κ is non-decreasing if a ≥ 1, strictly
decreasing if a < 1, and κ_0 = ab > 0), and unrolling (★) for ξ(n) = Z(n)/κ_n gives
  Z(n) = a(b+1) F κ_n Σ_{k=1}^{n} [ Π_{i=k}^{n−1} i ] / ( [ Π_{i=k}^{n} (i+a) ] (b+k) κ_{k−1} κ_k ),
a sum of positive terms times F. (Exact check at every n ≤ 60 and at n = 500, where κ_n > 0.)

## 3. Proof of Theorem A

Take a > b, i.e. F > 0 (the case a < b mirrors it, see Homogeneity).

**Lower bound X(n) > c0, i.e. Z(n) > 0.**
*Case κ_n > 0.* Then κ_j > 0 for all j ≤ n (Cor. 7′). By (★), Z(j) = [(b+j)(j−1)κ_jZ(j−1) + a(b+1)F] /
[(j+a)(b+j)κ_{j−1}] for 1 ≤ j ≤ n. Every coefficient is ≥ 0 and the forcing a(b+1)F is > 0. Since
Z(1) = F/(b(a+1)) > 0, induction on j gives Z(j) > 0 for j ≤ n.
*Case κ_n ≤ 0.* This forces a < 1, so b+1−a > 0. By Lemma 5, Z(n) = (b+1)(F − κ_nD(n)) / ((b+1−a)(b+n)). By
Lemma 4, D(n) > 0, so F − κ_nD(n) ≥ F > 0, and Z(n) > 0.
(For F < 0 both cases give Z(n) < 0: in the second case D(n) < 0, so −κ_nD(n) ≤ 0 and F − κ_nD(n) ≤ F < 0.)

**Upper bound X(n) ≤ c1, i.e. Z(n) ≤ D(1) = c1 − c0.** Put c = D(1). Lemma 2 is equivalent to
  (n+b)(Z(n) − c) = (n−1)(Z(n−1) − c) + (b+1)( nD(n) − (n−1)D(n−1) − c ),
because (n+b)c − (n−1)c = (b+1)c. By Lemma 4,
  nD(n) − (n−1)D(n−1) − c = (D(n) − D(1)) + (n−1)(D(n) − D(n−1)) ≤ 0.
Since Z(1) − c = 0, induction gives Z(n) ≤ c for all n. For n ≥ 2 the inequality is strict: the coefficient
(n−1) of Z(n−1) − c is positive, and the forcing term is < 0 at n = 2 because D(2) < D(1) (H(2) is strict:
ab + b < ab + a + b). ∎

So, for every n, X(n) lies in [c0, c1] when a > b, in [c1, c0] when a < b, and X(n) = 1 when a = b.
Equivalently, sup_{n ≥ 1} X(n) ≤ max(c0, c1).

## 4. Proof of the Corollary (edge A)

(C) with γ1 = γ2 reads w1µ1 ≥ w2µ2 and w1/(µ2+1) ≥ w2/(µ1+1), i.e. r ≥ c0 and r ≥ c1. Induction on n ≥ 1, claim:
SP1 is optimal at (1,n), i.e. Δ(1,n) ≥ 0. Suppose it holds for all k < n (vacuous for n = 1). The states reachable
from (1,k) under any policy stay in {n1 ≤ 1}. States (0,k) and (1,0) have a single action. So F07's hypothesis
holds, and Δ(1,n) = (w2/(b+1))(r − X(n)) ≥ (w2/(b+1))(max(c0,c1) − X(n)) ≥ 0 by Theorem A. ∎
**Exact edge-A threshold.** T_A := sup_{n≥1} X(n) = max(c0, c1). Theorem A gives ≤. For ≥: X(1) = c1. When
C1 fails strictly (r < c0), F04 gives an explicit witness state (1, n*) with Δ(1,n*) < 0. Since F04 holds for all
parameters, including γ1 = γ2, the threshold cannot be below c0. (A direct proof of X(n) → c0 is not needed here.)

## 5. Verification record (`verify_edgeA.py`, outputs in this folder)

* `sym` (sympy 1.14, rational-function simplification with n and the previous-step values as free symbols, so
  every identity holds for **all** n and all a, b): **17 identities**, including Lemma 1 (step and base), Lemma 2
  (step and base), the Lemma 3/4 fixed-point algebra, the Lemma 5 step certificate (multiplier λ = b(b+1) solved
  for, then verified), Lemma 5 base, both κ identities, Lemma 6, the Lemma 7 certificate and base, the upper-bound rewriting of §3
  (labelled "Lemma 8" in the script), and c1 − c0. Output `sym_output.txt`.
* `exact` (Fraction arithmetic, no floating point): 60 parameter sets, n = 1..500. There are 13 structured sets
  (a = b; a = b+1, where Lemma 5 is degenerate; a < 1 with κ changing sign at small n, e.g. (a,b) = (1/2, 1/10)
  where κ_n < 0 from n = 1; extreme ratios 50 vs 1/100) and 47 random rationals (numerators ≤ 40, denominators
  ≤ 12). Checked at every (set, n): Lemma 1, Lemma 2, (★), Lemma 5, the full Lemma 4 chain, Theorem A in both
  directions with strict signs, and the closed form of Cor. 7′ where applicable. Result: **122,785 exact identities and 89,500 exact inequality checks, 0 failures** (34 s,
  one core; `exact_output.txt`).
* `dp`: Δ(1,n) from the red team's exact DP (`red_team/redteam_2026-10-03/rt_dp.py::solve_fast`, imported
  read-only; it is a different algorithm from the sequence recursions) equals (w2/(b+1))(r − X(n)) exactly at
  **690** states (24 sets, n ≤ 40, γ ∈ random rationals ≠ 1; for (C)-failing sets the check runs up to the first
  violation). Δ(1,n) ≥ 0 at all **640** states of the sets where (C) holds, 8 of them exactly on the (C) boundary.
* `neg` (negative controls; each must fail and does): NC1 perturbing the U recursion (b → b + 1/10 in front of
  L(n−1)) breaks Lemma 5 in 18/20 sets and betweenness in 11/20. NC2 perturbing the L forcing
  (b/(b+n−1) → b/(b+n−1+1/10)) breaks Lemma 5 in 20/20 and betweenness in 8/20. NC3 perturbing κ_n by +1/10
  breaks Lemma 5 in 18/20 (the 2 survivors have a = b, where both sides are 0). NC4: the naive invariant
  "h(n) ≥ c0", i.e. nD(n) non-decreasing, is false (fails at n = 2 for (5, 1/10) and (10, 1/100), and at n = 4 for
  (2, 1/5)), so the obvious one-line induction does not work. NC5: the homogeneous (D, Z) cone is not invariant
  (impulse response reaches −0.515 at (50, 2)), so the forcing structure is essential. NC6: flipping the sign of
  the forcing in (★) makes Z negative at n = 2. The unperturbed control passes everything.

## 6. Caveats

* The Corollary relies on F07's edge-A identity (proof draft, red-teamed SURVIVES, exact checks at 26,051 + 690
  states). The theorem on X(n) is self-contained and elementary.
* Lemma 5 was found by summing the double-sum representation of Z (a Gosper-type telescoping) and then proved by
  induction. The proof uses only the induction, so the discovery route is irrelevant to correctness.
* Agent-written proof, checked by the same agent with sympy and exact arithmetic. Correlated evidence. Needs a
  separate red-team session and human expert review.
* Interior states (n1, n2 ≥ 2) are untouched. They have exact grid evidence only (F02).
