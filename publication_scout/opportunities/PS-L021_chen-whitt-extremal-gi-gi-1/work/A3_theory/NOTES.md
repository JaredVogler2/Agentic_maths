# A3 theory notes (2026-10-02)

Status: proof sketch (n = 1) and mechanism explanation (n = 2). Agent-written, not expert-checked.

## 1. n = 1 holds for every k >= 2 and every G (proof sketch, `PROOF_DRAFT`)
W_1 = (V − U)^+ (W_0 = 0; the same argument works for any independent W_0 >= 0 by replacing V with W_0 + V).
E[W_1^k] = E φ(U) with φ(u) = E[((V − u)^+)^k]. For k >= 2, φ is C^1 and φ''(u) = k(k−1) E[((V − u)^+)^{k−2}]
(for k = 2: 2 P(V > u)), which is nonincreasing in u. So φ' is concave.

*Upper bound.* Put t = 1 + c² (the upper atom of F_0). Let q be the quadratic with q(0) = φ(0), q(t) = φ(t),
q'(t) = φ'(t), and r = φ − q. Then r(0) = r(t) = r'(t) = 0 and r' is concave. By Rolle r'(ξ) = 0 for some ξ in (0, t).
A concave function vanishing at ξ < t is >= 0 on [ξ, t] and <= 0 outside it, so r decreases on [0, ξ], increases on
[ξ, t] and decreases on [t, M]; with r(0) = r(t) = 0 this gives r <= 0 on [0, M]. Hence for every F in P_2(1,c²,[0,M]),
E φ(U) <= E q(U) = E q(U_0) = E φ(U_0), U_0 ~ F_0 (q is quadratic, so E q depends only on the first two moments).

*Lower bound.* With s = 1 − c²/(M−1) (lower atom of F_u), take q with q(s) = φ(s), q'(s) = φ'(s), q(M) = φ(M);
r = φ − q has r(s) = r'(s) = r(M) = 0 and r'(ζ) = 0 for some ζ in (s, M); concavity of r' gives r >= 0 on [0, M], hence
E φ(U) >= E φ(U_u).

This is the classical Tchebycheff-system / "3-concavity" argument (Karlin & Studden 1966 — attribution
UNVERIFIED_FROM_MEMORY for the exact theorem number). It is consistent with every computation: 0 violations at n = 1 in
all screens, and the n = 1 negative controls in `verification/verify_transient.py`.

## 2. Why it fails for n >= 2 (mechanism)
Write W_2 = max(0, X_1, X_1 + X_0), X_i = V_i − U_i. E[W_2^k] = Σ F(u_0) F(u_1) h(u_0, u_1) is a *quadratic* functional of F.
* In the **last** interarrival time u_1, h(u_0, ·) is of the n = 1 type (third-derivative <= 0 in the measure sense),
  so replacing that coordinate's law by F_0 always increases the moment.
* In the **first** interarrival time u_0, W_2 = max(A, Z − u_0) with A = max(0, X_1) >= 0, Z = X_1 + V_0. For fixed
  (a, z) the map g(u) = max(a, z − u)^k has g'' = k(k−1)(z−u)^{k−2} 1{u < z−a} + k a^{k−1} δ_{z−a}(u): a **positive
  point mass** in g'' whenever a > 0, so g'' is not nonincreasing and the Tchebycheff argument does not apply. This is
  exactly the defect that the 2022 correction found in Lemma 5 (shifted positive parts (X − a)^+ do not inherit the
  ordering). After averaging over A and Z the point masses become terms in the density of Z − A (or atoms when G has
  atoms), and they can dominate.
* Consequence (instance C1, exact): F_0 is **not even a first-order stationary point** of max_F E[W_2(F,G)^2] over
  P_2(1, 1/10, [0, 6/5]). With ψ(u) = (E h(u,U) + E h(U,u))/2 (U ~ F_0) and q the quadratic touching ψ at 0 and
  (doubly) at 1 + c² = 11/10, ψ − q > 0 on the grid points of [141/125, 6/5] (max ≈ 2.98e−3 at u = 1191/1000), so
  moving mass beyond the service atom 9/8 increases the objective (`stationarity.py`, `stationarity.out`). The exact
  gain realised by F_A is 163767/64009000.
* The violations are largest for small c² (F close to deterministic), ρ close to 1, and G with an atom near the mean
  interarrival time (here 9/8 vs 1): then the walk's small positive and negative increments X = V − U near 0 are
  controlled by where F puts its upper atom relative to G's atom, and the first-step effect beats the last-step effect.
  This heuristic is an observation, not a proof.

## 3. What would still be true (proof idea, not attempted beyond n = 1)
* Coordinatewise: replacing only the law of the **last** interarrival time by F_0 (resp. F_u) increases (decreases)
  E[W_n^k] for every n and k >= 2 (same argument as §1 with V replaced by W_{n−1} + V_{n−1}). This weaker statement is
  a theorem by §1; display (1) needs it for all coordinates simultaneously, which is what fails.
* For n = ∞ the counterexamples in F02 show that line 1 fails for k = 2, 3, 4 on the upper side and k = 2 on the lower
  side, so no "steady-state only" rescue exists without extra hypotheses on G (e.g. complete monotonicity or a
  log-concave density — untested).
