# Four-worker bucket brigades with fastest-to-slowest teams: every orbit reaches the standard cycle or lands exactly on one of four exceptional periodic orbits

PS-L025 · Theorem A write-up (ladder level 6 draft) · 2026-10-03 · Status: `PROOF_DRAFT`. The proof is complete and
self-contained. Its reviewers so far are AI agents of one model family. No human has read it.

**Tags used below.**
- **[PROVED]**: proved in this note by hand. A reader can check it with pencil and paper.
- **[COMPUTER-VERIFIED (exact)]**: checked by exact symbolic or rational computation in
  `verification/theorem_a_certificates.py`. The section label (C0 to C7) is given; the log is
  `verification/logs/theorem_a_certificates_20261003.log`.
- **[OBSERVED]**: finite experimental evidence only. Nothing in the proof depends on it.

Every algebraic identity in the proof is short enough to expand by hand, and each one is also machine-checked.

Merged from: findings F01, F03, F04, F05, F06; the red-team reports `red_team/REDTEAM_2026-10-03.md` and
`red_team/C8_BLIND_RECONSTRUCTION_2026-10-03.md` (blind proof plus comparison); and the scripts in `red_team/C8_blind/`
and `red_team/C8_compare/`. The certificate script was written for this note and imports none of them.

---

## 1. Model and statement

**Model.** This is the no-station bucket brigade of Alghouass, Driouch, Lagmah and Meunier [S1, Sec. 1.2]: constant
speeds, blocking, instantaneous walk-back. *Source status:* [S1] = arXiv:2604.17127v1 (2026). Sec. 1.2 was read in full
text by the C8 blind agent and the deep-dive agent on 2026-10-03 (`literature/SOURCES.md`). The present author did
**not** re-read [S1] for this write-up, so the paraphrase below is taken from those records.

The model: workers 1, …, n sit on the line [0, 1] in this order and never pass each other. Worker i has constant speed
v_i > 0.
- A worker strictly behind its successor walks at its own speed.
- A worker that has caught up with its successor walks at min(own speed, successor's current speed). This is blocking.
- When worker n reaches 1, it completes an item. Instantly, worker n walks back and takes over worker n−1's item at
  worker n−1's position, worker n−1 takes over worker n−2's item, and so on. Worker 1 walks back to 0 and starts a new
  item. This is the **reset**.

The state just after a reset is x = (x_1, …, x_n) with x_1 = 0 ≤ x_2 ≤ … ≤ x_n ≤ 1.

Throughout, **n = 4** and the speeds are **strictly decreasing**: v_1 > v_2 > v_3 > v_4 > 0. Put

  r_j := v_j / v_4 (so r_1 > r_2 > r_3 > r_4 = 1),  s := 1 − x_4.

**Gap coordinates.** Let d_k := x_{k+1} − x_k for k = 1, …, 4, with x_5 := 1. Then d ≥ 0 and Σ_k d_k = 1, so the state
space is the standard 3-simplex Δ, and s = d_4. The zero set is Z(x) := {k : d_k = 0} and the glue count is
g(x) := |Z(x)|. We have g ≤ 3, because the gaps sum to 1. Indices of gaps are cyclic mod 4, and
rot(Z) := {k + 1 mod 4 : k ∈ Z}, with representatives in {1, 2, 3, 4}.

**Standard 4-cycle.** In x-coordinates (x_2, x_3, x_4) it is
(0,0,0) → (1,1,1) → (0,1,1) → (0,0,1) → (0,0,0). Its states are exactly the 4 states with g = 3, namely the unit gap
vectors e_4 → e_1 → e_2 → e_3 → e_4.

> **Theorem A.** Let n = 4 and v_1 > v_2 > v_3 > v_4 > 0. Let F be the reset map. For every initial state x ∈ Δ there
> is a finite t_0 ≥ 0 such that F^{t_0}(x) lies on exactly one of the following five periodic orbits:
> 1. the standard 4-cycle (g = 3);
> 2. the balanced fixed point x* = (0, r_1, r_1+r_2, r_1+r_2+r_3)/(r_1+r_2+r_3+1) (g = 0). In this case t_0 = 0, so
>    x = x*;
> 3. a 4-cycle O_1 with one zero gap (g = 1);
> 4. a 4-cycle O_adj with two cyclically adjacent zero gaps (g = 2);
> 5. a 2-cycle O_opp with two opposite zero gaps (g = 2).
>
> All five orbits exist for every strictly decreasing speed vector. Closed forms are in Section 7. No orbit converges
> to an exceptional orbit without landing on it exactly, and there is no other asymptotic behaviour.

Status: **[PROVED]**, with every symbolic identity also **[COMPUTER-VERIFIED (exact)]**. Theorem A combines F03
(dichotomy, "at most four") and F06 ("exactly four").

**Scope.** The theorem says nothing about how large the basins are. In particular it does not prove that the
exceptional set has Lebesgue measure zero (Section 10).

## 2. The reset map

**Proposition 2.1 (closed form) [PROVED; COMPUTER-VERIFIED (exact), C0].** For any positive speeds, put z_n := 1 and
z_i := min(x_i + r_i s, z_{i+1}) for i = n−1, …, 1. Then F(x) = (0, z_1, …, z_{n−1}). Equivalently,
x'_{i+1} = min(1, min_{i≤j≤n−1}(x_j + r_j s)).

*Proof.* Let y_i(t) be the position of worker i at time t after the reset. Worker n is never blocked, so
y_n(t) = x_n + v_n t, and it reaches 1 at T = (1 − x_n)/v_n = s/v_n.

We show by downward induction on i that on [0, T]

  y_i(t) = w_i(t) := min(x_i + v_i t, y_{i+1}(t)),

and that y_i is concave and piecewise linear. For i = n this holds, since y_n is linear.

Assume it for i+1 and put h(t) := y_{i+1}(t) − x_i − v_i t. This h is concave, and h(0) = x_{i+1} − x_i ≥ 0. By
concavity, {t ∈ [0,T] : h(t) ≥ 0} is a closed interval [0, τ]. On (τ, T] we have h < 0.

- On [0, τ), the right derivative of h is ≥ 0 wherever h = 0 (h stays ≥ 0 to the right). So whenever worker i touches
  worker i+1 there, y'_{i+1} ≥ v_i, and worker i moves at min(v_i, y'_{i+1}) = v_i. Elsewhere it is strictly behind and
  free. Hence y_i(t) = x_i + v_i t = w_i(t) on [0, τ].
- If τ < T, then h(τ) = 0, and h < 0 just after τ, so the right derivative of h at τ is ≤ 0. By concavity it stays
  ≤ 0 on [τ, T], so y'_{i+1} ≤ v_i there. The blocking rule therefore keeps worker i glued to worker i+1, and
  y_i = y_{i+1} = w_i on [τ, T].

Finally, w_i is the minimum of a line and a concave function, so it is concave.

At the reset, z_i = y_i(T) = min(x_i + r_i s, z_{i+1}) and z_n = y_n(T) = 1. The new state is x'_1 = 0 and
x'_{i+1} = z_i. ∎

Well-posedness of the blocking ODE (uniqueness of the piecewise-linear motion) is taken from the model definition
[S1, Sec. 1.2.2]. As a check, certificate C0 compares the closed form with an independent event-driven exact simulation
of the blocking rules on 3000 random rational states (n = 2..5, both strictly decreasing and arbitrary speeds, 30% with
forced coincidences): 0 mismatches. The same comparison appears in F01 (verify_all V1) and C8 (20,000 resets).

**Convention at s = 0.** If x_n = 1, then T = 0 and the reset happens at once: F(x) = (0, x_1, …, x_{n−1}). This is
what the closed form gives, and the standard cycle uses it. It matches ADLM's treatment of the n = 3 state (θ, 1) as
recorded in F01.

In gap coordinates, F(x) has gaps d'_k = z_k − z_{k−1} (k = 1..4, z_0 := 0).

## 3. Glue is never lost, and the rigid phase

**Lemma 1 (glue is never lost) [PROVED].** This needs only r_1 ≥ r_2 ≥ … ≥ r_n = 1. If d_k = 0 with k ≤ n−1, then
d'_{k+1} = 0. If d_n = 0, then d'_1 = 0. Hence Z(F x) ⊇ rot(Z(x)), and g(F x) ≥ g(x).

*Proof.*
- Let k ≤ n−1 with x_k = x_{k+1}. Then x_k + r_k s ≥ x_{k+1} + r_{k+1} s. If k+1 ≤ n−1, the right side is
  ≥ z_{k+1} by the definition of z_{k+1}. If k+1 = n, it equals x_n + s = 1 = z_n. Either way
  z_k = min(x_k + r_k s, z_{k+1}) = z_{k+1}, so d'_{k+1} = z_{k+1} − z_k = 0.
- If d_n = 0, then s = 0 and z_1 = min(x_1, z_2) = min(0, z_2) = 0, so d'_1 = 0.

rot is injective, so |Z(Fx)| ≥ |Z(x)|. ∎

For i ∈ {1, …, n}, define the **leader** L(i) := min{ j ≥ i : j = n or d_j > 0 }. This is the front worker of i's
cluster.

**Lemma 2 (rigid phase) [PROVED].** Let Z = Z(x). If g(Fx) = g(x), then:
- Z(Fx) = rot(Z);
- z_i = x_i + r_{L(i)} s for every i;
- d' = M_Z d, where M_Z is the linear map

  (M_Z d)_1 = r_{L(1)} d_4,  (M_Z d)_k = d_{k−1} + (r_{L(k)} − r_{L(k−1)}) d_4  (k = 2, 3, 4).

*Proof.* Lemma 1 and equal cardinalities give Z(Fx) = rot(Z). Now argue by downward induction.
- z_n = 1 = x_n + r_n s.
- Let i ≤ n−1. If d_i = 0, then L(i) = L(i+1), x_i = x_{i+1}, and z_i = z_{i+1} (proof of Lemma 1). Hence
  z_i = x_{i+1} + r_{L(i+1)} s = x_i + r_{L(i)} s.
- If d_i > 0, then L(i) = i. Suppose z_i = z_{i+1}. Then d'_{i+1} = 0, so i+1 ∈ Z(Fx) = rot(Z) and i ∈ Z, a
  contradiction. So z_i < z_{i+1}, and the minimum is attained at x_i + r_i s.

Then d'_1 = z_1 = r_{L(1)} s, and d'_k = z_k − z_{k−1} = d_{k−1} + (r_{L(k)} − r_{L(k−1)}) s, with s = d_4. ∎

Ties are allowed in Lemma 2. A free worker that catches its successor exactly at the reset time creates a new zero gap,
so that step does not have g(Fx) = g(x). This point was attacked on 9,627 engineered tie states in the C8 comparison:
0 violations [OBSERVED].

**Lemma 3 (regime criterion; converse of Lemma 2) [PROVED].** Let Z = Z(x) and d' := M_Z d. If d'_k > 0 for every
k ∉ rot(Z), then F(x) has gap vector d'. In particular Z(Fx) = rot(Z).

*Proof.* Put w_i := x_i + r_{L(i)} s, so w_n = 1. By construction w_k − w_{k−1} = d'_k, with w_0 := 0. We show
z_i = w_i by downward induction.
- z_n = 1 = w_n.
- If d_i = 0, then z_i = z_{i+1} (proof of Lemma 1), and w_i = w_{i+1} because x_i = x_{i+1} and L(i) = L(i+1).
- If d_i > 0, then z_i = min(x_i + r_i s, z_{i+1}) = min(w_i, w_{i+1}). Since i ∉ Z we have i+1 ∉ rot(Z), so
  w_{i+1} − w_i = d'_{i+1} > 0, and z_i = w_i. ∎

**Elementary properties of M_Z [PROVED; COMPUTER-VERIFIED (exact), C1].**
- (a) Σ_k (M_Z d)_k = Σ_k d_k. The sum telescopes to d_1 + … + d_{n−1} + r_n d_4.
- (b) M_Z maps the face F_Z := {d : d_k = 0 for all k ∈ Z} into F_{rot Z}. If k ∈ Z with k ≤ 3, then
  (M_Z d)_{k+1} = d_k + 0 = 0 since L(k) = L(k+1). If 4 ∈ Z, then (M_Z d)_1 = r_{L(1)} d_4 = 0.
- (c) If 4 ∈ Z, then M_Z acts on F_Z as the rotation (d_1, d_2, d_3, 0) ↦ (0, d_1, d_2, d_3).

Certificate C1 does not use the leader formula as its input. For every Z with |Z| ≤ 2 (11 sets), it starts from
z_i = min(x_i + r_i s, z_{i+1}) with symbolic gaps on F_Z. It resolves each min by the branch that Lemma 1 (for i ∈ Z)
or the rigid-phase hypothesis (for i ∉ Z) dictates; the branch for i ∈ Z is certified by the identity
(x_i + r_i s) − (x_{i+1} + r_{i+1} s) = (r_i − r_{i+1}) s on F_Z. It then extracts the Jacobian. C1 checks that the
result equals the leader formula and the hand-written matrices of Section 4, and it checks (a) and (b) identically in
r.

## 4. Rotation classes and the face maps

Suppose g is constant from time t_0 on. Then Z_{t+1} = rot(Z_t) and d_{t+1} = M_{Z_t} d_t for all t ≥ t_0 (Lemma 2).
With n = 4 and |Z| ≤ 2, the rotation classes and their minimal rotation periods p are:

| class | members | p |
|---|---|---|
| empty | ∅ | 1 |
| one | {1}, {2}, {3}, {4} | 4 |
| adjacent | {1,2}, {2,3}, {3,4}, {4,1} | 4 |
| opposite | {1,3}, {2,4} | 2 |

On F_Z, write M_Z in the coordinates (d_f)_{f ∉ Z} of F_Z and (d_g)_{g ∉ rot Z} of F_{rot Z}, each listed in increasing
order. The step maps below are read off the leader formula. They are **[PROVED]** (direct substitution of L) and match
the symbolic derivation exactly **[COMPUTER-VERIFIED (exact), C1]**.

| Z | L(1..4) | d' = M_Z d on F_Z |
|---|---|---|
| ∅ | 1,2,3,4 | (r_1 d_4, d_1 + (r_2−r_1)d_4, d_2 + (r_3−r_2)d_4, d_3 + (1−r_3)d_4) |
| {1} | 2,2,3,4 | (r_2 d_4, 0, d_2 + (r_3−r_2)d_4, d_3 + (1−r_3)d_4) |
| {2} | 1,3,3,4 | (r_1 d_4, d_1 + (r_3−r_1)d_4, 0, d_3 + (1−r_3)d_4) |
| {3} | 1,2,4,4 | (r_1 d_4, d_1 + (r_2−r_1)d_4, d_2 + (1−r_2)d_4, 0) |
| {4} | (s = 0) | (0, d_1, d_2, d_3) |
| {1,2} | 3,3,3,4 | (r_3 d_4, 0, 0, d_3 + (1−r_3)d_4) |
| {2,3} | 1,4,4,4 | (r_1 d_4, d_1 + (1−r_1)d_4, 0, 0) |
| {3,4}, {4,1} | (s = 0) | rotation: (0, d_1, d_2, 0), resp. (0, 0, d_2, d_3) |
| {1,3} | 2,2,4,4 | (r_2 d_4, 0, d_2 + (1−r_2)d_4, 0) |
| {2,4} | (s = 0) | (0, d_1, 0, d_3) |

**Return maps.** For Z_0 in a class of period p, put P_{Z_0} := M_{rot^{p−1} Z_0} ∘ … ∘ M_{Z_0}. This is a linear map of
F_{Z_0} into itself that preserves Σd. It therefore restricts to an affine self-map of H_{Z_0} := F_{Z_0} ∩ {Σd = 1},
whose linear part is P_{Z_0} restricted to the direction space V_{Z_0} := F_{Z_0} ∩ {Σd = 0}. In the free coordinates,
P_{Z_0} is a square matrix Q with column sums 1. So (1,…,1) is a left eigenvector for the eigenvalue 1 (the "sum"
direction), and

  det(λ − Q) = (λ − 1) · χ_{Z_0}(λ),  where χ_{Z_0} is the characteristic polynomial of P_{Z_0} on V_{Z_0}.

Cyclic rotations of a product of square matrices have the same characteristic polynomial, so χ depends only on the
class. C2 also checks every phase directly.

**Characteristic polynomials [PROVED; COMPUTER-VERIFIED (exact), C2].**

1. **Empty, p = 1.** M_∅ is the 4×4 matrix with ones on the subdiagonal and last column
   (r_1, r_2−r_1, r_3−r_2, 1−r_3)ᵀ. It is a companion matrix, so
   det(λ − M_∅) = λ^4 + (r_3−1)λ^3 + (r_2−r_3)λ^2 + (r_1−r_2)λ − r_1 = (λ−1)(λ^3 + r_3λ^2 + r_2λ + r_1). Hence
   **χ_∅(λ) = λ^3 + r_3 λ^2 + r_2 λ + r_1.** This is the polynomial of F04 at the balanced fixed point.

2. **One zero gap, p = 4.** Start at Z_0 = {4}, d = (a, b, c, 0), and apply M_{4}, M_{1}, M_{2}, M_{3} in turn:
   - (0, a, b, c);
   - (r_2 c, 0, e_3, e_4), with e_3 = a + (r_3−r_2)c and e_4 = b + (1−r_3)c;
   - (r_1 e_4, r_2 c + (r_3−r_1)e_4, 0, f_4), with f_4 = e_3 + (1−r_3)e_4;
   - (r_1 f_4, r_1 e_4 + (r_2−r_1) f_4, r_2 c + (r_3−r_1) e_4 + (1−r_2) f_4, 0).

   The determinant of Q is the product of the determinants of the four restricted 3×3 steps: 1, r_2, r_1, r_1. (Each of
   M_{1}, M_{2}, M_{3} is a companion-type matrix [[0,0,ρ],[1,0,·],[0,1,·]] with ρ = r_2, r_1, r_1.) So
   **D := det Q = r_1^2 r_2.** Reading the diagonal of Q,

   tr Q = 2r_1 + r_2 + (1−r_3)(r_2 + r_3 − 2r_1) + (1−r_2)(r_3 − r_2) + (1−r_2)(1−r_3)^2,

   which expands to 1 + 2r_1r_3 + r_2^2 − r_2r_3^2. With eigenvalue 1 removed,
   **χ_1(λ) = λ^2 − Tλ + D**, where T := 2r_1r_3 + r_2^2 − r_2r_3^2 and D = r_1^2 r_2.
   This was cross-checked against exact finite differences of the true map at 400 speed vectors in the C8 comparison.

3. **Adjacent, p = 4.** The restricted steps, in the coordinates of the free gaps, are:
   - {1,2}: (d_3, d_4) ↦ (d_1, d_4) = (r_3 d_4, d_3 + (1−r_3) d_4), with determinant −r_3;
   - {2,3}: (d_1, d_4) ↦ (d_1, d_2) = (r_1 d_4, d_1 + (1−r_1) d_4), with determinant −r_1;
   - {3,4} and {4,1}: identity in these coordinates.

   So det Q = r_1 r_3. Q is 2×2 and has eigenvalue 1, so **χ_adj(λ) = λ − r_1 r_3.**

4. **Opposite, p = 2.** The restricted steps are:
   - {1,3}: (d_2, d_4) ↦ (d_1, d_3) = (r_2 d_4, d_2 + (1−r_2) d_4), with determinant −r_2;
   - {2,4}: identity.

   So **χ_opp(λ) = λ + r_2.**

## 5. Lemma E_4: every face return map is expanding

**Lemma E_4 [PROVED; identities COMPUTER-VERIFIED (exact), C3].** If r_1 > r_2 > r_3 > 1, then every root of χ_∅, χ_1,
χ_adj and χ_opp has modulus > 1.

*Proof.*

*Empty.* χ_∅(0) = r_1 ≠ 0, and λ is a root of χ_∅ iff μ = 1/λ is a root of
q(μ) := μ^3 χ_∅(1/μ) = 1 + r_3 μ + r_2 μ^2 + r_1 μ^3. Moreover

  (1 − μ) q(μ) = 1 + (r_3−1)μ + (r_2−r_3)μ^2 + (r_1−r_2)μ^3 − r_1 μ^4,

and all four coefficients 1, r_3−1, r_2−r_3, r_1−r_2 are strictly positive. Suppose q(μ) = 0 with |μ| ≥ 1. Then

  r_1|μ|^4 ≤ 1 + (r_3−1)|μ| + (r_2−r_3)|μ|^2 + (r_1−r_2)|μ|^3 ≤ (1 + (r_3−1) + (r_2−r_3) + (r_1−r_2)) |μ|^3 = r_1|μ|^3,

so |μ| ≤ 1 and hence |μ| = 1. Then both inequalities are equalities. Equality in the triangle inequality forces the
nonzero terms 1, (r_3−1)μ, … to have the same argument, so μ > 0, so μ = 1. But q(1) = 1 + r_1 + r_2 + r_3 > 0. So every
root has |μ| < 1, and every root of χ_∅ has |λ| > 1.

This is the Eneström–Kakeya bound, proved directly. The proof removes F03's only UNVERIFIED_FROM_MEMORY citation, and it
works verbatim for χ_∅ = λ^{n−1} + r_{n−1}λ^{n−2} + … + r_1 for every n.

*One zero gap.* D = r_1^2 r_2 > 1. If the roots are non-real, they are conjugate and |λ|^2 = D > 1. If they are real,
their product is D > 0, so they have the same sign. Two hand identities give χ_1(±1):

  χ_1(1) = 1 − T + D = (r_2 − 1)(2r_1r_3 − r_2 − 1) + r_2 (r_1 − r_3)^2,
  χ_1(−1) = 1 + T + D = 1 + 2r_1r_3 + r_2^2 + r_2 (r_1^2 − r_3^2).

Here 2r_1r_3 − r_2 − 1 = (r_1−r_2)r_3 + r_2(r_3−1) + (r_1r_3−1) > 0, so χ_1(1) > 0. Also χ_1(−1) > 0 since r_1 > r_3.
- If both roots are positive and one lies in (0, 1], then either both lie in (0,1] (product ≤ 1 < D, impossible) or
  λ_1 ≤ 1 < λ_2, and then χ_1(1) = (1−λ_1)(1−λ_2) ≤ 0. Contradiction.
- If both roots are negative, the same argument applies at −1: χ_1(−1) = (1+λ_1)(1+λ_2).

Hence both roots have modulus > 1. This is the Schur–Cohn condition D > 1, |T| < 1 + D, proved directly. As an
independent certificate, after the substitution r_3 = 1+γ, r_2 = r_3+β, r_1 = r_2+α (α, β, γ > 0), the polynomials
D−1, 1+D−T and 1+D+T have only nonnegative coefficients and are nonzero, which is F03's original certificate (C3).

*Adjacent.* λ = r_1 r_3 > 1. *Opposite.* λ = −r_2, and |λ| = r_2 > 1. ∎

**Where strictness is used.** The empty case uses r_1 > r_2 > r_3 > 1 (strictly positive coefficients of (1−μ)q, and in particular r_3 > 1 in
the equality step). The one-zero case uses r_2 > 1 and r_1 > r_3. The opposite case needs r_2 > 1. At v = (2,1,1,1) the
opposite multiplier is exactly −1, and Theorem A fails (Section 10).

## 6. Exactness: a bounded orbit of an expanding affine map is its fixed point

**Lemma 4 (exactness) [PROVED; standard linear algebra].** Let H be a finite-dimensional real affine space and
Φ(u) = u_0 + A(u − u_0) + b an affine self-map whose linear part A has all eigenvalues of modulus > 1. Then:
- Φ has a unique fixed point u*;
- if the forward orbit (Φ^k(u))_{k≥0} is bounded, then u = u*.

*Proof.* 1 is not an eigenvalue, so A − I is invertible, and the fixed-point equation has the unique solution u*. Also
Φ^k(u) − u* = A^k (u − u*). A is invertible, and A^{−1} has spectral radius ρ < 1, so ‖A^{−k}‖ → 0. This is the
standard fact that a matrix of spectral radius < 1 has powers tending to 0 (Jordan normal form or Gelfand's formula;
textbook linear algebra, not re-derived here). Hence ‖u − u*‖ ≤ ‖A^{−k}‖ · ‖Φ^k(u) − u*‖ ≤ ‖A^{−k}‖ · C → 0. ∎

**Corollary 5 (finite-time landing) [PROVED].** Suppose g(F^t x) is constant for t ≥ t_0, and Z_0 := Z(F^{t_0} x) lies
in a class of period p. Then d(F^{t_0} x) = d*_{Z_0}, the unique fixed point of P_{Z_0} on H_{Z_0}. From time t_0 on,
the orbit is the periodic orbit through d*_{Z_0}, and its minimal period is exactly p.

*Proof.* By Lemma 2, d_{t_0 + kp} = P_{Z_0}^k(d_{t_0}) for all k. These points lie in the bounded simplex Δ. By Lemma E_4
and Lemma 4, d_{t_0} = d*_{Z_0}. The orbit is then p-periodic. Its zero sets Z_{t_0+j} = rot^j(Z_0), j = 0..p−1, are
pairwise distinct (p is the minimal rotation period), so the states are distinct and the minimal period is p. For the
empty class, p = 1. ∎

Each class therefore carries **at most one** exceptional orbit. The fixed points of different phases of a class are
images of one another: M_{Z} d*_Z is fixed by P_{rot Z}, so it equals d*_{rot Z} by uniqueness.

## 7. Existence: the four exceptional orbits, with closed forms and positivity proofs

For each class we exhibit d*, list the gap vectors of all p phases, and show that every gap off the current zero set
is strictly positive. Each phase vector is then the gap vector of the true map, by Lemma 3 applied inductively, so the
orbit is a genuine periodic orbit of F with constant g. The certificate (C4) solves the fixed-point equation of each
return map symbolically, checks that the unique solution equals the closed form below, and propagates it through the
symbolic step maps. **[PROVED; COMPUTER-VERIFIED (exact), C4]**

**(1) Balanced fixed point, Z = ∅.** d* = (r_1, r_2, r_3, 1)/S with S := r_1 + r_2 + r_3 + 1. Check:
(M_∅ d*)_1 = r_1/S, and (M_∅ d*)_k = (r_{k−1} + r_k − r_{k−1})/S = r_k/S. All gaps are > 0. In x-coordinates,
x* = (0, r_1, r_1+r_2, r_1+r_2+r_3)/S. It agrees with the fixed-point formula in [S1] after Thm 1.1, as recorded by C8;
this match was not re-read here.

**(2) Adjacent 4-cycle O_adj.** Put a := r_1(r_3 − 1)/(r_1 r_3 − 1). Then 0 < a < 1, because
1 − a = (r_1 − 1)/(r_1r_3 − 1) > 0. The phases are:

| phase Z | gap vector d | x = (x_2, x_3, x_4) |
|---|---|---|
| {1,2} | (0, 0, a, 1−a) | (0, 0, a) |
| {2,3} | (r_3(r_1−1), 0, 0, r_3−1)/(r_1r_3−1) | (b', b', b'), b' = r_3(r_1−1)/(r_1r_3−1) |
| {3,4} | (a, 1−a, 0, 0) | (a, 1, 1) |
| {4,1} | (0, a, 1−a, 0) | (0, a, 1) |

Derivation: from (0, 0, c, e), the steps give (r_3 e, 0, 0, h) with h = c + (1−r_3)e, then (r_1 h, r_3 e + (1−r_1)h, 0, 0),
then two rotations back to (0, 0, r_1 h, ·). The fixed point condition c = r_1 h with c + e = 1 gives c = a. Also
h = (r_3 − 1)/(r_1r_3 − 1) and r_1 h = a. Every listed gap off its zero set is a ratio of the positive quantities
r_1 − 1, r_3 − 1, r_1r_3 − 1 (and r_1, r_3). Status: [PROVED]. These are the blind agent's hand closed forms,
re-derived here.

**(3) Opposite 2-cycle O_opp.** Put b := r_2/(1 + r_2). From (0, c, 0, e), M_{13} gives (r_2 e, 0, c + (1−r_2)e, 0), and
the rotation gives (0, r_2 e, 0, c + (1−r_2)e). The fixed point is c = r_2 e, so c = b and e = 1 − b. The phases are:
- d = (0, b, 0, 1−b), i.e. x = (0, b, b);
- d = (b, 0, 1−b, 0), i.e. x = (b, b, 1).

All gaps off Z are > 0. [PROVED]

**(4) One-zero 4-cycle O_1.** This is the case F06 closed. Put

- Δ := 1 + D − T = r_1^2 r_2 − 2r_1r_3 − r_2^2 + r_2r_3^2 + 1
- N_G := r_1r_2 − r_1r_3 − r_2 + r_3^2 − r_3 + 1
- N_B := r_1^2 r_3 − r_1^2 + r_1r_2 − r_1r_3^2 − r_2^2 + r_2r_3^2 − r_2r_3 + r_2
- N_C := r_1^2 − r_1r_3 − r_1 + r_2r_3 − r_2 + 1
- N_E := r_1r_2r_3 − 2r_1r_3 + r_1 − r_2^2 r_3 + r_2^2 + r_2r_3^2 − r_2r_3 − r_2 + r_3
- N_F := r_1^2 + r_1r_2^2 − r_1r_2r_3 − r_1r_2 − r_1 − r_2^2 + r_2r_3^2 + r_2 − r_3^2 + r_3
- N_H := (r_2 − 1)(r_1 − r_2 + r_3 − 1)

The phases (rotation order from Z = {4}) are:

| phase Z | gap vector Δ·d |
|---|---|
| {4} | (r_1 N_G, N_B, N_C, 0) |
| {1} | (0, r_1 N_G, N_B, N_C) |
| {2} | (r_2 N_C, 0, N_E, N_H) |
| {3} | (r_1 N_H, N_F, 0, N_G) |

The {4}-phase vector sums to 1: r_1N_G + N_B + N_C = Δ is an identity (C4). Every polynomial in the table has a
decomposition into terms that are manifestly positive for r_1 > r_2 > r_3 > 1. These identities are expandable by hand
and verified symbolically in C4:

- Δ = (r_2−1)(2r_1r_3−r_2−1) + r_2(r_1−r_3)^2 (Section 5)
- N_G = (r_1−1)(r_2−r_3) + (r_3−1)^2
- N_C = (r_1−r_3)(r_1−1) + (r_2−1)(r_3−1)
- N_B = (r_3−1)(r_1−r_3)^2 + (r_3−1)^2(r_1+r_2−r_3) + (r_1−r_2)(r_2−1) + (r_2−r_3)(r_3−1)
- N_E = r_3(r_1−r_2)(r_2−r_3) + (r_1−r_2)(r_3−1)^2 + (r_2−r_3)(r_2−1) + (r_2−r_3)(r_3−1)^2 + r_3(r_3−1)^2
- N_F = (r_1−r_3)^2 + (r_1−r_2)(r_2−r_3)(r_2−1) + (r_1−r_2)(r_3−1) + (r_2−r_3)(r_2−1)^2 + (r_2−r_3)(r_3^2−1) + r_3(r_3−1)^2
- N_H = (r_2−1)(r_1−r_2+r_3−1), where r_1 − r_2 + r_3 − 1 > 0 because r_1 > r_2 and r_3 > 1.

Independently, after r_3 = 1+γ, r_2 = r_3+β, r_1 = r_2+α, every gap (numerator and denominator) in every phase of every
class becomes a nonzero polynomial in α, β, γ with nonnegative coefficients. This is the F06 certificate, rerun in C4
(28 gaps; 44 certificates in all). Examples:
- N_G ↦ αβ + β² + βγ + γ²;
- N_C ↦ α² + 2αβ + αγ + β² + 2βγ + γ²;
- N_H ↦ (α+γ)(β+γ).

Since all gaps off Z are positive and the gaps on Z vanish, Lemma 3 shows that the true map follows the face maps around
the orbit. **O_1 exists for every strictly decreasing v.** Status: [PROVED]. The hand decompositions are new in this
write-up; F06's certificate was symbolic only.

**True-map confirmation [COMPUTER-VERIFIED (exact), C5].** At 240 random strictly decreasing rational speed vectors
(denominators 3 to 10^6, including near ties), the closed forms were evaluated exactly and iterated with the *true* min
map. All 960 orbits closed with the right exact minimal period, the right zero set in every phase, and the stated gap
vectors.

## 8. Main theorem: proof

*Proof of Theorem A.* Let x ∈ Δ and g_t := g(F^t x). By Lemma 1, g_t is nondecreasing, and g_t ≤ 3. So g_t is
eventually constant, equal to g*, from a first time t_0 on.
- If g* = 3, then F^{t_0} x is a unit gap vector, so it lies on the standard 4-cycle. The cycle is
  e_4 → e_1 (s = 1 and r_i ≥ 1 send everyone to 1), and e_k → e_{k+1} for k ≤ 3 (s = 0, so this is a rotation).
- If g* ≤ 2, then Z(F^{t_0} x) lies in one of the four classes of Section 4. Corollary 5 shows that F^{t_0} x lies on
  the unique exceptional orbit of that class, and Section 7 shows that this orbit exists. If g* = 0, then g_t = 0 for
  all t ≥ 0, so t_0 = 0 and x = x*.

The five orbits are pairwise distinct: their glue counts are 3, 0, 1, 2, 2, and O_adj and O_opp differ in rotation
class. "No asymptotic-only convergence" holds because any orbit has eventually constant g, and Corollary 5 then gives
exact landing. ∎

## 9. Example v = (4, 3, 2, 1) [PROVED by substitution; COMPUTER-VERIFIED (exact), C6]

Here r = (4, 3, 2). The orbits, in x = (x_2, x_3, x_4) and in true-map order:
- Fixed point: (2/5, 7/10, 9/10). χ_∅ = λ^3 + 2λ^2 + 3λ + 4.
- O_opp: (0, 3/4, 3/4) ↔ (3/4, 3/4, 1). Multiplier −3.
- O_adj: (0, 0, 4/7) → (6/7, 6/7, 6/7) → (4/7, 1, 1) → (0, 4/7, 1) → (0, 0, 4/7). Multiplier r_1r_3 = 8.
- O_1: (4/9, 7/9, 1) → (0, 4/9, 7/9) → (2/3, 2/3, 8/9) → (4/9, 8/9, 8/9) → (4/9, 7/9, 1).
  T = 13 and D = 48, with T² < 4D, so the eigenvalues form a complex pair of modulus √48.

Here Δ = 36, and the {4}-phase gaps are (16, 12, 8, 0)/36. These sets agree with the F03 claim text. The C8 report
records the order of the true map for O_adj and O_1 as above.

[OBSERVED] Exact enumeration of the isolated periodic orbits of period ≤ 6 found exactly these five orbits among
*nonsingular* pattern words at v = (4,3,2,1) and (5,3,2,1) (F03, red team). Singular words were excluded only by a float
LP. Theorem A does not use this enumeration.

## 10. Scope and limitations

- **Strict speeds are required.** At v = (2, 1, 1, 1), for every a ∈ (0, 1) the points
  (0, a, a) → (1−a, 1−a, 1) → (0, 1−a, 1−a) → (a, a, 1) form an exact periodic orbit. This is a continuum of
  non-isolated orbits with opposite glue and r_2 = 1, so the multiplier is −1. In exact iteration it captures 20 of
  40 random starts (F05).
  - [PROVED] for every a, by direct substitution into the closed form.
  - [COMPUTER-VERIFIED (exact), C6] at a = k/40, k = 1..39.
  - [OBSERVED] the capture of 20 of 40 starts.

  Other tie patterns are not classified. ADLM's n = 3 theorem allows v_3 = v_2; the n = 4 analogue with ties must
  include neutral families.
- **No measure statement.** The exceptional basins contain more than the orbits: preimages exist, and 1 of 960 random
  rational starts in C5 landed on an exceptional orbit [OBSERVED]. That the union of the basins has Lebesgue measure
  zero is plausible but not proved. The map has rank-deficient pieces, so a countable-union-of-null-sets argument
  needs care.
- **Rate.** No bound on t_0 is given. Near ties, expansion rates approach 1, and orbits can take thousands of resets
  [OBSERVED: C8 recorded up to 2918 resets, and 32 orbits undecided after 3000 resets at a 0.1% near-tie vector].
- **Theorem B (n ≥ 5, conditional).** Lemmas 1–3, Lemma 4, Corollary 5 and the empty case of Lemma E hold for every n
  with v_1 > … > v_n. If **Lemma E_n** holds (every face return map over a rotation class with |Z| ≤ n−2 has all
  eigenvalues outside the closed unit disk), the same dichotomy follows, with at most one exceptional orbit per
  rotation class. Lemma E_n is proved here only for n = 4 (and n = 3, re-deriving ADLM). For n = 4..7 it holds in
  40,200 random float cases, with minimum modulus 1.005 [OBSERVED, F03]. Existence of the exceptional orbits for
  n ≥ 5 is not addressed.
- **Novelty.** ADLM pose n ≥ 4 as open [S1, p. 9, as quoted in `STATUS.md`]. The generic outcome ("faster workers end
  up blocked by the slowest") is informal folklore [S11]. The forward-citation check found no n ≥ 4 classification
  (`literature/FORWARD_CITATIONS_2026-10-03.md`). This is not re-checked here.

## 11. Statement tags at a glance

| item | tag |
|---|---|
| Prop. 2.1 reset map | PROVED (well-posedness of the ODE from [S1]); COMPUTER-VERIFIED C0 |
| Lemma 1, Lemma 2, Lemma 3 | PROVED; C5 checks Lemmas 1–2 on 4962 exact orbit steps and the face matrices against the true map at 4805 regime points |
| Face step maps, sum preservation, face invariance | PROVED; COMPUTER-VERIFIED C1 (derived from the min definition) |
| Characteristic polynomials χ_∅, χ_1, χ_adj, χ_opp | PROVED (hand); COMPUTER-VERIFIED C2 (all 11 class × phase return maps) |
| Lemma E_4 | PROVED; identities COMPUTER-VERIFIED C3 |
| Lemma 4, Corollary 5 | PROVED (uses the standard fact ρ(B) < 1 ⇒ B^k → 0) |
| Existence of all four exceptional orbits, closed forms | PROVED; COMPUTER-VERIFIED C4 (symbolic) and C5 (240 speed vectors, true map) |
| Theorem A | PROVED |
| Example (4,3,2,1) | COMPUTER-VERIFIED C6 |
| Period ≤ 6 enumeration; basin and rate observations; Lemma E_n for n = 5..7 | OBSERVED |
| Tie family at (2,1,1,1) | PROVED by substitution; C6; capture rate OBSERVED |

**Reproduce.** `python3 verification/theorem_a_certificates.py` takes about 10 s on one core and prints PASS. C7 runs
five planted negative controls, and the checkers reject each one: a mixed-sign polynomial, a wrong trace, a no-blocking
map, a perturbed periodic point and a wrong closed form. Separately, a mutated copy with a wrong adjacent multiplier made
the script exit with status 1.

**Integrity note.** Every reviewer so far, including the author of this note, is an AI agent of one model family. The
agreement of the F03 proof, the blind C8 proof and this write-up is correlated evidence (brief §9.4). A human reading
is required before any claim above level 6.
