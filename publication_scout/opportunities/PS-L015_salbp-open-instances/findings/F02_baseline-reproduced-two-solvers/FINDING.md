# F02 Known Otto optima reproduced with two solvers and an independent checker

Opportunity: PS-L015 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
On 20 Otto SALBP-1 instances (12 n=20: the 4 listed open in the 2013 xlsx plus 8 drawn with seed 20261004; 8 n=100
drawn with the same RNG), a CP-SAT model (1 worker, 30 s) and the public BBR code (Sewell-Jacobson standard variant,
30 s) agree on all 16 instances both prove optimal; every reported optimum equals the xlsx optimum where the xlsx has
one; every assignment returned by either solver passes an independent checker written from the definition (20 + 20
assignments checked). 83/83 infeasible mutated assignments were rejected by the checker (negative controls).
Computationally certified only in the sense of solver proofs (no proof logs); feasibility is exactly checked.

## Evidence
`work/A1_checker_cpsat/pilot.out`, `pilot_results.json`; `work/A2_bbr_crosscheck/bbr_std_crosscheck.out`,
`bbr_std_crosscheck.json`. CP-SAT left 4 n=100 instances unproved in 30 s (100_430, 100_291, 100_297, 100_328); BBR
proved 100_430 = 53 and 100_328 = 14 and left 100_291 (52 found) and 100_297 (59 found) open at 30 s.

## Verification
Checker `work/A1_checker_cpsat/check_salbp1.py` shares no code with either solver (BBR is C, third-party; CP-SAT model
separate file). Side observation: the backtracking BBR variant (SALB-bt) prints its initial heuristic assignment, not
the improved one, when it improves (e.g. 100_461: claims 23, prints a valid 24-station assignment;
`bbr_bt_crosscheck.out`); its claimed values are therefore not backed by a printed certificate. Agent-only, correlated.

## Novelty
None: reproduction of known optima. Novelty class (§10): rediscovery (baseline).

## Caveats and open questions
Sample is small (20 instances). BBR solved to "verified_optimality = 1" is a solver claim without a proof log.

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Reproduce: `cd work && ./fetch_data.sh && cd A1_checker_cpsat && python3
run_pilot.py`, then build BBR from https://assembly-line-balancing.de/wp-content/uploads/2017/01/BBR-for-SALBP1.zip
(see `work/A2_bbr_crosscheck/BUILD.md`) and `cd ../A2_bbr_crosscheck && BBR_BIN=<path>/salb python3 run_bbr.py 30`.

## Promotion
Not promoted.
