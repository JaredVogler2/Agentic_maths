# PS-L064 status

Track(s): P, O · Ladder level: 4 · Label: `EXPERIMENTAL_SIGNAL` · Status: active · Role: none · Lead class
(brief §5.1): unreproduced computational claim (pattern 4) + computation stopped early (pattern 3)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** S1 (Abouee-Mehrizi, Mirjalili, Sarhangian, IJOC 2025,
doi:10.1287/ijoc.2023.0245; arXiv:2307.09395v2) §5: "In the absence of structural properties, the large state-space of
our problem makes using exact approaches for m>3 computationally intractable. For instance, for a problem with m=5,
γ=7, and assuming maximum 20 units for each x_i ... 7×21^4=1,361,367 states". §6.3: "For m=3 we compare the performance
directly with that of the optimal policy; for m=5 with the lower-bound obtained from the partial information relaxation
approach; and for m=8 with an (approximate) Myopic policy." Our question: certified V* and true optimality gaps of the
published Myopic/ADP policies and IR bounds for the 36 published m = 5 settings (and m = 8), under the model the
authors' code actually runs (orders z <= 20 - Σx). Full statement: deep_dive.md §1.

**Why an agent can win here (§5):** the obstacle was state-space size as perceived from the paper text. Reading the
code shows the coded model has 74,382 states at m = 5 (6.2M at m = 8), and two certified CPU solvers plus bit-exact
replicas of the authors' estimator settle it quickly (lead.md).

**Strongest prior art (with inspection level):** Farrington et al. arXiv:2303.10672v1 (full text): GPU VI for 2/36 m = 5
settings under a per-age capacity model, m = 8 infeasible (F01). S1 full text; S2 code read; Mirjalili 2022 thesis
partial. `literature/SOURCES.md`.

**Attack strategies:** A1 exact VI with explicit multinomial enumeration (numpy) and weekly MacQueen bounds: done for
m = 3 and m = 5 (36 + 36 settings). A2 recursive one-unit convolution (numba): done m = 5 cross-check; m = 8 exogenous
settings solved, endogenous m = 8 running/partial (see LOG). A3 (not started): (s,S,S(x)) and other structure tests,
re-running the authors' ADP with the F05 defect fixed. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):**
- K1 (by 2026-10-18): an independent red-team re-implementation from S1 and S2 disagrees with our V*(0,0) by more
  than 1e-6 in any of the 36 m = 5 settings, or fails to reproduce the 36 published iteration-0 costs with our Myopic
  policy -> FALSIFIED, stop.
- K2 (by 2026-10-18, owner tasks T1-T4): a 2024-2026 publication or thesis reports exact optimal values or true
  ADP/Myopic gaps for >= 10 of S1's 36 m = 5 settings under the coded model -> PRIOR_ART_COLLISION, KILL track P (keep
  track O).
- K3 (by 2026-11-01): if the 18 endogenous m = 8 settings cannot each be solved within 1 core-hour, or if the true m = 8
  ADP gaps are all below 2% (no story beyond m = 5) -> narrow to a track-O contribution and PARK track P.

**High-ceiling budget and milestones:** not a campaign.

**High-value signal (brief §9.6):** none at the level of §9.6. F04 is a benchmark-level signal.

**Evidence so far:** F01-F06; `work/A1_exact_vi/` (m3_results.csv, m5_results.jsonl, m5_summary.txt,
m5_table3_comparison.txt, verify_m3.txt, verify_m5.txt); `work/A2_recursive_convolution/` (crosscheck_m5.txt,
m8_results.jsonl); `reproduction/REPRODUCTION.md`. Red team 2026-10-04 (`red_team/RED_TEAM_2026-10-04.md`): F02 survives (36/36), F03 survives on 4/36 m = 5 settings (kappa = 10 only; kappa = 100 unverified) (independent policy-iteration solver, own simulator, negative controls), F04 survives with a corrected Table-3 subset, F05 survives independently at the code level and is now strengthened to a `PROOF_DRAFT` theorem: the implemented estimator converges to a conditional shelf-life expectation, not the intended joint expectation; numerical policy impact is still unquantified. F06 remains unverified. No CI.

**Next gate:** keep three claims separate. (1) F05 theorem is ready for specialist/code review but needs a corrected-code impact experiment before it can explain ADP performance. (2) F03 opportunity-level replication still needs the remaining m=5 settings, especially kappa=100. (3) F06/m=8 remains a separate unverified extension. Literature tasks T1/T2/T4 and source-repository issue/erratum check remain.

**Human-only items:** owner tasks T1-T4 (literature, <= 10 min each). Any contact with the authors (F05 defect, F02
scaling) or an issue/PR to INFORMSJoC/2023.0245 or MDPax is a public action and needs owner approval.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness audited: partial prior art (F01), remainder open as of 20261004 to audit depth |
| 2026-10-04 | 1 → 2 | baseline reproduced: m = 3 Figure 6 values to 4e-11 (F02), m = 5 iteration-0 costs to 2.3e-13 (F03) |
| 2026-10-04 | 2 → 3 | new signal: certified V* for 36 m = 5 settings incl. 34 not in S3 (F03); true gaps (F04); code defect (F05); m = 8 exact on CPU (F06) |
| 2026-10-04 | 3 → 4 | survived adversarial attack: independent red-team re-implementation (policy iteration + contraction certificate, own simulator, 3 negative controls rejected) reproduces F02 36/36 and F03 on 4/36 m = 5 settings (kappa = 10) to <= 4e-13; correlated-evidence caveat (same S2 code reading, same model family); F04 subset corrected, F06 unverified (`red_team/RED_TEAM_2026-10-04.md`) |


**2026-10-05 F05 advancement:** `findings/F05_mc-greedy-step-shelf-life-sample-defect/THEOREM.md` formally characterizes the estimator limit. Opportunity ladder remains 4; no numerical impact claim was promoted.
