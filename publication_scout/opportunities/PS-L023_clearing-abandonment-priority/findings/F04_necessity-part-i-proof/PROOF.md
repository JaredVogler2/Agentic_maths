# Proof draft: Conjecture 1(i) of Chen–Gayon–Lemaire holds (conditions (C) are necessary)

Status: `PROOF_DRAFT` (written 2026-10-03 by an agent; not yet red-teamed by a separate session; not expert-reviewed).

## Setting and notation
Two job types, n_i type-i jobs at time 0, no arrivals, one server, non-preemptive and non-idling. Service X_i ~ Exp(µ_i),
lifetimes D_i ~ Exp(γ_i), abandonment only while waiting, reward w_i when a type-i job enters service. All parameters are
> 0. R(m) is the optimal value at a decision epoch with m = (m1, m2) waiting. W_u(m) is the optimal value just after a
type-u job entered service with m waiting. Δ(m) = [w1 + W1(m − e1)] − [w2 + W2(m − e2)] for m1, m2 ≥ 1. SP1 is
optimal for every initial state iff Δ(m) ≥ 0 for all m with m1, m2 ≥ 1 (if Δ(m) < 0, starting type 2 at m and then
acting optimally beats every policy that starts type 1 at m).

Write a = µ2/γ2 and α_u = µ_u/γ2 (u = 1, 2; note α_2 = a).

## Claim
If SP1 is optimal for every initial state then (C1) w1µ1 ≥ w2µ2 and (C2) w1γ1/(µ2+γ1) ≥ w2γ2/(µ1+γ2).

## Lemma 0 (two jobs; in the paper)
Δ(1,1) = [w1 + w2 µ1/(µ1+γ2)] − [w2 + w1 µ2/(µ2+γ1)] = w1γ1/(µ2+γ1) − w2γ2/(µ1+γ2). So C2 ⇔ Δ(1,1) ≥ 0.

## Lemma A (single type)
R(0,k) = f(k) := w2 Σ_{j=0}^{k−1} a/(a+j) for k ≥ 0.
*Proof.* With only type-2 jobs every non-idling policy is the same. After the first job enters service (reward w2),
k − 1 jobs wait. While j ≥ 1 jobs wait and a type-2 job is in service, the next event is an abandonment (rate γ2 j)
or a service completion (rate µ2). The completion is immediately followed by a service start (reward w2). In both
cases the waiting count drops to j − 1 and a type-2 job is again in service (memorylessness). The event is a service
start with probability µ2/(µ2 + γ2 j) = a/(a + j). Summing over j = 1, …, k − 1 and adding the first start gives f(k). ∎

## Lemma B (survivors during one service)
Suppose a type-u job enters service with no type-1 job and m type-2 jobs waiting. Let K be the number of type-2 jobs
still waiting when that service ends. Then P(K ≤ j) = π_u(j, m) := Π_{i=j+1}^{m} i/(i + α_u) for 0 ≤ j ≤ m. The
same marginal law holds if type-1 jobs are also waiting, because they abandon independently and do not affect the
type-2 count.
*Proof.* The type-2 waiting count is a pure death process with rate γ2 i in state i, killed at rate µ_u. K ≤ j iff
m − j deaths occur before the kill, which has probability Π_{i=j+1}^{m} γ2 i/(γ2 i + µ_u). ∎

## Lemma C (an extra job does not hurt)
R(1,k) ≥ R(0,k) = f(k).
*Proof.* From (1,k) the non-idling policy "serve type-2 jobs while any wait, then the type-1 job if it is still present"
earns the type-2 rewards of the single-type system from k jobs, plus a non-negative term. ∎

## Lemma D (upper bound on Δ(1, n))
For n ≥ 1: Δ(1,n) ≤ B(n) := w1 + W1(0, n) − R(0, n) = w1 − w2 L(n), with
L(n) := Σ_{j=0}^{n−1} (a/(a+j)) π_1(j, n) = Σ_{j=0}^{n−1} (a/(a+j)) Π_{i=j+1}^{n} i/(i+α_1).
*Proof.* w2 + W2(1, n−1) ≥ w2 + W2(0, n−1) = R(0, n) by Lemma C applied after the first service (the extra type-1
job can always be served last), so Δ(1,n) ≤ w1 + W1(0,n) − R(0,n). No type-1 job remains after the first service, so
W1(0, n) = E f(K) with K ~ K^{(1)}_n (Lemmas A, B). Since f(k) = w2 Σ_{j≥0} (a/(a+j)) 1{k > j},
f(n) − E f(K) = w2 Σ_{j=0}^{n−1} (a/(a+j)) P(K ≤ j) = w2 L(n). ∎
(Interpretation: L(n) is the expected number of type-2 service starts lost by spending one type-1 service first.)

## Lemma E (limit of the bound)
L(n) → a/α_1 = µ2/µ1, hence B(n) → w1 − w2 µ2/µ1 = (w1µ1 − w2µ2)/µ1 as n → ∞.
*Proof.* π_1(j, n) = Γ(n+1) Γ(j+1+α_1) / (Γ(j+1) Γ(n+1+α_1)). The estimate Γ(x+α)/Γ(x) = x^α (1 + O(1/x)),
uniform for x ≥ 1, gives π_1(j, n) = ((j+1)/(n+1))^{α_1} (1 + ε_{j,n}) with |ε_{j,n}| ≤ C/(j+1). Also
a/(a+j) = (a/(j+1))(1 + O(1/(j+1))). The main term (1/(n+1)) Σ_{j=0}^{n−1} a ((j+1)/(n+1))^{α_1 − 1} is a Riemann
sum of the integrable, monotone function a x^{α_1−1} on (0,1], so it converges to a ∫_0^1 x^{α_1−1} dx = a/α_1.
The error terms are bounded by C' Σ_{j<n} (j+1)^{α_1−2} / (n+1)^{α_1}. This tends to 0: it is O(n^{−α_1}) if
α_1 < 1, O(log n / n) if α_1 = 1, and O(log n / n) or O(1/n) if α_1 > 1. ∎
(A full write-up should state the constant in the Gamma-ratio bound explicitly, e.g. via Wendel's/Gautschi's
inequality applied to the fractional part of α_1.)

## Proof of the claim
If C2 fails, Δ(1,1) < 0 (Lemma 0). If C1 fails, lim_n B(n) < 0 (Lemma E), so Δ(1,n) ≤ B(n) < 0 for all large n
(Lemma D). In either case SP1 is strictly suboptimal from some initial state. ∎

## Remarks
* B(n) = w1 − w2 L(n) does not depend on γ1 (identity B(n) = w1 + W1(0,n) − R(0,n) = w1 − w2 L(n) checked exactly at 18 points). For C1-violating parameters, n* = min{n : B(n) < 0} is an explicit witness state (1, n*).
  It is computable exactly in O(n*) rational operations (`work/A2_necessity_bound/necessity_bound.py`).
* In the homogeneous case µ1 = µ2 this reproves the necessity of w1 ≥ w2 (Theorem 1, Lemma 3 of the paper) without
  the paper's Lemma 1 (R(n,1) = R(n,2)). Lemma 1 fails for heterogeneous service, which is presumably why the paper
  left (i) as a conjecture. The ROADEF 2021 abstract (S2) says necessity was proved "when allowing preemption" only.
* Checks: exact rational evaluation of B(n) up to n = 3000 for 6 parameter vectors (convergence to the limit visible);
  Δ(1,n) ≤ B(n) verified exactly at 591 states against the full DP.
