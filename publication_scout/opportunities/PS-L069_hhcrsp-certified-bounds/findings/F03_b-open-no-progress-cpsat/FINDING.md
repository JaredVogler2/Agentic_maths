# F03 No progress on the open 25-patient instances B6, B9, B10 with 2-worker CP-SAT (negative)

Opportunity: PS-L069 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P
(Updated 2026-10-03 by the finalizer with red-team replication I7.)

## Claim
Pre-registered attempt (before the runs): CP-SAT 9.15 (circuit model `work/A1_cpsat_compact/hhc_model.py`, 2 workers,
450 s each, default parameters, no warm start) on B6, B9, B10. Outcome (cost units):

| instance | our LB | our UB | best published LB (S1 Table 3) | best published UB (S1 Table 3) |
|---|---|---|---|---|
| B6 | 153.49 | 441.697 | 405.6 (CPLEX, Kummer et al.) | 440.9 (CP-SAT, S1) |
| B9 | 160.67 | 403.732 | 330.3 | 402.7 |
| B10 | 281.96 | 462.748 | 421.0 | 462.7 |

No LB improves on the literature (ours are 38-67 % of the published LBs); no UB beats the best known. The B6 UB 441.697
beats the IOLab repository file (464.622) but not S1's 440.9, which is not in the repository. Also B1 (closed, opt 428.1):
90 s gives LB 274.72.

## Evidence
`work/A1_cpsat_compact/results_Bopen_cpsat.jsonl`, `results_B_cpsat.jsonl`, solutions in `work/A1_cpsat_compact/sols/`
(all pass `verification/check_solution.py`: 33/33 services, exact costs 331273/750, 1211197/3000, 277649/600).

## Verification
UBs: exact rational checker. LBs: solver-reported only (uncertified). They are not claimed as results; the only claim is
that they are weaker than the published ones.

Published LBs: the red team re-parsed an independently downloaded copy of S1 (same sha256) and confirms that
405.6 / 330.3 / 421.0 and 440.9 / 402.7 / 462.7 are transcribed correctly.

Red-team replication with an independently written CP-SAT circuit model (`red_team/replication/rt_cpsat.py`, 2 workers,
blind) gives equally weak bounds:
- B1, 90 s: LB 249.2, UB 428.0967.
- B6, 450 s: LB 144.34, UB 440.928667 (exact 661393/1500).

This UB matches S1's printed 440.9 and is a rediscovery, not an improvement. It passes both checkers.

So the weak LB comes from naive circuit formulations at 2 workers, not from a bug in this model. S1's own CP-SAT reached
393.1 on B6 with 12 threads in 1 h. Correlated-verification caveat: both models were written by agents of the same model
family and use the same solver.

## Novelty
Novelty class (§10): rediscovery (the best UBs found equal or trail known values; negative pilot, nothing new).

## Caveats and open questions
Short runs, 2 workers, no tuning, no warm start, no symmetry breaking, no valid inequalities. The weak LB is the
formulation (big-M time propagation, max-tardiness term), consistent with S1's remark on scalability. A stronger route
would be branch-and-price with synchronisation branching or LBBD; not attempted.

## Provenance
claude/jolly-faraday-03q2px, 2026-10-03. Reproduce: `python3 work/A1_cpsat_compact/run_set.py /tmp/out.jsonl 450
InstanzCPLEX_HCSRP_25_6 InstanzCPLEX_HCSRP_25_9 InstanzCPLEX_HCSRP_25_10` (CP-SAT is nondeterministic across thread
timings; expect similar, not identical, numbers).

## Promotion
Not promoted.
