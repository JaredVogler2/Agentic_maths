# F03 No progress on any of the 8 open CV/RG30 instances with CP-SAT decision tests (negative)

Opportunity: PS-L014 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
For each of the 8 open instances of F01, two CP-SAT feasibility tests (2 workers, 60 s each) — "is there a schedule
with makespan <= UB-lit - 1?" and "is there a schedule with makespan <= LB-lit?" — all 16 runs returned UNKNOWN. Only 13 are distinct decision problems: for cv108, RG30 Set 1 Pat42 and
Set 4 Pat22, LB = UB-1, so the two tests coincide. No
improved upper bound and no raised lower bound. Negative empirical observation at a tiny budget (16 CPU-min in total).

## Evidence
`work/A2_cpsat_decision/decide.py 60`, log `work/A2_cpsat_decision/decide_60s.log` (16 lines, all UNKNOWN);
`work/A2_cpsat_decision/runs/` is empty (no schedule found, so nothing for the checker).

## Verification
Nothing to certify (no claim of a bound). The log line count (16 = 8 instances x 2 tests) was checked. Red-team
replication with a different method (time-indexed CNF + CaDiCaL, 1 core): all 13 distinct problems UNKNOWN at 90 s,
and cv108 T = 46 UNKNOWN at 480 s (`work/RT_A1_sat/open_90s.log`, `cv108_T46_480s.log`; verified by the finalizer).

## Novelty
Novelty class (§10): not applicable (negative pilot). Consistent with Coelho & Vanhoucke 2026 §4.3.5: the survivors
resisted 20 h SAT runs and five other 20 h procedures.

## Caveats and open questions
A 60 s, 2-worker budget is about 1/1000 of what the owners spent per instance; this does not show the instances are
out of reach for a dedicated campaign, only that cheap generic CP does not crack them.

## Provenance
PS-L014 deep-dive agent, run claude/jolly-faraday-rc4neg, 2026-10-03. Reproduce: `cd work && python3 A2_cpsat_decision/decide.py 60`.
Disclosure status: private.

## Promotion
Not promoted.
