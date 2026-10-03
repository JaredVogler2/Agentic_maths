# F03 Pilot on the smallest open-candidate group (500 pairs, 50 NDDs, K = 4, L = 8, weighted): solver-claimed optimum on one instance, certified gaps only

Opportunity: PS-L060 · Date found: 2026-10-03 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P

## Claim
Group (|R| = 500, |N| = 0.10|R|, K = 4, L = 8, weighted) is the group with possibly-open instances where the best
single published method solved the most (9/10, F01), so at most one of its 10 instances is open; which one is not
public. Attack A2 (CF-CYCLE + PIEF-CHAIN; LP dive fixing columns with value >= 0.9; floating-point reduced-cost
variable fixing against the dive incumbent; HiGHS MIP warm-started, 1 thread, 900 s total):
* instance `..._0.10_500_0`: checker-verified solution of weight **24,000**; exact LP dual bound 24,025.58 so the
  optimum is certified to lie in **[24,000, 24,025]**; HiGHS reported the reduced MIP optimal at 24,000 in 569 s
  (solver claim, uncertified; also depends on float reduced costs);
* instance `..._0.10_500_1`: checker-verified solution of weight **26,576**; exact LP dual bound 26,802.05, so the
  certified interval is **[26,576, 26,802]**; time limit reached (HiGHS dual bound 26,802).
* baseline without the dive: plain HiGHS on instance 0 found only 6,260 after 200 s.
Neither instance is known to be one that S1 left unsolved; these are not closures of open instances.

## Evidence
`work/A2_open_group_attempt/dive_then_mip.py`, logs and result JSONs in `work/A2_open_group_attempt/runs/`.

## Verification
`verification/check_all.py` on all A2 solutions (3/3 feasible, objectives recomputed); negative controls on the
instance-0 solution (all mutants rejected). LP bounds re-derived exactly in integer arithmetic.
Red team (2026-10-03, `red_team/replication/rt_f03.out`):
* all 3 A2 solutions pass an independent checker (6,260; 24,000; 26,576);
* an independent exact bound (integer dual plus walk dynamic program) gives floors of 24,025 and 26,802, so both
  certified intervals are replicated;
* the HiGHS optimality claim for instance 0 was not re-tested.

Verdict: SURVIVES as `EXPERIMENTAL_SIGNAL`. The optimality claim
for instance 0 is not certified (no proof log from HiGHS; RCVF used float reduced costs). Single agent.

## Novelty
None claimed; a pilot measurement. Novelty class: not applicable (no result beyond bounds on instances whose status
in S1 is unknown).

## Caveats and open questions
Certifying instance 0 needs either an exact re-check of the reduced-cost fixing (straightforward with the exact
duals already computed) plus a verified branch-and-bound proof for the reduced MIP (e.g. exact SCIP with VIPR), or a
stronger bound. Instance 1 shows that even the easiest open-candidate group is not reliably solvable in 15 minutes
of one HiGHS core.

## Provenance
claude/jolly-faraday-7qhvlh, 2026-10-03. Reproduce: `python3 work/A2_open_group_attempt/dive_then_mip.py
/tmp/kep/inst/uk_2019_splitpra_bandxmatch_pra0_pdd_0.10_500_0.json 4 8 w --cycle cf --time 900 --out out.json`.
Disclosure status: private.

## Promotion
Not promoted.
