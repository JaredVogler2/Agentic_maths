# PS-A02 — Extremal higher moments in the GI/GI/1 queue: the withdrawn Chen–Whitt orderings

**Promoted from lead:** PS-L021 (deep dive `DEEP_DIVES/PS-L021_chen_whitt_extremal_moments.md`; reproduction
`REPRODUCTIONS/PS-L021_REPRODUCTION.md`). **Field:** queueing theory (OR). **Discovery code:**
`DEEP_DIVES/pilots/chen_whitt/`. **Independent verifier:** `verify/verify_cw.gp` (PARI/GP).
**Status (2026-09-27):**
* `INDEPENDENTLY_VERIFIED_CANDIDATE` for the finite-n counterexamples (exact rationals; Python Lindley recursion and a
  GP brute-force path enumeration agree exactly).
* `INDEPENDENTLY_VERIFIED_CANDIDATE` for the steady-state counterexamples (rigorous Arb interval arithmetic via
  Wiener–Hopf roots, cross-checked with GP `polroots` at 250 digits).

Nothing here is peer reviewed and no human has checked it.

## 1. Frozen statement

Source: display (1) of Y. Chen and W. Whitt, *Applying optimization theory to study extremal GI/GI/1 transient mean
waiting times*, Queueing Systems (2022), DOI 10.1007/s11134-021-09725-8 (full text read). It quotes Theorems 1 and 3 of
Chen & Whitt (2021a).
* Classes: interarrival U ~ F ∈ P(1, c_a², [0, M_a]) (mean 1, scv c_a², support in [0, M_a]); service
  V ~ G ∈ P(ρ, c_s², [0, ρM_s]).
* Extremal two-point laws:
  * F_0 = {0: c²/(1+c²), 1+c²: 1/(1+c²)};
  * F_u = {1 − c²/(M−1): (M−1)²/(c²+(M−1)²), M: c²/(c²+(M−1)²)};
  * G_0 and G_u are the same shapes scaled by ρ.
* Waiting times: W_0 = 0, W_n = (W_{n−1} + V_{n−1} − U_{n−1})^+.
* Claimed for all 1 ≤ n ≤ ∞ and k ≥ 2, "for interarrival-time and service-time distributions with bounded support":
  * (a) E[W_n(F_u,G)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F_0,G)^k] for all G;
  * (b) E[W_n(F,G_0)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F,G_u)^k] for all F;
  * (c) E[W_n(F_u,G_0)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F_0,G_u)^k] for all F, G.
* The correction (Queueing Systems 102 (2022) 553–556, DOI 10.1007/s11134-022-09797-0) states that the proofs of
  Theorems 1–3 are invalid, so they "become conjectures remaining to be proved or disproved".

## 2. Claims (k = 2 and 3)

| inequality | finite n (k = 2; smallest n) | steady state n = ∞ (certified, k = 2 and/or 3) |
|---|---|---|
| (a)-upper | **fails at n = 2** (G = G_u; exact) | **fails**, both with G = G_0 (124 certified cases) and with G = G_u |
| (a)-lower | **fails at n = 2** (random G; exact) | **fails** (G = G_0, F varied; e.g. 13.07955 < 13.07987) |
| (b)-upper | **fails at n = 2** (F = F_u; exact, +1.7 %) | **fails** (F = F_0, G varied; e.g. 8.31703 > 8.31543) |
| (b)-lower | **fails at n = 2** (F = F_u; exact) | **fails** (certificates persist at n = ∞; also 55.8892 (G_0) > 55.8043 (G)) |
| (c)-upper | **fails at n = 2** (exact) | **fails** (e.g. 54.70646 > 54.70487 at (F_0, G_u)) |
| (c)-lower | **fails at n = 2** (exact) | **fails** |
| n = 1 (all six) | holds in every test, consistent with the Tchebycheff-system argument (a positive control) | — |

Every finite-n entry is an exact rational certificate verified independently by GP brute force (17 in total). Every
n = ∞ entry is an Arb-certified interval, cross-checked by GP `polroots` (129 in the current export, more in the
search logs).

Clean examples, with values exact at finite n:
* **(a)-upper and (c)-upper, n = 2, k = 2.** c_a² = 1, M_a = 3, ρ = 1/2, c_s² = 2, M_s = 4, G = G_u = {1/6: 9/11, 2: 2/11}.
  F = {0: 32/65, 5/3: 1/5, 13/6: 4/13} gives E[W_2²] = 3333766/4601025 = 0.724570. This exceeds
  E[W_2(F_0,G_u)²] = 1399/1936 = 0.722624.
* **(b)-lower and (c)-lower, n = 2, k = 2.** c_a² = 4, M_a = 8, ρ = 3/4, c_s² = 1/2, M_s = 9/2, F = F_u = {3/7: 49/53, 8: 4/53}.
  G = {3/7: 49/67, 13/8: 18/67} gives E[W_2²] = 38691/44944. This is below E[W_2(F_u,G_0)²] = 38891/44944.
  The violation persists at n = ∞: 74.7278 against 76.9208 (certified).

## 3. Methods

* Exact transient moments: Lindley recursion in rationals (`cw_lattice.exact_moment`); independent brute force over
  all paths with W_n = max(0, max_j Σ_{i≥j}(V_i − U_i)) in Python (`cw_verify.py`) and in GP (`verify/verify_cw.gp`).
* First-order optimality test (Chen & Whitt 2022, Cor. 1, extended to any k):
  * the gradient φ(u) = Σ_i E[W_n^k | U_i = u] (and ψ for G) is computed on a lattice;
  * a moment-constrained LP is solved over the lattice;
  * an improving LP value proves the extremal candidate is not a local optimum, and the improvement is then confirmed
    exactly at a finite step.
  * The code reproduces the paper's Example 1 LP solution exactly (`REPRODUCTIONS/PS-L021_REPRODUCTION.md`).
* Steady state:
  * W = h·sup of the lattice random walk with E[s^M] = Π_{|z_j|>1} (z_j − 1)/(z_j − s) (Wiener–Hopf).
  * The roots are isolated rigorously (python-flint / Arb), giving intervals for E[W^k], k ≤ 3.
  * Validated against a closed form (skip-free walk) and against power iteration.
  * It reproduces the paper's k = 1 steady-state finding (their three-point law beats F_0 given G_0).
  * GP `polroots` cross-check.

## 4. Open items

1. (done) Steady-state violations were found for all six inequalities.
2. Mechanism at n = 2 (explicit formula for E[W_2^k] as a quadratic form in F): why the two-point laws are not extremal.
3. Which statements survive: n = 1 (classical); whether (c)-upper holds at n = ∞; smooth (density) versions.
4. Novelty: Yan Chen's 2022 dissertation (anti-bot wall; not read) and the 2021a paper (paywall) — expert/human check.
5. Red team, manuscript, venue file, expert packet.
