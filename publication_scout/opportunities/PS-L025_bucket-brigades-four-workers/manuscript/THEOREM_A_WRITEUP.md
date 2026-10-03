# Four-worker bucket brigades with fastest-to-slowest teams: every orbit reaches the standard cycle or lands exactly on one of four exceptional periodic orbits

PS-L025 · Theorem A write-up (ladder level 6 draft, revised after referee report) · 2026-10-03 · Status:
`PROOF_DRAFT`. The proof is complete and self-contained. Its reviewers so far are AI agents of one model family. No
human has read it.

**Scope in one line.** Theorem A gives a complete [S1, Thm 1.3]-type answer for the *strictly fastest-to-slowest
four-worker case* (v_1 > v_2 > v_3 > v_4), a partial answer to the open question in [S1, Sec. 3.3]; Theorem A′ (Section 8A) extends it to the ties v_1 > v_2 ≥ v_3 ≥ v_4 with
v_2 > v_4. The open problem as posed (all n ≥ 4, all speed vectors) is **not** resolved; Section 10 lists what remains.

### Change log (revision of 2026-10-03, responding to `red_team/REFEREE_WRITEUP_2026-10-03.md`)

| referee issue | change |
|---|---|
| 1 (uniqueness of the blocking motion) | Prop. 2.1 now has a self-contained uniqueness proof (the referee's squeeze argument, re-checked and written out in full, valid for every absolutely continuous motion obeying the blocking rules and any positive speeds). The existence part is rewritten in terms of the candidate w only. The citation of [S1, Sec. 1.2.2] for well-posedness is removed (that subsection says it is "for completeness only" and proves no well-posedness). Sec. 11 tag updated. |
| 2 (s = 0 convention) | Sec. 2 now cites [S1, Sec. 1.2.2] ("the smallest t such that x_n(t) = 1") and the Thm 1.3(ii) cycle (0,1,1) → (0,0,1) → (0,0,0) directly, instead of F01's record. |
| 3 (1.2.1 vs 1.2.2 wording) | Sec. 1 states the discrepancy between the two model descriptions of [S1] and proves that for v_1 ≥ v_2 ≥ … ≥ v_n they define the same motion. |
| 4 (tie sentence; Theorem A′) | The misleading tie sentence in Sec. 10 is removed. New Sec. 8A states and **proves** Theorem A′ for v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4 (four exceptional orbits if v_3 > v_4, three if v_3 = v_4, where O_adj collapses onto the standard cycle). Lemma E_4 is re-proved under the weak hypotheses (Sec. 5). New certificates C4T and C5T. Within the ADLM-type class v_1 > v_2 ≥ v_3 ≥ v_4 only v_2 = v_3 = v_4 remains, and there Theorem A′ provably fails (F05 neutral family). |
| 5 ("where strictness is used") | Paragraph rewritten (end of Sec. 5) to list exactly which inequality each step uses. |
| 6 (Theorem B overstated) | Sec. 10 Theorem B paragraph: Corollary 5 and the dichotomy are now listed as conditional on Lemma E_n for n ≥ 5; the unsupported "(and n = 3, re-deriving ADLM)" is deleted. |
| 7 (C1 independence) | Sec. 3 and Sec. 11 now say that C1 recomputes Lemma 2's conclusion by a second route *under the same rigid-phase hypothesis*; its branch certificate for i ∈ Z is a tautology on the face. C5(b) (Lemma 3, regime points vs the true map) and C5(c) (Lemmas 1–2 along true orbits) are named as the independent checks. The script docstring says the same. |
| 8 ("including near ties") | A near-tie sampler was added to the script as C5N (consecutive speed ratios from {1 + 10⁻³, 1 + 10⁻⁶, 2}, plus ratios 1 + k·10⁻⁶): 40 speed vectors, 160 exceptional orbits, 1132 regime points, 3063 Lemma 1/2 steps, 0 failures. Sec. 7 now attributes near-tie coverage to C5N, not to the C5 sampler. |
| 9 (presentation) | The face notation F_Z is renamed K_Z (F is the reset map only); 1 + D − T is renamed Γ (Δ is the simplex only); Lemma 4 uses Φ(u) = Au + c; the AB/BA fact is named in Sec. 4; Sec. 8 makes t_0 explicit as the first time g stabilises and adds Corollary 6 (the basin of x* is {x*}). |
| 10 (re-read tags) | The constant-speed fixed-point formula [S1, p. 3] and the Sec. 3.3 quote [S1, p. 9] are now marked as re-read (by the referee and again by the reviser on 2026-10-03, pdf sha256 cff74e21…c147924 matched). |
| fidelity paragraph | Scope line above, Sec. 1 "Fidelity" paragraph and Sec. 10 "What remains open" list. |

Script: `verification/theorem_a_certificates.py` gained C4T, C5N, C5T (the original C0–C7 are unchanged, and their
counts are identical to the previous run). Re-run on one core (`taskset -c 0`, about 14 s): exit 0, `Failures: 0`,
`PASS`; the log `verification/logs/theorem_a_certificates_20261003.log` was overwritten with this run.

**Tags used below.**
- **[PROVED]**: proved in this note by hand. A reader can check it with pencil and paper.
- **[COMPUTER-VERIFIED (exact)]**: checked by exact symbolic or rational computation in
  `verification/theorem_a_certificates.py`. The section label (C0 to C7, C4T, C5N, C5T) is given; the log is
  `verification/logs/theorem_a_certificates_20261003.log`.
- **[OBSERVED]**: finite experimental evidence only. Nothing in the proof depends on it.

Every algebraic identity in the proof is short enough to expand by hand, and each one is also machine-checked.

Merged from: findings F01, F03, F04, F05, F06; the red-team reports `red_team/REDTEAM_2026-10-03.md` and
`red_team/C8_BLIND_RECONSTRUCTION_2026-10-03.md` (blind proof plus comparison); and the scripts in `red_team/C8_blind/`
and `red_team/C8_compare/`. The certificate script was written for this note and imports none of them.

---

## 1. Model and statement

**Model.** This is the no-station bucket brigade of Alghouass, Driouch, Lagmah and Meunier [S1, Sec. 1.2]: constant
speeds, blocking, instantaneous walk-back. *Source status:* [S1] = arXiv:2604.17127v1 (2026). Sec. 1.2 (1.2.1–1.2.3),
the fixed-point formula on p. 3, Thm 1.3 and Sec. 3.1–3.3 were re-read in full text on 2026-10-03 by the referee and
again by the reviser of this note (pdf re-downloaded, sha256 `cff74e21…c147924`, matching `literature/SOURCES.md`).

The model: workers 1, …, n sit on the line [0, 1] in this order and never pass each other. Worker i has constant speed
v_i > 0.
- A worker strictly behind its successor walks at its own speed.
- A worker that has caught up with its successor walks at min(own speed, successor's current speed). This is blocking.
- When worker n reaches 1, it completes an item. Instantly, worker n walks back and takes over worker n−1's item at
  worker n−1's position, worker n−1 takes over worker n−2's item, and so on. Worker 1 walks back to 0 and starts a new
  item. This is the **reset**.

The state just after a reset is x = (x_1, …, x_n) with x_1 = 0 ≤ x_2 ≤ … ≤ x_n ≤ 1.

**Two wordings in [S1], one motion.** [S1, Sec. 1.2.1] says that a worker who has caught up with worker i+1 has
"velocity … equal to the velocity of worker i + 1". [S1, Sec. 1.2.2] writes ẋ_i = min(v_i, ẋ_{i+1}) when x_i = x_{i+1},
and remarks that if the minimum is attained only by the first term the equality "can hold only instantaneously". The
list above follows 1.2.2. For speeds v_1 ≥ v_2 ≥ … ≥ v_n the two readings coincide: in the motion of Prop. 2.1 every
worker's velocity is a.e. at most its own speed (property (ii) there), so a glued worker i has ẋ_{i+1} ≤ v_{i+1} ≤ v_i,
and min(v_i, ẋ_{i+1}) = ẋ_{i+1}. Conversely, a motion obeying the 1.2.1 wording also obeys rules (i)–(iii) of Prop. 2.1
(by downward induction, a glued worker moves at ẋ_{i+1} ≤ v_{i+1} ≤ v_i), so it is the same unique motion. Hence the
fidelity of Theorems A and A′ does not depend on which wording is intended.

In Sections 3–8, **n = 4** and the speeds are **strictly decreasing**: v_1 > v_2 > v_3 > v_4 > 0 (Prop. 2.1 needs no
ordering; Section 8A states which lemmas survive the weaker hypotheses of Theorem A′). The state space is ADLM's, written
in gap coordinates, and initial states are post-reset states (x_1 = 0). Put

  r_j := v_j / v_4 (so r_1 > r_2 > r_3 > r_4 = 1),  s := 1 − x_4.

**Gap coordinates.** Let d_k := x_{k+1} − x_k for k = 1, …, 4, with x_5 := 1. Then d ≥ 0 and Σ_k d_k = 1, so the state
space is the standard 3-simplex Δ (the symbol Δ is used for nothing else), and s = d_4.
The zero set is Z(x) := {k : d_k = 0} and the glue count is
g(x) := |Z(x)|. We have g ≤ 3, because the gaps sum to 1. Indices of gaps are cyclic mod 4, and
rot(Z) := {k + 1 mod 4 : k ∈ Z}, with representatives in {1, 2, 3, 4}.

**Standard 4-cycle.** In x-coordinates (x_2, x_3, x_4) it is
(0,0,0) → (1,1,1) → (0,1,1) → (0,0,1) → (0,0,0). Its states are exactly the 4 states with g = 3, namely the unit gap
vectors e_4 → e_1 → e_2 → e_3 → e_4.

> **Theorem A.** Let n = 4 and v_1 > v_2 > v_3 > v_4 > 0. Let F be the reset map. For every initial state x ∈ Δ there
> is a finite t_0 ≥ 0 (one may take t_0 to be the first time from which the glue count g(F^t x) is constant) such that
> F^{t_0}(x) lies on exactly one of the following five periodic orbits:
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

**Fidelity to [S1, Sec. 3.3].** The question there (p. 9, verbatim, re-read 2026-10-03): "Describing the asymptotic
behavior of bucket brigades for four workers and more (still assuming constant velocities and instantaneous
walk-balks) seem to be a challenging open problem." It covers every n ≥ 4 and every speed vector. Theorem A gives a
[S1, Thm 1.3]-type answer (exhaustive list of behaviours, each realised, cycles reached after finitely many resets, no
other asymptotic behaviour) for n = 4 and strictly decreasing speeds, in the model of [S1, Sec. 1.2.2] (min rule;
inter-reset time = smallest t with x_n(t) = 1), which for decreasing speeds agrees with the 1.2.1 wording. So Theorem A
**gives a complete Thm 1.3-type answer for the strictly fastest-to-slowest four-worker case, a partial answer to [S1, Sec. 3.3]**, and Theorem A′ adds the
ties v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4. It does not resolve the open problem as posed; see "What remains open" in
Section 10.

## 2. The reset map

**Proposition 2.1 (closed form; existence and uniqueness of the motion) [PROVED; COMPUTER-VERIFIED (exact), C0].**
Let the speeds v_1, …, v_n > 0 be arbitrary. Put z_n := 1 and z_i := min(x_i + r_i s, z_{i+1}) for i = n−1, …, 1. Then
F(x) = (0, z_1, …, z_{n−1}). Equivalently, x'_{i+1} = min(1, min_{i≤j≤n−1}(x_j + r_j s)).
(The chain-of-minima form is not new: it appears informally, for any n, in S. Childress's NYU course notes on bucket
brigades (Feb 2005, [S12]) and for n = 3 in [S1, Lemma 2.1]. What is proved here is the closed form together with
existence and uniqueness of the motion.)

More precisely: call a family of absolutely continuous functions y_1, …, y_n on [0, T] with y_i(0) = x_i an
**admissible motion** if
- (i) y_i ≤ y_{i+1} on [0, T] (no overtaking), for i ≤ n−1;
- (ii) y'_i ≤ v_i a.e.;
- (iii) y'_i = v_i a.e. on {t : y_i(t) < y_{i+1}(t)}, and y'_n = v_n a.e.

Every absolutely continuous motion obeying the blocking rules of [S1, Sec. 1.2.2] (ẋ_i = v_i if x_i < x_{i+1}, ẋ_i = min(v_i, ẋ_{i+1}) if
x_i = x_{i+1}, ẋ_n = v_n) is admissible. Then: (E) the functions w_n(t) := x_n + v_n t and
w_i(t) := min(x_i + v_i t, w_{i+1}(t)) form an admissible motion that obeys the blocking rules exactly (at all but
finitely many t); (U) every admissible motion equals w on [0, T]. Here T = s/v_n is the first time with y_n(T) = 1.

*Proof.* By (iii), y_n(t) = x_n + v_n t = w_n(t) for every admissible motion, so worker n reaches 1 exactly at
T = (1 − x_n)/v_n = s/v_n, whatever the other workers do.

*(E) Existence.* We show by downward induction on i that w_i is concave and piecewise linear, w_i ≤ w_{i+1}, and
w'_i ≤ v_i except at finitely many points, and that w obeys the blocking rule for worker i. For i = n, w_n is linear
with slope v_n. Assume the claim for i+1 and put h(t) := w_{i+1}(t) − x_i − v_i t. This h is concave and
h(0) = x_{i+1} − x_i ≥ 0. By concavity, {t ∈ [0,T] : h(t) ≥ 0} is a closed interval [0, τ], and h < 0 on (τ, T].
- On [0, τ], w_i(t) = x_i + v_i t, so w'_i = v_i. Where w_i < w_{i+1} this is the free rule. If w_i(t) = w_{i+1}(t)
  for some t ∈ [0, τ), then h(t) = 0 and h ≥ 0 to the right of t, so the right derivative of h at t is ≥ 0, i.e.
  w'_{i+1}(t+) ≥ v_i, and the blocking rule min(v_i, w'_{i+1}) = v_i is obeyed.
- If τ < T, then h(τ) = 0 and h < 0 just after τ, so the right derivative of h at τ is ≤ 0. By concavity h' ≤ 0 on
  (τ, T], i.e. w'_{i+1} ≤ v_i there. On [τ, T], w_i = w_{i+1}, so w'_i = w'_{i+1} = min(v_i, w'_{i+1}): the blocking
  rule is obeyed, and w'_i ≤ v_i.

w_i ≤ w_{i+1} by definition, and w_i, the minimum of a line and a concave piecewise linear function, is concave and
piecewise linear. So w is admissible and obeys the blocking rules except possibly at the finitely many breakpoints.

*(U) Uniqueness (squeeze argument).* Let y be any admissible motion. We show y_i = w_i by downward induction; the case
i = n was shown above. Assume y_{i+1} = w_{i+1}.
- *Upper bound.* By (ii) and absolute continuity, y_i(t) = x_i + ∫_0^t y'_i ≤ x_i + v_i t. By (i), y_i ≤ y_{i+1} = w_{i+1}.
  Hence y_i ≤ w_i. Put φ := w_i − y_i ≥ 0. It is absolutely continuous and φ(0) = min(x_i, x_{i+1}) − x_i = 0.
- *Off the contact set.* Let U := {t ∈ [0, T] : y_i(t) < y_{i+1}(t)}, which is relatively open in [0, T]. On U,
  y'_i = v_i a.e. by (iii), and w'_i ≤ v_i a.e. by (E), so φ' ≤ 0 a.e. on U.
- *On the contact set.* For t ∉ U, y_i(t) = y_{i+1}(t) = w_{i+1}(t) ≥ w_i(t), so φ(t) ≤ 0, hence φ(t) = 0.
- *Squeeze.* Let J be a connected component of U (an interval, relatively open in [0, T]) with left endpoint α. Either
  α ∉ U, so φ(α) = 0 by the previous bullet, or α = 0 ∈ J, so φ(α) = φ(0) = 0. For t ∈ J,
  φ(t) = φ(α) + ∫_α^t φ' ≤ 0 (φ' ≤ 0 a.e. on (α, t) ⊂ J). Together with φ ≥ 0 this gives φ = 0 on J.

So φ ≡ 0 on [0, T], i.e. y_i = w_i. No ODE existence or uniqueness theory is used, and no ordering of the speeds.

At the reset, z_i = w_i(T) = min(x_i + r_i s, z_{i+1}) (since v_i T = r_i s) and z_n = w_n(T) = 1. The new state is
x'_1 = 0 and x'_{i+1} = z_i [S1, Sec. 1.2.2]. ∎

The model subsection [S1, Sec. 1.2.2] states the equations "for completeness only" and proves no well-posedness; the
argument above makes Prop. 2.1 independent of it. As a check, certificate C0 compares the closed form with an
independent event-driven exact simulation of the blocking rules on 3000 random rational states (n = 2..5, both
strictly decreasing and arbitrary speeds, 30% with forced coincidences): 0 mismatches. The same comparison appears in
F01 (verify_all V1) and C8 (20,000 resets).

**Convention at s = 0.** If x_n = 1, then T = 0 and the reset happens at once: F(x) = (0, x_1, …, x_{n−1}). This is
what the closed form gives, and the standard cycle uses it. It is [S1]'s convention: [S1, Sec. 1.2.2] defines the
inter-reset time as "the smallest t such that x_n(t) = 1", which is t = 0 when x_n = 1; and the standard 3-cycle of
[S1, Thm 1.3(ii)], (0, 1, 1) → (0, 0, 1) → (0, 0, 0), uses exactly this immediate reset at (0, 1, 1) and at (0, 0, 1) (re-read
2026-10-03).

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
- (b) M_Z maps the face K_Z := {d : d_k = 0 for all k ∈ Z} into K_{rot Z}. If k ∈ Z with k ≤ 3, then
  (M_Z d)_{k+1} = d_k + 0 = 0 since L(k) = L(k+1). If 4 ∈ Z, then (M_Z d)_1 = r_{L(1)} d_4 = 0.
- (c) If 4 ∈ Z, then M_Z acts on K_Z as the rotation (d_1, d_2, d_3, 0) ↦ (0, d_1, d_2, d_3).

**What C1 does and does not check.** For every Z with |Z| ≤ 2 (11 sets), C1 starts from
z_i = min(x_i + r_i s, z_{i+1}) with symbolic gaps on K_Z and resolves each min by the branch that Lemma 1 (for i ∈ Z)
or the rigid-phase hypothesis (for i ∉ Z) dictates. For i ∉ Z it simply sets z_i := x_i + r_i s, which *is* the
rigid-phase hypothesis; for i ∈ Z its "branch certificate" (x_i + r_i s) − (x_{i+1} + r_{i+1} s) = (r_i − r_{i+1}) s is
a tautology on K_Z, where x_i = x_{i+1}. It then extracts the Jacobian and checks that the result equals the leader
formula and the hand-written matrices of Section 4, and it checks (a) and (b) identically in r. So C1 recomputes the
conclusion of Lemma 2 by a second route under the same hypothesis: the matrices are derived, not hard-coded, but C1 is
not an independent test of the branch logic. The independent tests against the true min map are C5(b) (face matrices
vs the true map at 4805 regime points: this tests Lemma 3) and C5(c) (4962 steps along true-map orbits: this tests
Lemmas 1 and 2), with C5N and C5T repeating both at near-tie and tie speeds.

## 4. Rotation classes and the face maps

Suppose g is constant from time t_0 on. Then Z_{t+1} = rot(Z_t) and d_{t+1} = M_{Z_t} d_t for all t ≥ t_0 (Lemma 2).
With n = 4 and |Z| ≤ 2, the rotation classes and their minimal rotation periods p are:

| class | members | p |
|---|---|---|
| empty | ∅ | 1 |
| one | {1}, {2}, {3}, {4} | 4 |
| adjacent | {1,2}, {2,3}, {3,4}, {4,1} | 4 |
| opposite | {1,3}, {2,4} | 2 |

On K_Z, write M_Z in the coordinates (d_f)_{f ∉ Z} of K_Z and (d_g)_{g ∉ rot Z} of K_{rot Z}, each listed in increasing
order. The step maps below are read off the leader formula. They are **[PROVED]** (direct substitution of L) and match
the symbolic derivation exactly **[COMPUTER-VERIFIED (exact), C1]**.

| Z | L(1..4) | d' = M_Z d on K_Z |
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
K_{Z_0} into itself that preserves Σd. It therefore restricts to an affine self-map of H_{Z_0} := K_{Z_0} ∩ {Σd = 1},
whose linear part is P_{Z_0} restricted to the direction space V_{Z_0} := K_{Z_0} ∩ {Σd = 0}. In the free coordinates,
P_{Z_0} is a square matrix Q with column sums 1. So (1,…,1) is a left eigenvector for the eigenvalue 1 (the "sum"
direction), and

  det(λ − Q) = (λ − 1) · χ_{Z_0}(λ),  where χ_{Z_0} is the characteristic polynomial of P_{Z_0} on V_{Z_0}.

For square matrices A and B of the same size, AB and BA have the same characteristic polynomial; applied repeatedly,
all cyclic rotations of a product of square matrices have the same characteristic polynomial, so χ depends only on the
class (the restricted step matrices are square because |Z| = |rot Z|). C2 also checks every phase directly.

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

**Lemma E_4 [PROVED; identities COMPUTER-VERIFIED (exact), C3, C4T].** Assume r_1 > r_2 ≥ r_3 ≥ 1 (that is,
v_1 > v_2 ≥ v_3 ≥ v_4). Then every root of χ_∅, χ_1 and χ_adj has modulus > 1, and the root −r_2 of χ_opp has modulus > 1
iff r_2 > 1. In particular, under the strict hypothesis r_1 > r_2 > r_3 > 1 of Theorem A, and under the hypothesis of
Theorem A′ (additionally r_2 > 1), all four classes are expanding.

*Proof.*

*Empty.* χ_∅(0) = r_1 ≠ 0, and λ is a root of χ_∅ iff μ = 1/λ is a root of
q(μ) := μ^3 χ_∅(1/μ) = 1 + r_3 μ + r_2 μ^2 + r_1 μ^3. Moreover

  (1 − μ) q(μ) = 1 + (r_3−1)μ + (r_2−r_3)μ^2 + (r_1−r_2)μ^3 − r_1 μ^4,

where the coefficients c_0 := 1, c_1 := r_3−1, c_2 := r_2−r_3, c_3 := r_1−r_2 satisfy c_1, c_2 ≥ 0, c_0, c_3 > 0 and
c_0 + c_1 + c_2 + c_3 = r_1. Suppose q(μ) = 0 with |μ| ≥ 1. Then

  r_1|μ|^4 ≤ 1 + (r_3−1)|μ| + (r_2−r_3)|μ|^2 + (r_1−r_2)|μ|^3 ≤ (1 + (r_3−1) + (r_2−r_3) + (r_1−r_2)) |μ|^3 = r_1|μ|^3,

so |μ| ≤ 1 and hence |μ| = 1. Then |1 + c_1μ + c_2μ² + c_3μ³| = c_0 + c_1 + c_2 + c_3, i.e. equality holds in the
triangle inequality, so all nonzero terms c_kμ^k are nonnegative multiples of one unit vector. The term 1 is a positive
real, so every nonzero term is a positive real; in particular c_3μ³ > 0, so μ³ = 1. The right-hand side then equals
c_0 + c_1 + c_2 + c_3 = r_1, so r_1μ⁴ = r_1 and μ⁴ = 1. Hence μ = μ⁴/μ³ = 1. But q(1) = 1 + r_1 + r_2 + r_3 > 0, so μ = 1
is not a root of q. This contradiction shows that every root of q has |μ| < 1, and every root of χ_∅ has |λ| > 1. Only
c_1, c_2 ≥ 0 and c_3 > 0 were used, i.e. r_1 > r_2 ≥ r_3 ≥ 1.

This is the Eneström–Kakeya bound, proved directly. The proof removes F03's only UNVERIFIED_FROM_MEMORY citation, and it
works verbatim for χ_∅ = λ^{n−1} + r_{n−1}λ^{n−2} + … + r_1 for every n with r_1 > r_2 ≥ … ≥ r_{n−1} ≥ 1 (the top
coefficient of (1−μ)q is then r_1 − r_2 > 0, and the same μ^{n−1} = 1, μ^n = 1 argument applies).

*One zero gap.* D = r_1^2 r_2 > 1, since r_1 > 1 and r_2 ≥ 1. If the roots are non-real, they are conjugate and |λ|^2 = D > 1. If they are real,
their product is D > 0, so they have the same sign. Two hand identities give χ_1(±1):

  χ_1(1) = 1 − T + D = (r_2 − 1)(2r_1r_3 − r_2 − 1) + r_2 (r_1 − r_3)^2,
  χ_1(−1) = 1 + T + D = 1 + 2r_1r_3 + r_2^2 + r_2 (r_1^2 − r_3^2).

Here 2r_1r_3 − r_2 − 1 = (r_1−r_2)r_3 + r_2(r_3−1) + (r_1r_3−1) > 0 (the last term is > 0 because r_1 > 1 ≤ r_3), so the
first summand of χ_1(1) is ≥ 0 (as r_2 ≥ 1) and the second is > 0 (as r_1 > r_3); hence χ_1(1) > 0. Also χ_1(−1) > 0
since r_1 > r_3.
- If both roots are positive and one lies in (0, 1], then either both lie in (0,1] (product ≤ 1 < D, impossible) or
  λ_1 ≤ 1 < λ_2, and then χ_1(1) = (1−λ_1)(1−λ_2) ≤ 0. Contradiction.
- If both roots are negative, the same argument applies at −1: χ_1(−1) = (1+λ_1)(1+λ_2).

Hence both roots have modulus > 1. This is the Schur–Cohn condition D > 1, |T| < 1 + D, proved directly. As an
independent certificate, after the substitution r_3 = 1+γ, r_2 = r_3+β, r_1 = r_2+α (α, β, γ > 0), the polynomials
D−1, 1+D−T and 1+D+T have only nonnegative coefficients and are nonzero, which is F03's original certificate (C3).
C4T checks that they stay nonzero on the tie faces β = 0 and γ = 0.

*Adjacent.* λ = r_1 r_3 > 1, since r_1 > 1 and r_3 ≥ 1. *Opposite.* λ = −r_2, and |λ| = r_2, which is > 1 iff r_2 > 1. ∎

**Where strictness is used.** Prop. 2.1 needs no ordering of the speeds. Lemmas 1–3, the face table and the
characteristic polynomials need only r_1 ≥ r_2 ≥ r_3 ≥ 1 (the latter two are identities in r). In Lemma E_4:
- the empty case uses only r_1 > r_2 and r_2 ≥ r_3 ≥ 1 (c_3 > 0, c_1, c_2 ≥ 0); r_3 > 1 is *not* needed;
- the one-zero case uses r_1 > r_3 (for r_2(r_1−r_3)² > 0 in χ_1(1) and for χ_1(−1) > 0), r_1 > 1 and r_2 ≥ 1 (for
  D > 1 and for the first summand of χ_1(1) to be ≥ 0); r_2 > 1 is not needed;
- the adjacent case uses r_1 r_3 > 1;
- the opposite case needs r_2 > 1, and this is sharp: at v = (2, 1, 1, 1) the opposite multiplier is exactly −1 and
  the conclusion of Theorem A′ fails (Sections 8A and 10).

For existence (Section 7): O_adj needs r_3 > 1 (its gaps carry the factor r_3 − 1); O_1 needs r_2 > 1 (the factor N_H)
and r_1 > r_2 ≥ r_3 ≥ 1; x* and O_opp need only r_1 ≥ r_2 ≥ r_3 ≥ 1 (used through Lemma 3). Section 8A uses exactly
these facts.

## 6. Exactness: a bounded orbit of an expanding affine map is its fixed point

**Lemma 4 (exactness) [PROVED; standard linear algebra].** Let Φ(u) = Au + c be an affine self-map of R^m (or of a
finite-dimensional real affine space, after choosing an origin) whose linear part A has all eigenvalues of modulus > 1.
Then:
- Φ has a unique fixed point u*;
- if the forward orbit (Φ^k(u))_{k≥0} is bounded, then u = u*.

*Proof.* 1 is not an eigenvalue, so A − I is invertible, and the fixed-point equation u = Au + c has the unique solution
u* = (I − A)^{−1} c. Also
Φ^k(u) − u* = A^k (u − u*). A is invertible, and A^{−1} has spectral radius ρ < 1, so ‖A^{−k}‖ → 0. This is the
standard fact that a matrix of spectral radius < 1 has powers tending to 0 (Jordan normal form or Gelfand's formula;
textbook linear algebra, not re-derived here). Hence ‖u − u*‖ ≤ ‖A^{−k}‖ · ‖Φ^k(u) − u*‖ ≤ ‖A^{−k}‖ · C → 0. ∎

**Corollary 5 (finite-time landing) [PROVED].** Suppose g(F^t x) is constant for t ≥ t_0, and Z_0 := Z(F^{t_0} x) lies
in a class of period p. Then d(F^{t_0} x) = d*_{Z_0}, the unique fixed point of P_{Z_0} on H_{Z_0}. From time t_0 on,
the orbit is the periodic orbit through d*_{Z_0}, and its minimal period is exactly p.

*Proof.* By Lemma 2, d_{t_0 + kp} = P_{Z_0}^k(d_{t_0}) for all k. These points lie in the bounded simplex Δ. By Lemma E_4
(the class is expanding) and Lemma 4, d_{t_0} = d*_{Z_0}. The orbit is then p-periodic. Its zero sets Z_{t_0+j} = rot^j(Z_0), j = 0..p−1, are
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
x* = (0, r_1, r_1+r_2, r_1+r_2+r_3)/S. It agrees with the constant-speed fixed-point formula
(v_1, v_1+v_2, …, v_1+…+v_{n−1})/Σv_i of [S1, p. 3] after dividing by v_4 (re-read by the referee and by the reviser on
2026-10-03).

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

- Γ := 1 + D − T = r_1^2 r_2 − 2r_1r_3 − r_2^2 + r_2r_3^2 + 1
- N_G := r_1r_2 − r_1r_3 − r_2 + r_3^2 − r_3 + 1
- N_B := r_1^2 r_3 − r_1^2 + r_1r_2 − r_1r_3^2 − r_2^2 + r_2r_3^2 − r_2r_3 + r_2
- N_C := r_1^2 − r_1r_3 − r_1 + r_2r_3 − r_2 + 1
- N_E := r_1r_2r_3 − 2r_1r_3 + r_1 − r_2^2 r_3 + r_2^2 + r_2r_3^2 − r_2r_3 − r_2 + r_3
- N_F := r_1^2 + r_1r_2^2 − r_1r_2r_3 − r_1r_2 − r_1 − r_2^2 + r_2r_3^2 + r_2 − r_3^2 + r_3
- N_H := (r_2 − 1)(r_1 − r_2 + r_3 − 1)

The phases (rotation order from Z = {4}) are:

| phase Z | gap vector Γ·d |
|---|---|
| {4} | (r_1 N_G, N_B, N_C, 0) |
| {1} | (0, r_1 N_G, N_B, N_C) |
| {2} | (r_2 N_C, 0, N_E, N_H) |
| {3} | (r_1 N_H, N_F, 0, N_G) |

The {4}-phase vector sums to 1: r_1N_G + N_B + N_C = Γ is an identity (C4). Every polynomial in the table has a
decomposition into terms that are manifestly positive for r_1 > r_2 > r_3 > 1. These identities are expandable by hand
and verified symbolically in C4:

- Γ = (r_2−1)(2r_1r_3−r_2−1) + r_2(r_1−r_3)^2 (Section 5)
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

**True-map confirmation [COMPUTER-VERIFIED (exact), C5, C5N].** At 240 random strictly decreasing rational speed
vectors (C5; denominators 3 to 10^6; three distinct numerators drawn from a range of width ≥ den, so relative spacings
are typically O(1) and C5 by itself does *not* probe near ties), the closed forms were evaluated exactly and iterated
with the *true* min map. All 960 orbits closed with the right exact minimal period, the right zero set in every phase,
and the stated gap vectors. Near ties are covered separately by C5N: 40 speed vectors whose consecutive ratios
v_j/v_{j+1} are drawn from {1 + 10⁻³, 1 + 10⁻⁶, 2} (all 26 combinations with at least one near-tie ratio) or equal
1 + k_j·10⁻⁶ with random k_j ∈ {1, …, 9} (14 vectors). There all 160 exceptional orbits close under the true map, the
face matrices agree with the true map at 1132 regime points, and Lemmas 1 and 2 hold on 3063 true-map steps, with
0 failures. (Near-tie stress was also done in the C8 comparison.)

## 8. Main theorem: proof

*Proof of Theorem A.* Let x ∈ Δ and g_t := g(F^t x). By Lemma 1, g_t is nondecreasing, and g_t ≤ 3. So g_t is
eventually constant, equal to g*; let t_0 be the first time from which g_t = g* (this is the t_0 of the statement).
- If g* = 3, then F^{t_0} x is a unit gap vector, so it lies on the standard 4-cycle. The cycle is
  e_4 → e_1 (s = 1 and r_i ≥ 1 send everyone to 1), and e_k → e_{k+1} for k ≤ 3 (s = 0, so this is a rotation).
- If g* ≤ 2, then Z(F^{t_0} x) lies in one of the four classes of Section 4. Corollary 5 shows that F^{t_0} x lies on
  the unique exceptional orbit of that class, and Section 7 shows that this orbit exists. If g* = 0, then g_t = 0 for
  all t ≥ 0, so t_0 = 0 and x = x*.

The five orbits are pairwise distinct: their glue counts are 3, 0, 1, 2, 2, and O_adj and O_opp differ in rotation
class. "No asymptotic-only convergence" holds because any orbit has eventually constant g, and Corollary 5 then gives
exact landing. ∎

**Corollary 6 (the basin of x* is {x*}) [PROVED].** Under the hypotheses of Theorem A (or Theorem A′), if F^t(x) = x*
for some t ≥ 0, then x = x*.

*Proof.* g(x*) = 0 and F(x*) = x*. By Lemma 1, g(x) = g_0 ≤ g_1 ≤ … ≤ g_t = g(x*) = 0, and g_u = 0 for all u ≥ t. So g
is constant (equal to 0) from time 0 on, Z(x) = ∅, and Corollary 5 with t_0 = 0 gives d(x) = d*_∅, i.e. x = x*. ∎

So x* has no preimages other than itself. This is special to x*: for the other exceptional orbits g can increase
before landing, and Section 10 records an observed start outside an exceptional orbit that landed on one [OBSERVED].

## 8A. Theorem A′: the ties v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4

> **Theorem A′.** Let n = 4 and v_1 > v_2 ≥ v_3 ≥ v_4 > 0 with v_2 > v_4 (equivalently r_1 > r_2 ≥ r_3 ≥ 1 and
> r_2 > 1). For every x ∈ Δ, with t_0 the first time from which g(F^t x) is constant, F^{t_0}(x) lies on exactly one of
> the following periodic orbits, given by the closed forms of Section 7:
> 1. the standard 4-cycle;
> 2. the balanced fixed point x* (and then t_0 = 0, x = x*);
> 3. the one-zero 4-cycle O_1;
> 4. the opposite 2-cycle O_opp;
> 5. **only if v_3 > v_4:** the adjacent 4-cycle O_adj.
>
> All listed orbits exist. So there are four exceptional orbits when v_3 > v_4 (this includes v_2 = v_3 > v_4 and the
> strict case of Theorem A) and three when v_3 = v_4. In the latter case the closed form of O_adj degenerates (a = 0)
> onto the standard 4-cycle, and no orbit has an eventually constant adjacent zero set.

Status: **[PROVED]**; tie-face certificates **[COMPUTER-VERIFIED (exact), C4T]**; true-map checks at tie speeds
**[COMPUTER-VERIFIED (exact), C5T]**.

*Proof.* We go through the proof of Theorem A and record what each step needs.
1. *Reset map.* Prop. 2.1 holds for any positive speeds, and for nonincreasing speeds the two wordings of [S1]
   coincide (Section 1).
2. *Lemmas 1–3, face table, characteristic polynomials.* Lemma 1 is stated and proved for r_1 ≥ r_2 ≥ r_3 ≥ r_4 = 1.
   Lemmas 2 and 3 use only Lemma 1 (its proof) and the definitions. The face table and χ_∅, χ_1, χ_adj, χ_opp are
   identities in r.
3. *Expansion.* Lemma E_4 is proved above for r_1 > r_2 ≥ r_3 ≥ 1; the opposite class needs r_2 > 1, which is assumed.
   So Lemma 4 and Corollary 5 apply verbatim: each class carries at most one exceptional orbit, and an orbit whose glue
   count is constant from t_0 on satisfies d(F^{t_0} x) = d*_{Z_0}.
4. *Existence.* The fixed-point equations of Section 7 are rational identities in r, valid wherever the denominators
   S = r_1+r_2+r_3+1, 1+r_2, r_1r_3 − 1 and Γ = 1 + D − T are nonzero. Here S, 1+r_2 > 0; r_1r_3 − 1 > 0 since r_1 > 1 ≤ r_3;
   and Γ = χ_1(1) > 0 by the proof of Lemma E_4. Positivity of the gaps off the zero sets:
   - x*: the gaps are r_1, r_2, r_3, 1 over S. O_opp: b = r_2/(1+r_2) and 1 − b are > 0.
   - O_1: every off-Z gap is one of r_1N_G, N_B, N_C, r_2N_C, N_E, N_H, r_1N_H, N_F, N_G over Γ. Using the hand
     decompositions of Section 7(4) with r_1 > r_2 ≥ r_3 ≥ 1 and r_2 > 1: N_G = (r_1−1)(r_2−r_3) + (r_3−1)² ≥ 0, with
     equality only if r_2 = r_3 = 1, excluded; N_C ≥ (r_1−r_3)(r_1−1) > 0; N_B ≥ (r_1−r_2)(r_2−1) > 0;
     N_E ≥ r_3(r_3−1)² > 0 if r_3 > 1, and N_E ≥ (r_2−r_3)(r_2−1) = (r_2−1)² > 0 if r_3 = 1; N_F ≥ (r_1−r_3)² > 0
     (every term of the decomposition is ≥ 0, using r_3² − 1 ≥ 0); N_H = (r_2−1)(r_1−r_2+r_3−1) > 0. All other terms
     in these decompositions are products of nonnegative factors.
   - O_adj: a = r_1(r_3−1)/(r_1r_3−1), 1 − a = (r_1−1)/(r_1r_3−1), b' = r_3(r_1−1)/(r_1r_3−1) and
     (r_3−1)/(r_1r_3−1). All are > 0 iff r_3 > 1.

   By Lemma 3 applied phase by phase, x*, O_1, O_opp, and (if r_3 > 1) O_adj are genuine periodic orbits of F with the
   stated zero sets and minimal periods.
5. *No adjacent orbit when v_3 = v_4.* At r_3 = 1 the four adjacent closed-form phase vectors become
   (0,0,0,1), (1,0,0,0), (0,1,0,0), (0,0,1,0), the states of the standard cycle. They are still the unique fixed points
   d*_{Z} of the adjacent return maps P_Z on H_Z (the identities of step 4 hold at r_3 = 1, and uniqueness holds because
   χ_adj has the root r_1r_3 = r_1 > 1). If an orbit had adjacent zero set Z_0 constantly rotating from t_0 on,
   Corollary 5 would give d(F^{t_0} x) = d*_{Z_0}, a vector with three zero gaps, contradicting Z(F^{t_0} x) = Z_0 with
   |Z_0| = 2. So the case "g* = 2, adjacent class" does not occur.
6. *Conclusion.* The proof of Theorem A in Section 8 now applies word for word (with step 5 replacing the existence of
   O_adj when r_3 = 1). The listed orbits are pairwise distinct by glue count and rotation class. ∎

**Machine checks.** C4T substitutes β = 0 (v_2 = v_3) and γ = 0 (v_3 = v_4) into the α, β, γ certificates: the Lemma E_4
quantities r_1 − r_2, D − 1, 1 + D − T, 1 + D + T, r_1r_3 − 1, r_2 − 1, 2r_1r_3 − r_2 − 1, r_1 − r_3, r_1 − 1 and every
closed-form orbit gap stay nonzero with nonnegative coefficients (70 tie-face certificates), except exactly the four
O_adj gaps carrying r_3 − 1, which vanish at γ = 0 as predicted; at r_3 = 1 every O_adj phase is a unit gap vector.
C5T runs the C5 tests with the true min map at 21 tie speed vectors (v_2 = v_3 > v_4 or v_2 > v_3 = v_4, including
(3,2,2,1), (5,3/2,3/2,1), (3,2,1,1), (5,3,1,1), (7/2,3/2,1,1), (3,3/2,1,1) and two near-tie tie vectors with ratios
1 + 10⁻³ and 1 + 10⁻⁶): 74 exceptional orbits close with the right zero sets and minimal periods, the degenerate O_adj
states lie on the standard cycle, the face matrices match the true map at 435 regime points, and Lemmas 1–2 hold on
6457 true-map steps; 0 failures. [OBSERVED] Of the 420 random starts in C5T, 380 reached the standard cycle and 40 were
undecided within the 400-reset cap (slow convergence near ties is expected; Section 10).

**The remaining ADLM-type case v_2 = v_3 = v_4 < v_1.** The natural n = 4 analogue of [S1, Thm 1.3]'s hypothesis
v_3 ≤ v_2 < v_1 is v_4 ≤ v_3 ≤ v_2 < v_1. Theorem A′ covers all of it except v_2 = v_3 = v_4, and there the conclusion
is false: for r_2 = r_3 = 1 and any r_1 > 1 and a ∈ (0, 1), the closed form gives (in x = (x_2, x_3, x_4))
(0, a, a) → (1−a, 1−a, 1) → (0, 1−a, 1−a) → (a, a, 1) → (0, a, a). [PROVED by substitution. From x = (0, 0, a, a) (with x_1 = 0), s = 1 − a and Prop. 2.1 give
z_3 = min(a + r_3(1−a), 1) = 1, z_2 = min(0 + r_2(1−a), z_3) = 1 − a, z_1 = min(0 + r_1(1−a), z_2) = 1 − a (as r_1 > 1),
so F(x) = (0, 1−a, 1−a, 1). That state has s = 0, so it rotates to (0, 0, 1−a, 1−a), and the same two steps with
a ↦ 1 − a close the cycle.] This is a continuum of
non-isolated periodic orbits with opposite glue and multiplier −r_2 = −1 (F05; checked exactly at v = (2,1,1,1) in C6).

## 9. Example v = (4, 3, 2, 1) [PROVED by substitution; COMPUTER-VERIFIED (exact), C6]

Here r = (4, 3, 2). The orbits, in x = (x_2, x_3, x_4) and in true-map order:
- Fixed point: (2/5, 7/10, 9/10). χ_∅ = λ^3 + 2λ^2 + 3λ + 4.
- O_opp: (0, 3/4, 3/4) ↔ (3/4, 3/4, 1). Multiplier −3.
- O_adj: (0, 0, 4/7) → (6/7, 6/7, 6/7) → (4/7, 1, 1) → (0, 4/7, 1) → (0, 0, 4/7). Multiplier r_1r_3 = 8.
- O_1: (4/9, 7/9, 1) → (0, 4/9, 7/9) → (2/3, 2/3, 8/9) → (4/9, 8/9, 8/9) → (4/9, 7/9, 1).
  T = 13 and D = 48, with T² < 4D, so the eigenvalues form a complex pair of modulus √48.

Here Γ = 36, and the {4}-phase gaps are (16, 12, 8, 0)/36. These sets agree with the F03 claim text. The C8 report
records the order of the true map for O_adj and O_1 as above.

[OBSERVED] Exact enumeration of the isolated periodic orbits of period ≤ 6 found exactly these five orbits among
*nonsingular* pattern words at v = (4,3,2,1) and (5,3,2,1) (F03, red team). Singular words were excluded only by a float
LP. Theorem A does not use this enumeration.

## 10. Scope and limitations

- **v_2 = v_3 = v_4 is genuinely excluded.** Theorem A′ (Section 8A) removes the strictness assumption except for
  v_2 = v_4 (i.e. v_2 = v_3 = v_4), and there it provably fails. At v = (2, 1, 1, 1), for every a ∈ (0, 1) the points
  (0, a, a) → (1−a, 1−a, 1) → (0, 1−a, 1−a) → (a, a, 1) form an exact periodic orbit. This is a continuum of
  non-isolated orbits with opposite glue and r_2 = 1, so the multiplier is −1. In exact iteration it captures 20 of
  40 random starts (F05).
  - [PROVED] for every a, by direct substitution into the closed form (and for every v_1 > v_2 = v_3 = v_4, Section 8A).
  - [COMPUTER-VERIFIED (exact), C6] at a = k/40, k = 1..39.
  - [OBSERVED] the capture of 20 of 40 starts.

  So within the ADLM-type class v_1 > v_2 ≥ v_3 ≥ v_4 (the analogue of [S1, Thm 1.3]'s v_3 ≤ v_2 < v_1), neutral
  families arise exactly when v_2 = v_4; the cases v_2 = v_3 > v_4 and v_2 > v_3 = v_4 are covered by Theorem A′. Ties
  v_1 = v_2, and the case v_2 = v_3 = v_4 beyond the existence of this family, are not classified.
- **No measure statement.** The exceptional basins contain more than the orbits: preimages exist, and 1 of 960 random
  rational starts in C5 landed on an exceptional orbit [OBSERVED]. That the union of the basins has Lebesgue measure
  zero is plausible but not proved. The map has rank-deficient pieces, so a countable-union-of-null-sets argument
  needs care.
- **Rate.** No bound on t_0 is given. Near ties, expansion rates approach 1, and orbits can take thousands of resets
  [OBSERVED: C8 recorded up to 2918 resets, and 32 orbits undecided after 3000 resets at a 0.1% near-tie vector].
- **Theorem B (n ≥ 5, conditional).** *Unconditional for every n with v_1 > … > v_n:* Prop. 2.1, Lemmas 1–3,
  Lemma 4, and the empty case of Lemma E_n (the Eneström–Kakeya argument of Section 5). *Conditional on* **Lemma E_n**
  (every face return map over a rotation class with |Z| ≤ n−2 has all eigenvalues outside the closed unit disk):
  Corollary 5 (which invokes Lemma E_n), hence the dichotomy "every orbit reaches the standard n-cycle or lands
  exactly on an exceptional periodic orbit", with at most one exceptional orbit per rotation class. Lemma E_n is
  proved here only for n = 4. For n = 4..7 it holds in 40,200 random float cases, with minimum modulus 1.005
  [OBSERVED, F03]. Existence of the exceptional orbits for n ≥ 5 is not addressed.
- **Novelty.** ADLM pose n ≥ 4 as open [S1, Sec. 3.3, p. 9; the quote in `STATUS.md` and `literature/SOURCES.md` is
  verbatim, including "walk-balks" and "seem", re-read by the referee and by the reviser on 2026-10-03]. The generic outcome ("faster workers end
  up blocked by the slowest") is informal folklore [S11]. The forward-citation check found no n ≥ 4 classification
  (`literature/FORWARD_CITATIONS_2026-10-03.md`). This is not re-checked here.

**What remains open from [S1, Sec. 3.3].** Theorems A and A′ answer only part of the fastest-to-slowest four-worker case:
v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4. They exclude v_2 = v_3 = v_4 (where the analogue of [S1, Thm 1.3] is false) and
v_1 = v_2, and they make no measure or rate statements. Still open:
1. *Ties at the top or v_2 = v_3 = v_4.* v_1 = v_2 is not treated. At v_2 = v_3 = v_4 < v_1 a continuum of neutral
   periodic orbits exists (above), and no full description is given.
2. *The other 23 orderings of four speeds.* For n = 3, [S1, Sec. 3.1] reports experiments ("experiments show") with invariant open sets and
   cycles of length 63,667 when v_3 < v_1 < v_2, so no finite list of this kind is expected in general.
3. *Every n ≥ 5.* Theorem B is conditional on Lemma E_n, and existence of exceptional orbits is unaddressed.
4. *Quantitative statements.* The Lebesgue measure of the exceptional basins (not proved null) and bounds on the
   landing time t_0. [S1, Thm 1.3] does not give these for n = 3 either, so their absence does not affect fidelity to
   that template.

## 11. Statement tags at a glance

| item | tag |
|---|---|
| Prop. 2.1 reset map, existence and uniqueness of the motion | PROVED (self-contained squeeze argument, any positive speeds; nothing taken from [S1] beyond the rules); COMPUTER-VERIFIED C0 |
| Lemma 1, Lemma 2, Lemma 3 | PROVED; independently tested against the true min map by C5(c) (Lemmas 1–2, 4962 steps) and C5(b) (Lemma 3, 4805 regime points), and again by C5N and C5T |
| Face step maps, sum preservation, face invariance | PROVED; C1 recomputes them symbolically under the rigid-phase hypothesis (not hard-coded, but not an independent test of the branch logic; see Section 3) |
| Characteristic polynomials χ_∅, χ_1, χ_adj, χ_opp | PROVED (hand); COMPUTER-VERIFIED C2 (all 11 class × phase return maps) |
| Lemma E_4 (for r_1 > r_2 ≥ r_3 ≥ 1; opposite class needs r_2 > 1) | PROVED; identities COMPUTER-VERIFIED C3, tie faces C4T |
| Lemma 4, Corollary 5, Corollary 6 | PROVED (uses the standard fact ρ(B) < 1 ⇒ B^k → 0) |
| Existence of all four exceptional orbits, closed forms | PROVED; COMPUTER-VERIFIED C4 (symbolic), C5 (240 speed vectors, true map) and C5N (40 near-tie speed vectors, true map) |
| Theorem A | PROVED |
| Theorem A′ (v_1 > v_2 ≥ v_3 ≥ v_4, v_2 > v_4) | PROVED; COMPUTER-VERIFIED C4T (tie faces) and C5T (21 tie speed vectors, true map) |
| Example (4,3,2,1) | COMPUTER-VERIFIED C6 |
| Period ≤ 6 enumeration; basin and rate observations; Lemma E_n for n = 5..7 | OBSERVED |
| Tie family at v_2 = v_3 = v_4 (e.g. (2,1,1,1)) | PROVED by substitution; C6 at (2,1,1,1); capture rate OBSERVED |
| Theorem B (n ≥ 5) | conditional on Lemma E_n (unproved for n ≥ 5); OBSERVED numerically for n = 5..7 |

**Reproduce.** `python3 verification/theorem_a_certificates.py` takes about 14 s on one core and prints PASS. C7 runs
five planted negative controls, and the checkers reject each one: a mixed-sign polynomial, a wrong trace, a no-blocking
map, a perturbed periodic point and a wrong closed form. Separately, a mutated copy with a wrong adjacent multiplier made
the script exit with status 1.

**Integrity note.** Every reviewer so far, including the author of this note, the referee and the reviser, is an AI
agent of one model family. The
agreement of the F03 proof, the blind C8 proof and this write-up is correlated evidence (brief §9.4). A human reading
is required before any claim above level 6.
