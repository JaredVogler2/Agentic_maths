# Summary for the human researcher (prompt §27)

**As of 2026-09-27 12:50 UTC.** Full detail is in `MASTER_STATUS.md`, `CANDIDATE_MATRIX.md`, `ACTIVE_PROJECTS/` and
`EXPERT_REVIEW/`. Nothing here is peer reviewed. Every result was produced by AI agents; their mutual agreement is
correlated evidence, not independent human verification.

## 1. What was searched

* **Scouting.** Five scouting agents plus the orchestrator searched Tier A (IE/OR: scheduling, queueing, reliability,
  combinatorial optimisation, manufacturing), Tier B (algorithmic game theory, online algorithms) and Tier C
  (computational sciences). The scouts were stopped early by an account limit. The result is 54 leads in 12 fields
  (40 IE/OR, 48 not in the earlier repositories).
* **Deep dives.** Twelve leads received a prior-art audit, a pilot and 12-criterion scores. Logs: `SEARCH_LOG.md`,
  `LITERATURE/`.

## 2. What was rejected or parked, and why

| lead | reason |
|---|---|
| PS-L022 DPS weight monotonicity | no counterexample in exact adversarial search; only a proof would be publishable |
| PS-L023 CGL strict-priority conjecture | statement inaccessible (paywall; HAL anti-bot) |
| PS-L024 tandem abandonment | signal only in truncated models; needs a rigorous infinite-state certificate |
| PS-L004 open-shop normality Nor(3) | high value, but pilots only reproduce the known bounds |
| PS-L029/030 exact 2EC and 1,2-TSP gaps, PS-L042 FF(4) = 11 | finite, certifiable, low significance; kept as possible short notes |

## 3. Strongest surviving publication paths

### PS-A01 (primary): conjecture (2.34) on Birnbaum-importance patterns of Lin/Con/k/n:F systems

* **Result.** The conjecture fails for every k ≥ 3 (proof draft), including the narrow reading (adjacent components).
  For 3 ≤ k ≤ 40, the exact set of failing n is known under both first-half conventions (computer-assisted proof).
  The smallest counterexample is k = 3, n = 72: I(36) < I(34).
* **Mechanism.** The rotating sign of the k-bonacci Binet error at multiples of k. The violations are exponentially
  small (10^−13.7 to 10^−463.5) and start near n ≈ 2k².
* **Checks.**
  * Three verifiers in three languages (76 certificates), with an independent GP re-verification of the thresholds.
  * Arb interval checks of all lemmas.
  * A blind red-team replication: no fatal findings; two major and several minor issues, all fixed.
* **Uncertain.** Novelty, because Chang, Chen & Hwang (2002) and Zhu, Yao & Kuo (2012) are unread (paywalls). Also
  whether the original wording has qualifiers.
* **To make it publishable.**
  1. A human reads those two papers.
  2. A human checks the ~2-page proof.
  3. The prose is rewritten or checked according to the venue's AI policy.
* **Venue category.** Reliability or OR note (IISE Transactions technical note; Operations Research Letters), or
  Discrete Applied Mathematics. An arXiv preprint first.

### PS-A02 (secondary): the withdrawn Chen–Whitt extremal orderings for GI/GI/1 higher moments

* **Result.** All six conjectured inequalities fail for k = 2 (and k = 3):
  * at n = 2, with exact rational counterexamples;
  * in steady state, certified with interval arithmetic.
  For (b)-lower, an exact family fails on whole heavy-traffic intervals of ρ, for example ρ ∈ (251/343, 1).
* **Checks.**
  * A GP brute-force re-verification (17 finite and 132 steady-state certificates).
  * An exact reproduction of the 2022 paper's Table 1 and Example 1.
  * A red team (running when this was written).
* **Uncertain.**
  * Yan Chen's 2022 dissertation (anti-bot wall) may already contain counterexamples.
  * The exact hypotheses of the 2021 theorems are unread (paywall).
* **To make it publishable.** Read both; the red-team outcome; decide whether to inform the original authors (your
  call).
* **Venue category.** Queueing Systems (the venue of the original theorems and the correction); arXiv first.

### PS-A03 (exploratory, now parked): 3-player price of stability

* **Result.** A certified lower bound PoS(3) ≥ 1.5738080 (an exact rational instance with a unique equilibrium),
  confirmed by four independent checkers. The published bound is 1769/1126 ≈ 1.5710; an exact family has supremum
  4819/3062.
* **Why parked.** A systematic search on graphs with at most 6 vertices found nothing better, and the gain is only 4.4 %
  of the open gap. It is parked by the pre-registered kill rule. A short note is possible only if bundled with k = 4, 5;
  that is your decision.

### PS-A04 (exploratory replacement): First-Fit on interval graphs

* **Result so far.** The pilot computed FF(4) = 11 (clique number 4), a value not found in the sources checked. An agent
  is building an independent, checkable certificate and testing whether FF(5) is within reach.

## 4. Human input needed (in priority order)

1. **PR route.** PR #98 was merged, and the later commits are on the branch but in no PR. The permission classifier
   blocked a force-push. Please choose one:
   * (a) allow the force-push or rebase;
   * (b) allow merging `main` into the branch;
   * (c) another route.
2. **Read four sources** (none is accessible to the agents):
   * Chang–Chen–Hwang 2002;
   * Zhu–Yao–Kuo 2012;
   * Chen–Whitt 2021a;
   * Chen's 2022 dissertation.
3. **Check two short proofs.** The PS-A01 lemmas and theorems (elementary: Rouché, Descartes, circle geometry,
   linear recurrences). The PS-A02 Wiener–Hopf formula use.
4. **Decide on authorship, disclosure and outreach.** The draft outreach texts in the expert packets are marked
   do-not-send.
