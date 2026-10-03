# F02 Independent HiGHS reproduction of S1's published optima on 50 solved instances (5 groups)

Opportunity: PS-L060 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
An independent implementation (Python; PIEF-CYCLE or CF-CYCLE + PIEF-CHAIN; HiGHS 1.15.1 MIP, 1 thread) solved all
50 instances of five 10-instance groups that S1 reports as fully solved:
(|R|, |N|, K, L, w) = (50, 0.05, 3, 3, weighted), (100, 0.10, 4, 5, weighted), (200, 0.20, 5, 10, weighted),
(100, 0.05, 6, 6, unweighted), (200, 0.10, 3, 6, unweighted). For each group with a published LP gap (4 of 5), the
mean of our exact optima lies inside the interval implied by the app's rounded "Value of LP relaxation" minus
"LP Gap" for PIEF-CYCLE+PIEF-CHAIN (`compare_published.out`): 429.7, 2375.3, 44.4, 115.7. For the fifth group only
the LP value is published; our mean LP (9491.58) rounds to the published 9492.
Per-instance published optima do not exist publicly, so the reproduction is at the level of 10-instance means
(**red-team correction 2026-10-03:** an earlier version said that for (50, 0.05, 3, 3, w) the interval admits only
one multiple of 0.1, so the sum 4297 is reproduced exactly. That is wrong: the published cells (LP 430.2, gap 0.45)
give [429.695, 429.805], which contains both 429.7 and 429.8, so from published data the sum is 4297 or 4298; it is
pinned to 4297 only under the extra assumption that S1's mean LP equals ours, 430.15. See
`red_team/REDTEAM_2026-10-03.md` §2).

## Evidence
`work/A1_cf_pief_highs/kep_solve.py`, `run_group.sh`, raw results `work/A1_cf_pief_highs/runs/*.json`;
`reproduction/compare_published.py` -> `compare_published.out`; published cells in `work/A0_benchmark_data/lp_cells/`.

## Verification
* Definition-level checker `verification/check_solution.py` / `check_all.py` (own JSON parser): 84/84 returned
  solutions feasible with recomputed objective equal to the claimed one.
* Negative controls `verification/negative_controls.py`: 9/9 mutants rejected (objective+1, repeated vertex, reversed
  cycle, K too small, duplicated cycle, NDD in a cycle, L too small, chain without NDD, wrong weighting).
* Second exact computation `verification/independent_optimum_cpsat.py` (own DFS enumeration of all cycles and
  chains + OR-Tools CP-SAT set packing): 20/20 optima agree (groups 1-2; `verification/logs/cpsat_crosscheck_1.log`).
* CF-CYCLE vs PIEF-CYCLE (two formulations, same solver): 30/30 optima agree.
* Optimality certificates: for 42 of the 50 instances the exact rational LP dual bound (integer arithmetic,
  `lp_dual_bound`) floors to the primal value, so optimality is certified independently of the MIP solver; the other
  8 rely on HiGHS's (uncertified) branch-and-bound plus the CP-SAT agreement where available.
All checks were written and run by one agent (correlated evidence; §9.4).
* **Red team (2026-10-03, `red_team/replication/`, code written from the definitions without reusing this
  folder's code):**
  * own checker: 80 of 80 non-test A1 solutions are feasible, with objectives matching;
  * own exact bound (an integer dual on the cycle constraints plus a walk dynamic program for chains) certifies the
    same 42 of 50 optima, and its floor equals `lp_dual_bound_floor` on all 50;
  * SCIP with relative gap 0 (a different solver and a separately written model) agrees on the other 8 of 8, which
    remain uncertified solver claims;
  * 26 of 26 negative controls and boundary tests pass.

  Verdict: SURVIVES. The label is unchanged. One sub-claim was corrected (above).

## Novelty
Reproduction only. Novelty class (§10): stronger or certified verification of a known claim (LP-certified optima for
42 benchmark instances); not a new result.

## Caveats and open questions
Our PIEF-CHAIN LP is slightly tighter than S1's on group (200, 0.10, 3, 6, u) (our mean LP 115.814; S1's implied
~115.83), consistent with our distance-based variable reduction; this does not affect optima. The (50, 0.05, 3, 3, w)
LP mean 430.15 sits on the rounding boundary of the published 430.2 (float representation), not a discrepancy.

## Provenance
claude/jolly-faraday-7qhvlh, 2026-10-03. Reproduce: `bash work/A1_cf_pief_highs/run_group.sh 50 0.05 3 3 w pief 600`
then `python3 reproduction/compare_published.py` (instances from DOI 10.5525/gla.researchdata.1878 unzipped to
/tmp/kep/inst). Disclosure status: private.

## Promotion
Not promoted.
