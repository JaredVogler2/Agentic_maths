# F02 Woeginger's lower-bound family W(m) reproduced exactly for m = 2..7 (and 4/3 at m = 3, 4)

Opportunity: PS-L005 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For W(m) (m machines; jobs J_1..J_m with p_jj = m − 1 and zeros elsewhere; J_{m+1} with all operations 1):
β* = m and C* = ⌈m/2⌉ + m − 1 for m = 2, 3, 4, 5, 6, 7, i.e. ratios 1, 4/3, 5/4, 7/5, 4/3, 10/7, as stated in
Woeginger 2018 p. 4:8–4:9. W(3) with an added empty machine is an O4 instance with C*/β* = 4/3.
Status: computationally certified (two exact oracles + checker) for these 7 instances.

## Evidence
`work/A0_tools/reproduce.py` → `reproduce_output.txt`, `reproduce_results.json`. Command:
`cd work/A0_tools && python3 reproduce.py`.

## Verification
* Oracle 1 (CP-SAT 9.15, single worker): OPTIMAL at C*, INFEASIBLE with makespan ≤ C* − 1.
* Oracle 2 (`dfs_oracle.py`, pure Python, complete semi-active schedule enumeration): feasible at C*, infeasible at
  C* − 1 (m ≤ 6; m = 7 skipped).
* Checker (`checker.py`, definition level, independent code): the CP-SAT schedule is feasible with makespan C*;
  β* recomputed from data. Negative controls: 71/71 mutated schedules rejected (`negative_controls.py`).
* Correlated-verification caveat: all code written by one agent in one session.

## Novelty
Novelty class: reproduction of a published claim (no new result).

## Caveats and open questions
None for these instances. The infeasibility at C* − 1 relies on the integrality argument (an integer instance has
an optimal schedule with integer start times: semi-active schedules have start times that are sums of processing
times), which both oracles use implicitly.

## Provenance
Agent run 2026-10-04, branch claude/jolly-faraday-7vsbpx.

## Promotion
Not promoted.
