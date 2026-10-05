# F03 SCIP-reported optima equal Chen-Hall's formula (29) for all 34 graphs on 5 vertices and all 156 graphs on 6 vertices

Opportunity: PS-L018 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
For every graph on n = 5 (34 graphs, 50 jobs) and n = 6 (156 graphs, 72 jobs) vertices in the networkx atlas, we built
the instance of arXiv:2609.28751v1 Sec. 3.1 and solved it with SCIP 0-gap on the time-indexed grid MIP.
- **Optima.** SCIP reports "optimal" with a schedule whose exactly re-evaluated cost equals
  K - (P/2) max_x sum Delta|x_a - x_b| from (29). This holds for 190/190 graphs.
- **Threshold.** The threshold equivalence (31) holds for all 170 + 1170 = 1340 (graph, kappa) pairs, if the SCIP
  optimum is taken as OPT.
- **Certified parts.** Two things here are exact:
  - the schedule's cost, since it is feasible and evaluated exactly, so OPT <= formula;
  - the LP-dual lower bound, which is below the formula in every case.
- **Uncertified part.** Optimality, i.e. OPT >= formula, is **solver-reported (floating point), not certified**.
- **Size of the LP gap.** The exact LP-dual bound alone is far from the formula: up to 64.5 x P/2 at n = 5, and at least
  7.6e7 absolute at n = 6. It therefore does not certify optimality.

## Evidence
- Data: `work/A1_reduction_audit/results/table_graphs_n5_scip.jsonl`, `table_graphs_n6_scip.jsonl` and `SUMMARY.txt`.
- Per-graph SCIP time is at most 6.9 s.

## Verification
- Every SCIP schedule is re-evaluated by the exact definition-level cost function.
- The structural checks and the canonical identity (29) for every x pass on all 190 graphs.
- A duplicate run of atlas indices 100-155 for n = 6 gave identical verdicts.
- At n <= 4, SCIP agrees with the certified DP on 69/69 instances (F02). That is the only evidence that SCIP's optimality
  claims are reliable on this family.
- Caveat: everything was written by one agent, and the construction code is shared with F02.

## Novelty
Novelty class (§10): stronger verification (solver-reported) of a preprint claim. Not a new result.

## Caveats and open questions
- The exact certification of n = 5 and 6 is open. Options: exact SCIP with VIPR certificates, or a stronger exact DP. The
  plain DP runs out of memory at n = 5 (`results/dp_n5_path_ubclaimed.txt`).

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce with `python3 run_table.py 5 scip` (about 1 min) and
`python3 run_table.py 6 scip` (about 15 min) in `work/A1_reduction_audit`.

## Promotion
Not promoted.

## Red-team update (integrated 2026-10-04 by salvage run claude/jolly-faraday-yp0iq0)
Second solver: HiGHS (time-indexed MIP, solver-reported) agrees with (29) for 34/34 graphs on 5 vertices and on an n = 6
sample (`red_team/replication/results/highs_n5.jsonl`, `highs_n6_sample.jsonl`). Label unchanged (solver-reported).
