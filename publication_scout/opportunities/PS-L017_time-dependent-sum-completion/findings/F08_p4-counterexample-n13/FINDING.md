# F08 Certified counterexample to the program's own Conjecture P4 at n = 13

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Instance A (14 jobs, n = 13 positions after J_0): a_0 = 5; a-values {1 + j/10^4 : j = 1..8} and {4 + j/100 : j = 1..5}.
Exactly two schedules are optimal (a mirror pair):
(5; 4.03, 4.02, 4.01, 1.0001, ..., 1.0008, 4.04, 4.05) and its mirror. Optimum
F = 108266504135407944847333985704279567969139/39062500000000000000000000000000000000 (about 2771.62250587); the best
schedule with c_1, c_2 at the two ends has F about 2771.64968849 (relative gap -9.81e-6). Hence Conjecture P4 (F06) is
false. Computationally certified, exact rational arithmetic. Two further violating instances at n = 14 (B, C) are
certified over all V-shapes plus a Pareto DP only. No counterexample was found for n <= 12 (structured exact scans and
float hill-climbing; not exhaustive).

## Evidence
`red_team/replication/rt_p4_certificate.mjs` (JS BigInt: all 4,096 V-shapes; count-safe Pareto DP; subset DP over all
orders with every coefficient allowed first, so Properties 1 and 3 are not assumed) → `rt_p4_certificate_output.txt`;
`red_team/replication/p4_crosscheck.py` (Python Fraction, recurrence objective) → `p4_crosscheck_output.txt`. Negative
controls: S1 Example 1 and a mutant of A report "P4 holds".

## Verification
Two implementations by the q88f9i red-team agent (JS BigInt, Python Fraction), plus the all-orders DP. The salvage run
claude/jolly-faraday-yp0iq0 re-ran both on 2026-10-04 (about 81 s and 0.4 s wall-clock): output identical to the stored
files apart from timing fields; 4,096 V-shapes checked per instance in each script, 5 instances in the JS script
(A, B, C, two negative controls). Correlated-verification caveat: every check is by agents of one model family; the
discovery agent's own C enumerator was not run on instance A.

## Novelty
P4 was the discovery agent's own conjecture (F06), not a published one, so this refutes nothing in print. Novelty
class (§10): new result (internal negative result; minor; recorded so the conjecture is not re-proposed).

## Caveats and open questions
Smallest counterexample size unknown (between 13 and the unexplored region n <= 12). Finding produced by the red team
of a run that died before integrating it; integrated by the salvage run without new research.

## Provenance
Red team of claude/jolly-faraday-q88f9i, 2026-10-04; integrated by claude/jolly-faraday-yp0iq0 (salvage). Reproduce:
`cd red_team/replication && node rt_p4_certificate.mjs && python3 p4_crosscheck.py`. Disclosure: private.

## Promotion
Not promoted.
