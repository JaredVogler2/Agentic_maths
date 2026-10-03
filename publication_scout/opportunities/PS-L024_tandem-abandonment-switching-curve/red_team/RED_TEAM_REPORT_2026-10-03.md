# PS-L024 red-team and independent-replication report (2026-10-03)

Role: red team and independent replicator (brief §9.4). Stance: assume every reported result is false.
Verdict: **SURVIVES**. The counterexamples are real for the model as printed, under both criteria, on the truncated
chains. They are carried to the infinite-state model for the discounted criteria (24/27 claims). No downward
correction of labels or levels is needed. The novelty assessment is unchanged: p = 0 is prior art (LAV 2013);
p > 0 is a minor new result resting on a known mechanism. PARK remains the right decision.

Caveat on correlation: this red team belongs to the same model family as the discovery agent. Agreement is
correlated evidence (§9.4).

## 0. What I did and did not read
* **Read:** the source paper. I re-downloaded it from cambridge.org (CC-BY; 19 pp.; the sha256 of my download,
  `bc00be1a…`, differs from the discovery's hash because Cambridge stamps the download time and IP into each PDF).
  Also read: `deep_dive.md`, `verification/SPEC.md`, F03 `FINDING.md`, the lemma docstring of
  `verification/truncation_bound.py` (the lemma was an attack target), the parameter file `cases.json`, the
  `claims` field of the certificates, and the data file `paper_design.jsonl`.
* **Not read:** the discovery's solver and checker code (`exact_pi.py`, `make_certs.py`, `verify_certificates.py`,
  `mdp.py`, the sweep scripts, and the body of `truncation_bound.py`).
* **Code:** all my code is in `red_team/`. Compute was about 45 CPU-minutes on at most 2 cores.

## 1. Statement fidelity (model reading, attack target 1)
I checked the reading against the printed text (pp. 835–836, 839–840):
* **Conjecture wording.** The frozen quote matches Section 5.1 verbatim: "In the single-server Markovian model with
  preemption and abandonments during service, one might conjecture that if it is optimal to serve in station 1 (2) in
  state (x1, x2), then it is also optimal to serve at station 1 (2) ... in state (x1 + 1, x2) ((x1, x2 + 1))."
* **Operator T (p. 836).** T is exactly what both pipelines implement:
  * cost rate x1(h1+β1K1) + x2(h2+β2K2);
  * abandonment rate x_c·β_c, which includes the customer in service;
  * µ1[p f(x1−1, x2+1) + q f(x1−1, x2) − f], where routing happens at a station-1 completion;
  * min{x_c, a_c}, so serving an empty station means idling;
  * a minimum over the action.

  Section 3 confirms the rest: a station-1 abandoner leaves the system, and q = 1 − p. The cost accounting is
  correct, because the expected lump abandonment cost equals the rate βK·x (compensator).
* **Optimality equations.** DCOE αv = Tv (Thm 4.2) and ACOE g = Tw (Thm 4.3; min β > 0 holds in every case). So
  "optimal to serve station 1" means D1 ≤ D2, which is the reading in `deep_dive.md`.
* **Quantifiers.** The conjecture is informal, and neither the criterion nor p is fixed. The discovery tests both
  criteria and every p, and reports strict violations, so no tie-breaking convention can rescue the conjecture. A
  violation is strict when Δ(x) < 0 < Δ(x+e1), or the mirror for the x2-half. That is the strongest reading
  available.
* **Boundary.** The action at the boundary is forced by non-idling (Prop. 4.1(2)), and every claimed violation is
  interior.

**Verdict on fidelity: correct. K4 (a model misreading) is not triggered.**

Baselines. B45 and B46 satisfy the hypotheses of Thm 4.5 cond. 2 and Thm 4.6 cond. 2. I checked this by hand:
* **B45:** µ1 = µ2 = 4, β1 − β2 − µ2 = 1 ≥ 0, and c̃1 − p c̃2 = 0.6 ≤ c̃2 = 2.
* **B46:** β2 ≥ β1, and c̃2 = 1 ≤ c̃1 − p c̃2 = 3.5.

## 2. Independent re-implementation (`red_team/rt_replicate.py`)
My solver uses a different algorithm and different arithmetic from the discovery pipeline:
1. A float uniformised (relative) value iteration in numpy gives a candidate policy.
2. Exact policy evaluation uses Python `fractions.Fraction` with a hand-written sparse Gaussian elimination (no flint,
   no scipy). For the average criterion, (g, w) is solved with w(0,0) = 0.
3. Exact policy improvement then runs to a fixed point, followed by an exact optimality re-check at every state.
4. Δ is computed on the **whole** interior, not only on [1,8]².

There are two truncation rules:
* `block`, the box {0..L}², which is the discovery's rule;
* `tri`, the triangle x1 + x2 ≤ M, where every transition leaving the triangle is lost. This is a different
  truncation that the discovery did not use.

### Results (`rt_block_L14.out`, `rt_tri_M28.out`)
All 13 cases × 3 criteria (avg, α = 1/10, α = 1/100) were run on block L = 14 and on triangle M = 28.
* **Claims in [1,8]².** The strict violations there are exactly the 40 claims in the certificates: same states, same
  halves, same criteria, and Δ agrees to 4 decimals with the F03 table and `truncation_bound_L30.out`.
* **Agreement across rules.** Block L = 14 and triangle M = 28 give identical lists and values.
* **C1, avg:** Δ(1,1) = −1.0131 and Δ(2,1) = +1.0714, with g = 4.934575. For α = 1/10 the values are −1.1317 and
  +0.8830; for α = 1/100 they are −1.0254 and +1.0520.
* **C2, avg:** −0.6993 and +0.3473.
* **C3, avg:** x2-half at (1,2): +0.1704, −0.0846.
* **P55, avg:** −0.0629 and +0.0164.
* **Baselines.** B45 serves station 2 in all 196 interior states and B46 serves station 1 in all 196 (378/378 on the
  triangle). No violations, which reproduces F01.
* **D2.** Discount-only, as reported in F04: a violation at α = 1/10 and none under avg or α = 1/100.
* **Weakest claim, C4@(2,7) under avg.** Δ = +0.0025 and −0.3571, identical on block L = 14, triangle M = 28 and
  (per the discovery) block L = 30. The rule-independence gives some extra comfort, but it is still not certified on
  the infinite model.

### Things the discovery did not report (all benign for the claims)
* **Spurious violations near the box edge.** The block truncation produces strict violations at the edge of the box,
  for example:
  * P54: x1-half along x1 = 13 for every x2;
  * P55: x2-half along x2 = 12;
  * D2: (13,13);
  * C4 also has extra ones at x2 ≥ 9–12.

  These are artefacts of L = 14, and the discovery rightly limits its claims to [1,8]². Any future sweep or note must
  keep the scan window far from L, as the sweep did (scan M = 10 with L = 40).
* **Possible further C4 violations.** C4 has violations at (1,11) avg and (2,9) α = 1/10, outside the claimed window.
  They may be genuine but were not claimed, and I do not claim them either.

### Negative controls (`rt_controls.out`): all pass
* Flipping the policy at (1,1) or at (2,1) of C1 gives an exact re-evaluation that is non-optimal with a strictly
  larger gain, so the optimal action is unique.
* Perturbing w(1,1) by 10⁻⁹ breaks the evaluation equation.
* A claim of the wrong half (x2) at C1 (1,1) is rejected.
* Positive controls: the baselines give no violations, and every optimal policy passes the optimality check.

## 3. Coupling lemma / truncation bound (attack target 3)
I re-derived each step of the lemma independently.
* **(a) Coincidence of the two models.** The block rule changes rates only at x1 = L (arrival 1 blocked) and at
  x2 = L (arrival 2 blocked; a routed completion leaves). So under shared clocks and any history-dependent policy,
  the paths coincide up to τ = the first time x1 = L or x2 = L. Correct.
* **(b) Domination of S by Z.** S has up-rate exactly Λ, since routing leaves S unchanged and only arrivals raise it.
  Its down-rate is at least β_min·S. A coupling that shares the arrival clock and thins S's abandonments into Z's
  deaths when S = Z keeps S ≤ Z. Crossing is impossible because S jumps up only together with Z. Z is M/M/∞
  marginally under any non-anticipating policy, and non-explosive. Correct; it needs β_min > 0, which holds in every
  case.
* **(c) Cost bound B.** The bound uses the exact M/M/∞ mean s·e^{−bt} + (Λ/b)(1 − e^{−bt}), which gives
  B(s) = c_max(s/(α+b) + Λ/(α(α+b))).
  * The docstring's parenthetical ("from E Z(t) ≤ s e^{−bt} + Λ/b") is misdescribed, because that cruder bound gives
    Λ/(αb). This is cosmetic: the stated B is valid and tighter.
  * At τ, |X_τ| ≤ 2L − 1 in both models, so B(2L) suffices.
  * The truncated model also satisfies (b) and (c): blocking only removes up-jumps, and the overflow departure only
    adds down-jumps.
* **(d) Laplace transform ψ.** The first-step recursion φ_k = Λ/(Λ + α + k b(1 − φ_{k−1})) is correct. I
  cross-checked the product ∏φ_k against an **exact rational tridiagonal solve** of the hitting-time Laplace
  transform: they are identical (`rt_trunc_bound30.py`, assert ps == pl). A float solve is inaccurate here (values
  around 1e-27), which is why the exact solve is needed.
* **Infimum over policies.** Any policy is a function of the state history, and every truncated history is also an
  infinite-model history. So |inf_π V^π − inf_π V_L^π| ≤ sup_π |V^π − V_L^π|, and the truncated optimum is attained
  by a stationary policy extended arbitrarily outside the box. Correct.
* **(e) Error on Δ.** The weight is µ1(p + q + 1) + 2µ2 = 2(µ1 + µ2). ψ increases with |y|, so using ψ at the largest
  stencil sum is the right choice. The discovery uses |x|+1 of the first state; I used i+j+1, the maximum over both
  stencils. Theirs is slightly more conservative (for C1 at α = 1/10: 1.160e-5 against my 1.099e-5).

**Recomputation (`rt_trunc_L30.out`, `rt_trunc_P_L20.out`).** The bound is in exact rationals and Δ_L comes from my
float PI; the margins are at least 0.011, against a float error of about 1e-10.
* **Lifted: 24 of 27 claimed discounted pairs.** These are C1, C2, C3, C4, D1 and C6 at L = 30, and P46, P54 and P55
  at L = 20.
* **Not lifted:** C5 (bound about 93 and 1.4e4) and D2 at α = 1/10 (bound 2.34).

This matches the discovery's 24/27 exactly. (Rows with sign_ok=False in that file are (state, α) pairs that were not
claimed for that α.)

**Verdict on the lemma: sound.** The discounted claims for p ∈ {1/4, 1/2, 1} hold in the infinite-state model of
Theorem 4.2, and so does C6 at p = 0.

## 4. F05 (paper-design prevalence)
* **Stored hits.** I re-checked all 205 stored hits by a separate float average-cost PI (`rt_paper_hits.py`).
  * At L = 30, 204/205 reproduce the first stored violation.
  * The exception is corner 33 (β1 = β2 = 0.1, g ≈ 26.7), which fails only because L = 30 is too small for a
    lightly abandoning system.
  * At L = 40, 50 and 60 that instance reproduces, with values stable to 5 decimals (`rt_hit33.out`). So all 205
    reproduce at an adequate L.
* **Headline count.** The 1,501/6,400 count itself (including the non-hits) was **not** independently recomputed. It
  stays `EXPERIMENTAL_SIGNAL` (float only), which is correctly labelled.
* **Caution for future sweeps.** In low-β corners, L = 30 truncation can flip small-margin signs, so the sweep's
  L = 40 is at the edge of adequacy for β = 0.1 corners.

## 5. Literature collision (≤ 30 min, web search 2026-10-03)
* **Queries:**
  * tandem queue + abandonment + switching curve / non-monotone / counterexample;
  * "two-stage queue with abandonments" + conjecture;
  * Ayhan 2022 open-problem note;
  * DKL 2011 full text;
  * cμ/θ + tandem + routing;
  * 2024–2025 tandem abandonment server allocation.
* **Found:** LAV 2013 (already in the folder), the Ayhan/Andradóttir throughput papers (a different objective),
  Hristov et al. 2018 (startup cost, no abandonment), and Atar–Giat–Shimkin.
* **Not found:** any p > 0 counterexample or proof.
* **Still blocked:** DKL 2011 full text (D. Down's publication page has no PDF link) and the Ayhan 2022 note
  (paywalled). Both concern p = 0 or a different objective.

**No new collision (K3 not triggered for p > 0).**

## 6. Issues (none forces a downgrade)
1. **No infinite-state certificate for the average criterion.** All average-cost claims are truncated-chain claims,
   which F03 states correctly. The weakest is C4@(2,7), with margin 0.0025. It is rule-independent between block and
   triangle truncation.
2. **Spurious violations at the box edge** (section 2). The claims avoid them, but any future sweep must keep the scan
   window far from L.
3. **Cosmetic:** the B(s) derivation note in the lemma docstring is misstated (section 3c); the formula itself is
   valid.
4. **F05 headline count** not independently recomputed (only the stored hits were).
5. **Prior-art audit incomplete** for the p = 0 literature (DKL 2011, Blok 2016, Salch 2013) and for Ayhan 2022.
6. **Correlated verification:** every check so far comes from one model family.

## 7. Recommendation
* **Label and status.** Keep `CANDIDATE_COUNTEREXAMPLE` and PARK.
* **Ladder.** The result survived this adversarial pass, so it is eligible for level 4 ("survived adversarial
  attack") at the orchestrator's discretion. I have not raised anything.
* **Novelty classes.**
  * p = 0 (F02): *literature identification / rediscovery* of LAV 2013.
  * p > 0 discounted: *new result* (minor), on infinite-state models.
  * p > 0 average: *new result* on truncated chains only.
