# PS-L027 status

Track(s): P · Ladder level: 3 · Label: `CANDIDATE_COUNTEREXAMPLE` · Status: active · Role: none · Lead class
(brief §5.1): rank 4 (applied-probability/queueing conjecture) with a rank-1 certificate component
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Leskelä 2022 (arXiv:2204.11856v1 §2, Queueing Systems 100:213–215),
Problem 1: "Is it always true that c1 ≤ c2 ⟹ w(c1) ≥ w(c2), (1) and if not, what is a simple necessary and sufficient
condition for λ(t) that is needed for (1) to be valid?" with w(c) "the mean stationary workload", λ_c(t) = λ(ct)
stationary ergodic, IID service, stable queue. Disproved by Shmalo (arXiv:2609.25084v1) with 64/128-state Markov
environments; he does "not assert a minimum number of states for a counterexample" (§9). This project's question:
the smallest number n of environment states admitting a counterexample (any service law, any stable traffic).

**Why an agent can win here (§5):** finite certificates + cheap searches + lower bound reducible to a
finite-dimensional covariance inequality (`lead.md`).

**Strongest prior art (with inspection level):** Shmalo 2026 (full text): 64 states; Leskelä 2022 (full text);
Bäuerle–Rolski 1998 (abstract): reversible + stochastically monotone chains satisfy (1) at all traffic (so all 2-state
chains, F02); Chang–Chao–Pinedo 1991 (metadata via Leskelä): q_ij = α_i chains.

**Attack strategies:** A1 light-traffic (second-order) search over generators: n ≤ 23 nothing found, n = 24 found
(F05); A2 certification (arb ball + exact rational + Shmalo Cor 2.4): 24-state certified (F04); A3 finite-traffic
truncated-CTMC probe for n = 3 (F08); A4 symbolic/analytic proof for n = 3 at second order: real-spectrum case
proved (draft), complex case numerical (F07). Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):**
- K1: a posted/published counterexample with ≤ 24 states, or a paper/version by Shmalo or others treating minimality,
  appears → PRIOR_ART_COLLISION for F04; KILL the "smaller example" angle (keep F07 only if not covered).
- K2: Shmalo Thm 2.1 / Cor 2.4 found flawed and the independent CTMC check cannot be made rigorous → F04 FALSIFIED as a
  certificate (downgrade to EXPERIMENTAL_SIGNAL).
- K3: after one more work block, neither (i) a rigorous proof of the 3-state complex case nor (ii) a second-order
  reversal with n ≤ 23 nor (iii) a finite-traffic reversal with n ≤ 6 is obtained → PARK (value of a lone 24-state
  instance is too small for a note).
- K4: a red-team pass finds the 3-state real-spectrum argument wrong → F07 FALSIFIED.

**High-ceiling budget and milestones:** n/a.

**High-value signal (brief §9.6):** 2026-10-04, F04 (certified 24-state counterexample < published 64). Caveat: a
parameter instance of the published construction; next milestone: red team + statement-fidelity check, and a lower
bound (F07) to make it a publishable unit.

**Evidence so far:** `work/A0_baseline/`, `work/A1_lighttraffic_search/`, `work/A2_certify/`,
`work/A3_finite_traffic_small_n/`, `work/A4_three_state_second_order/`, `verification/independent_ctmc_check.py/.out`,
`verification/independent_A_quadrature.py/.out`, `findings/F04_cycle24-light-traffic-reversal/certificate_cycle24.txt`.
All agent-written; correlated verification.

**Next gate:** rigorous (interval-arithmetic) proof of the 3-state complex-pair case of F07 → then "no 3-state
environment reverses at second order" is a PROOF_DRAFT for n = 3; plus a moderate-traffic search for n = 3..6 with
certified truncation (done-criterion: either a certified finite-traffic reversal with n ≤ 6 or a documented null
over a pre-registered grid).

**Human-only items:** expert judgement on whether "24 vs 64 states" plus a 3-state light-traffic theorem is a note.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness of the minimum-state question checked, dated (F01); 2-state case found settled (F02) |
| 2026-10-04 | 1 → 2 | Shmalo's 64-state numbers reproduced (F03) |
| 2026-10-04 | 2 → 3 | certified 24-state light-traffic counterexample (F04), independent checks |
