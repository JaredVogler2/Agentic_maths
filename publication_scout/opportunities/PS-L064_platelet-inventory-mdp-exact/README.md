# PS-L064 platelet-inventory-mdp-exact

**Status:** active · ladder 4 (red-teamed core) · label `EXPERIMENTAL_SIGNAL` · decision **GO (narrow)** · tracks P, O · created
2026-10-04 (run claude/jolly-faraday-7vsbpx).

**Question.** Abouee-Mehrizi, Mirjalili and Sarhangian, "Platelet Inventory Management with Approximate Dynamic
Programming", INFORMS J. Computing 38(1):207-231 (2025), doi:10.1287/ijoc.2023.0245, arXiv:2307.09395v2 (S1). The paper
solves its platelet MDP exactly only for m = 3, calling m = 5 intractable ("7×21^4 = 1,361,367 states"). At m = 5 it
compares its ADP policy only with an information-relaxation (IR) lower bound, and at m = 8 only with Myopic. What are
the exact optima and the true gaps?

**What we found (2026-10-04).**
- F01 `PARTIAL_PRIOR_ART`: Farrington et al. (arXiv:2303.10672) already solved 2 of the 36 m = 5 settings by GPU VI
  (49.5 h), under a different per-age capacity rule.
- F02 `REPRODUCED_BASELINE`: m = 3 reproduced exactly (Fig. 6 "Optimal" to 4e-11). The published "optimal" values are
  under-converged by 0.07-0.49% (VI tolerance 0.1). The Fig. 4 data carry an extra factor 0.95.
- F03 `VERIFIED_FINITE_RESULT`: the authors' **code** orders up to 20 units in total, so the m = 5 MDP has only
  **74,382 states**. All 36 settings were solved with certified bounds (width < 1e-9) in seconds on one core, by two
  algorithms. Our exact Myopic policy plus a replica of the authors' estimator reproduces all 36 published Myopic costs
  to 2.3e-13.
- F04 `EXPERIMENTAL_SIGNAL` (red team corrected the subset: Table 3 = 5 Table-2 scenarios incl. exo-emp, excl. exo-base; corrected true ADP(best) mean/max 3.66/12.05 and LB looseness 4.40/9.66 at κ = 10; see red_team/): on the 30 Table-3 settings, the published ADP-vs-LB gap (κ = 10: mean 7.2%, max 22.5%;
  κ = 100: 5.8%, 9.7%) splits into a true ADP gap (3.7%/12.1%; 2.8%/5.9%; CRN estimates) and IR-bound looseness
  (4.3%/9.7%; 3.5%/5.8%). Exact Myopic gaps are 5.0%/13.1% (κ = 10) and 20.7%/37.8% (κ = 100). In the worst case the
  LB is 9.7% loose, but ADP is still about 12% above optimal and no better than Myopic.
- F05 `PROOF_DRAFT`: a loop-variable defect in the authors' Monte Carlo greedy step (`ExpDisCost`) makes all 100
  replications reuse one shelf-life draw. It affects m = 5 ADP iterations 1-10 and all of m = 8. A formal theorem shows the implemented Monte Carlo average converges to a conditional shelf-life expectation rather than the intended joint expectation; impact on the learned policy is not yet quantified.
- F06 `EXPERIMENTAL_SIGNAL` (m = 8, A2): the coded model has 6,216,210 states (Farrington et al.: 12.6 billion under
  their convention, "infeasible"). V* was certified for 9 of 36 settings (6 exogenous, 3 baseline-endogenous with κ = 10), each in about 90-135 s on one core.
  Endogenous Bellman steps take 2.2 s per weekday, so all 36 settings need about 2 core-hours. CRN-estimated true gaps
  of the published m = 8 ADP(best) are 2.2-7.5%, and of the approximate Myopic 4.8-46.4%. Endogenous results so far
  are in `work/A2_recursive_convolution/m8_results.jsonl`.

Results are methods/benchmark statements about a published model. They are never recommendations about real patients
or hospitals (§3.2).

**Layout.** `lead.md`, `deep_dive.md` (novelty gate, scores, decision), `literature/SOURCES.md` (+ CC BY text of S1,
hashes), `reproduction/REPRODUCTION.md`, `work/SEARCH_LEDGER.md`, `work/A1_exact_vi/` (numpy solver, replicas of the
authors' VI and simulator, independent verifier), `work/A2_recursive_convolution/` (numba solver, m = 5 cross-check,
m = 8), `findings/F01..F06`.

## For the red team (precise claims and how to re-run)
Clone the authors' repo to `$REPO` (commit b9c4b01). Then, in `work/A1_exact_vi/`:
1. `python3 run_m3.py $REPO` must give `jacobi_replica == fig6_optimal` to 1e-9 in 36/36 rows and `exact_lo - fig6_optimal`
   in [1.2365, 1.7255] (F02).
2. `python3 run_m5.py $REPO` (rm m5_results.jsonl first) must give `sim_replica_myopic[0] == pub_it0_cost` (|diff| <=
   1e-9) in 36/36 settings and the V*(0,0) values of `m5_vstar_table.txt` (F03). Attack points: the reading of
   `orders()` (action set z <= 20 - Σx), the OUFO update (eqs. 3-4), the holding cost charged on expiring units, the
   NB truncation at 20, ties to the smallest z, and the MacQueen bound for the weekly operator (β = 0.95^7).
3. `python3 verify_bellman.py 5 30 2` (independent RHS); `python3 ../A2_recursive_convolution/crosscheck_m5.py`.
4. `python3 analyze_m5.py` reproduces the F04 tables. Check whether Table 3's ADP row really is the "best of
   iterations 0-10" (our recovery: 2.36/7.23/22.49/5.90 for κ = 10).
5. F05: read `src/ m = 5/ADP.py` lines 183-195 and `src/m = 8/ADP.py` lines 121-133.
6. Best independent check: re-implement the model from S1 + S2 without reading our code.

Correlation caveat: A1, A2 and the verifier come from one agent session and one reading of the model.

**Red team 2026-10-04** (`red_team/RED_TEAM_2026-10-04.md`): independent policy-iteration solver + own simulator. F02 survives (36/36); F03 survives on 4/36 m = 5 settings (κ = 10; κ = 100 unverified) (<= 4e-13); F04 survives with a corrected subset; F05 confirmed; F06 unverified. 3 negative controls rejected.

## Owner tasks (blocked sources, <= 10 min each)
T1 read the Mirjalili 2022 thesis Ch. 6 in full; T2 open the two 2026 blood-bank papers citing Farrington et al.;
T3 list works citing doi:10.1287/ijoc.2023.0245; T4 check the Annals of OR version of Farrington et al. (details in
`literature/SOURCES.md`).

**Next falsifiable step.** Red team K1. Then solve the remaining 27 m = 8 settings (K3: each <= 1 core-hour) and
compute true m = 8 ADP gaps by CRN replica.
