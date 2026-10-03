# Edge reduction for γ1 = γ2 (derivation; PROOF_DRAFT for the identities)

Normalise γ1 = γ2 = 1 (time unit) and write r = w1/w2. Notation: f2(k) = R(0,k)/w2 = Σ_{j<k} µ2/(µ2+j) (Lemma A of
F04 with a = µ2). L(k; a, α) = Σ_{j=0}^{k−1} (a/(a+j)) Π_{i=j+1}^{k} i/(i+α), which satisfies
L(k) = (k/(k+α)) (L(k−1) + a/(a+k−1)) with L(0) = 0. K'_u(n) is the number of survivors among n waiting jobs during
one type-u service; with a common abandonment rate, P(K'_u(n) ≤ j) = Π_{i=j+1}^{n} i/(i+µ_u).

**Key fact (exchangeability).** If γ1 = γ2, then during any service all waiting jobs survive independently with the
same conditional probability e^{−X}. So the label of a particular waiting job is independent of the total number of
survivors. If one marked job is among n waiting jobs, then (marked job survives, number of other survivors) has the
law of (J, K'−1 on {J = 1}) with P(J = 1 | K' = k) = k/n.

## Edge A (n1 = 1)
Assume SP1 is optimal at (1,k) for every k < n. With one type-1 job and n type-2 jobs,
Δ(1,n) = [w1 + W1(0,n)] − [w2 + W2(1,n−1)]. Write S(k) = w1 + W1(0,k) (serve the type-1 job now; S(0) = w1) and
B(k) = S(k) − R(0,k) = w1 − w2 L(k; µ2, µ1) (F04, Lemma D). By the induction hypothesis
W2(1,n−1) = E[I·S(K) + (1−I)·R(0,K)], where (I, K) = (type-1 survival, type-2 survivors) after the first type-2
service. Since w2 + E R(0,K) = R(0,n),

  Δ(1,n) = B(n) − E[I·B(K)] = B(n) − E[(K'/n) B(K'−1)]   (exchangeability, K' = K'_2(n))
         = w2 [ r/(µ2+1) − M(n) ],    M(n) = L(n) − E[(K'/n) L(K'−1)],

using E[K']/n = µ2/(µ2+1). Interpretation: M(n) is the expected number of extra type-2 services gained by serving
one type-2 job before the type-1 job.
Consequence: SP1 is optimal at every state (1,n), n ≥ 1, iff r ≥ T_A(µ1,µ2) := sup_{n≥1} (µ2+1) M(n). Here
(µ2+1)M(1) = (µ2+1)/(µ1+1) (this is C2) and (µ2+1)M(n) → µ2/µ1 (this is C1).

## Edge B (n2 = 1)
Assume SP1 is optimal at (k,1) for every k < n. Let f1(k) = R(k,0) = w1 Σ_{j<k} µ1/(µ1+j). Under SP1 from (k,1),
the type-1 jobs are cleared first, and the lone type-2 job is served iff it outlives the clearing. Starting with a
type-1 job in service and j waiting, the success probability ψ(j) satisfies ψ(j) = ((µ1+j)/(µ1+j+1)) ψ(j−1) and
ψ(0) = µ1/(µ1+1). Each event (a completion followed by the next start, or a type-1 abandonment) lowers j by one,
and the type-2 job abandons at rate 1. Hence ψ(j) = µ1/(µ1+j+1), and V_SP1(k,1) = f1(k) + w2 µ1/(µ1+k) for
k ≥ 0. Then w1 + W1(n−1,1) = f1(n) + w2 E[J µ1/(µ1+K)], with (K, J) the survivors after the first type-1 service.
Also w2 + W2(n,0) = w2 + E f1(K'_2(n)) = f1(n) + w2 − w1 L(n; µ1, µ2). By exchangeability,

  Δ(n,1) = w1 L(n; µ1, µ2) − w2 + w2 E[(K'/n) µ1/(µ1 + K' − 1)],   K' = K'_1(n).

Consequence: SP1 is optimal at every state (n,1) iff r ≥ T_B(µ1,µ2) := sup_{n≥1} (1 − E_B(n))/L(n; µ1, µ2), with
E_B(n) = E[(K'/n) µ1/(µ1+K'−1)]. At n = 1 the bound is (µ2+1)/(µ1+1) (C2), and as n → ∞ it tends to µ2/µ1 (C1).

## What this reduces Conjecture 1(ii) to on the edges (case γ1 = γ2)
(ii) restricted to the two edges ⇔ T_A(µ1,µ2) ≤ max(µ2/µ1, (µ2+1)/(µ1+1)) and T_B(µ1,µ2) ≤ the same, for all
µ1, µ2 > 0. These are inequalities between explicit sequences in one integer variable and two real parameters.
The (C) threshold is the larger of the two endpoint values (n = 1 and n → ∞), so the edge conjecture says that
neither sequence (µ2+1)M(n) nor (1 − E_B(n))/L(n) overshoots both of its endpoints. A monotonicity proof for these
sequences would prove (ii) on the edges for γ1 = γ2, the analogue of Argon–Ziya–Righter's Proposition 7
(w1 = w2, min(n1,n2) ≤ 1).

## Checks
`work/A4_strip_reduction/strip_formulas.py check`: both identities equal the exact DP value at 322 edge states (5
parameter vectors, n ≤ 40, while SP1 is optimal below). The float scan of T_A and T_B is in F07's FINDING.md.

## Edge B is proved (γ1 = γ2): simplification and induction
**Simplification.** E_B(n) = E[(K'/n) µ1/(µ1+K'−1)] is the probability that, under SP1 from (n,1), the lone type-2
job is eventually served. By the ψ computation this equals ψ(n−1) = µ1/(µ1+n). Hence, while SP1 is optimal below on
the edge,
  Δ(n,1) = w2 [ r L1(n) − n/(µ1+n) ],  L1(n) = L(n; µ1, µ2).
Checked exactly against the DP and against the distributional formula (690 checks, `strip_formulas.py`, log in LOG.md).

**Recursion.** Let a = µ1, b = µ2 and Q(n) = (a+n) L1(n)/n, so Δ(n,1) = w2 (n/(a+n)) [r Q(n) − 1]. From
L1(n) = (n/(n+b)) (L1(n−1) + a/(a+n−1)):
  Q(n) = (a+n) [ (n−1) Q(n−1) + a ] / [ (n+b)(a+n−1) ],  Q(1) = (a+1)/(b+1),  Q(n) → a/b.
With D(n) = Q(n) − a/b this becomes
  (n+b)(a+n−1) D(n) = (a+n)(n−1) D(n−1) + a(b−a)/b,  D(1) = (b−a)/(b(b+1)).

**Lemma (betweenness).** For all n ≥ 1, D(n) lies between 0 and D(1), i.e. Q(n) lies between a/b and (a+1)/(b+1).
*Proof.* If a = b then D ≡ 0. If a < b: the forcing term a(b−a)/b is > 0, so D(n−1) ≥ 0 ⇒ D(n) > 0; and
D(n−1) ≤ D(1) ⇒ D(n) ≤ D(1) ⇔ a(b−a)/b ≤ [ (n+b)(a+n−1) − (a+n)(n−1) ] D(1) = [ b(a+n−1) + a ] (b−a)/(b(b+1))
⇔ a(b+1) ≤ b(a+n−1) + a ⇔ 0 ≤ b(n−1). If a > b, the same two computations with all inequalities reversed give
D(1) ≤ D(n) < 0. ∎

**Theorem (edge B, γ1 = γ2).** If (C) holds, then SP1 is optimal from every initial state (n, 1), n ≥ 1.
*Proof.* (C) with γ1 = γ2 reads r ≥ max(b/a, (b+1)/(a+1)) = 1/min(a/b, (a+1)/(b+1)). By the Lemma,
Q(n) ≥ min(a/b, (a+1)/(b+1)), so r Q(n) ≥ 1. By induction on n (the edge {n2 ≤ 1} is closed under the dynamics, and
Δ(1,1) ≥ 0 is C2), the formula Δ(n,1) = w2 (n/(a+n)) (r Q(n) − 1) ≥ 0 holds for every n. ∎

## Edge A: sign structure verified symbolically for small n (all parameters)
For n = 1..16 (`edgeA_symbolic.py 16`, 31 identities), sympy gives the exact factorisations
(b+1)M(n) − b/a = (a−b)·P_n/D1_n and (b+1)M(n) − (b+1)/(a+1) = (b−a)·R_n/D2_n, where P_n, R_n, D1_n, D2_n have only
non-negative coefficients. So (b+1)M(n) lies between (b+1)/(a+1) and b/a for all a, b > 0 at these n, and the edge-A
inequality holds there. A proof for all n, e.g. a betweenness invariant for the two-dimensional recursion
(L(n), U(n)), is open.

## Edge B for general γ1, γ2 (identity checked exactly; added late in the run)
The edge-B derivation uses exchangeability only through E_B(n), and E_B(n) is simply the probability that the
lone type-2 job is served under SP1 from (n,1). For general rates that probability is
ψ(n−1) = Π_{i=0}^{n−1} (µ1 + iγ1)/(µ1 + iγ1 + γ2), by the same first-step argument. So, while SP1 is optimal below on
the edge, Δ(n,1) = w1 L(n; µ1/γ1, µ2/γ1) − w2 [1 − ψ(n−1)] holds for all parameters. `edgeB_general.py` checks it
against the exact DP at 372 edge states (40 random rational points plus CGL Table 1 row 3), and it is exact. It
reproduces the Table 1 γ1 > γ2 counterexample: first negative at n = 10, value −7.954431e−06, the DP's Δ(10,1).
Consequence: on the edge n2 = 1, SP1 is optimal iff w1 L(n; µ1/γ1, µ2/γ1) ≥ w2 [1 − ψ(n−1)] for all n, a
one-dimensional criterion for every parameter vector. Its analysis for w1 = w2 (AZR) and in general is future work.
