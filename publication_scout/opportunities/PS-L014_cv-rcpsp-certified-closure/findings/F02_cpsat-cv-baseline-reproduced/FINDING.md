# F02 CP-SAT (2 workers, 30 s) reproduces known CV optima as upper bounds on 10/12 sampled instances; proves optimality on 3/12

Opportunity: PS-L014 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
On 12 CV instances sampled uniformly (Python `random.seed(20261003)`) from the 619 closed ones, OR-Tools CP-SAT
(interval + cumulative model, 2 workers, 30 s) found schedules whose makespan equals UB-lit on 10/12 (cv541: 68 vs 66;
cv532: 59 vs 58) and reported OPTIMAL on 3/12 (cv111 = 44 in 2.0 s, cv307 = 66 in 3.6 s, cv53 = 57 in 14.7 s), all equal
to LB-lit = UB-lit. On the other 9, the CP-SAT bound after 30 s was 12-30 units below the optimum. Empirical
observation; the optimality claims are uncertified solver claims (no proof log).

## Evidence
`work/A1_cpsat/solve.py`, `work/A1_cpsat/batch.py repro 30`, log `work/A1_cpsat/repro_30s.log`, schedules
`work/A1_cpsat/runs_repro/*.json`. Instances `work/data/x/CV/CV/*.rcp` (sha256 list of all 623 in
`work/data/CV_all_instances.sha256`).

## Verification
`verification/check_schedule.py` (standard library only, own parser, checks precedence and every (time, resource)
point from the definition): 12 schedule files checked, 0 FAIL (`work/A1_cpsat/check_repro.out`).
`verification/negative_controls.py`: 48 mutated schedules (4 per file) tested, 48 rejected
(`work/A1_cpsat/negctl_repro.out`). Second solver for one optimality claim: HiGHS time-indexed MIP on cv111
(`work/A3_highs_ti/highs_cv111.log`): T = 44 feasible in 106 s, T = 43 undecided after 240 s. Red-team second
solver (independent time-indexed CNF + CaDiCaL 1.9.5, `work/RT_A1_sat/sample_30s.log`): T = opt-1 UNSAT for cv111
(1.05 s), cv307 (2.25 s) and cv53 (3.78 s), so all 3 CP-SAT optimality claims now have two-solver agreement; they
remain uncertified (no DRAT/VeriPB log written; EXPERIMENTAL_SIGNAL-grade at most, and they only re-confirm known
values). The same SAT encoding proves 6/12 of the sample in <= 30 s per test (CP-SAT 3/12), so CP-SAT's weakness here
is a property of the solver setup, not of the instances. Red-team C++ checker (`work/RT_A2_checker/`) passes the 12
CP-SAT schedules and rejects 98/98 of their mutations. All checks agent-written: correlated evidence.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim — reproduction only, no new value.

## Caveats and open questions
2 workers disables most of CP-SAT's portfolio (LB-oriented workers), so its bounds are weak; this is a baseline of
our setup, not of CP-SAT at full strength.

## Provenance
PS-L014 deep-dive agent, run claude/jolly-faraday-rc4neg, 2026-10-03. Reproduce:
`python3 work/A1_cpsat/batch.py repro 30; python3 verification/check_schedule.py work/A1_cpsat/runs_repro/*.json` (from the opportunity folder).
Disclosure status: private.

## Promotion
Not promoted.
