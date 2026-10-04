# F03 The only public per-instance Otto table (2013 xlsx) is stale

Opportunity: PS-L015 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
The "Details of the ... data set" xlsx files in SALBP_benchmark.zip (assembly-line-balancing.de, files dated
2017-01-03, sha256 of zip 379a419f...17cd) list per-instance SALOME (20-100 s) bounds and flag LB < UB for 4/525 n=20,
846/5250 n=50(+permuted), 170/525 n=100 and 339/525 n=1000 instances. These are not current open lists: the four n=20
instances flagged open (instance_n=20_97, _102, _253, _467; xlsx intervals [13,15], [11,13], [11,13], [12,14]) are
solved to optimality in < 0.5 s each by both CP-SAT and BBR, with optima 15, 13, 13, 14 (the xlsx upper bounds), and
published counts (S1 Table 3) report all 525 n=20 and all 5250 n=50 instances solved. Computationally certified
(two solvers; assignments checked independently); the lower-bound side relies on solver proofs.

## Evidence
`work/A1_checker_cpsat/pilot.out` rows 1-4; `work/A2_bbr_crosscheck/bbr_std_crosscheck.out` rows 1-4; counts by
`python3 work/A1_checker_cpsat/count_xlsx_open.py`.

## Verification
Two solvers agree; independent checker on both assignments. Agent-only.

## Novelty
Novelty class (§10): literature identification (the site's table is outdated, consistent with S1). Not a result.

## Caveats and open questions
Anyone using the site's xlsx as an "open list" would overcount drastically.

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Reproduce: `cd work/A1_checker_cpsat && python3 count_xlsx_open.py`.

## Promotion
Not promoted.
