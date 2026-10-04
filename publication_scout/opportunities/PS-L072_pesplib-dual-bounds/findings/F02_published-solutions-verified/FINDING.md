# F02 Best published BL1-BL4 and R1L1 solutions verified; BL solution files omit zero-weight activities

Opportunity: PS-L072 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): O

## Claim
The six solution files BL1-6134104, BL1-6205768, BL2-6282830, BL3-6337431, BL4-5775151 (Ramos, Aug 2026) and
R1L1-29824049 (Ramos 02/08/2026), downloaded from timpasslib.aalto.fi on 2026-10-03, are feasible PESP timetables
with exactly the claimed weighted slack. The five BL files omit a subset of the zero-weight activities (BL1: 2,056 of 7,985 activities omitted, out of
3,855 zero-weight ones; BL2 1,881 of 7,485; BL3 2,256 of 9,308; BL4 3,715 of 13,499); every omitted activity has
weight 0 and span u-l = 58 (one forbidden residue), but not every such activity is omitted. With the official verifier
(`verification.cpp`), a missing activity defaults to duration 0, so it reports BL1-6134104 as infeasible (2,056
edge-bound and 2,119 cycle infeasibility lines) while printing the correct objective 6,134,104. Completing each
omitted activity with the unique feasible duration implied by the listed activities (which connect all 2,688 events)
gives a feasible timetable. Minor discrepancy: the page lists BL1 with 7,988 activities and R1L1 with 6,386; the
instance files contain 7,985 and 6,385.

Red-team corrections (2026-10-03c): "verified by two checkers" holds for the objective values; feasibility of the
five BL files is established only after completing omitted activities, which the official verifier does not do (it
flags all five BL files: BL2 1,881/1,927, BL3 2,256/2,297, BL4 3,715/3,715 edge/cycle lines). The folder stored
official-verifier output for 2 of 6 files; the red team re-ran it on all six (`red_team/rt_2026-10-03c/official_verifier_rerun.out`)
and an independent union-find checker confirmed feasibility after completion. The page/file activity-count mismatch
holds for all four BL instances (page 7,988/7,488/9,311/13,502 vs files 7,985/7,485/9,308/13,499) and R1L1.

## Evidence
`verification/check_solution.py` (run with `--complete-zero-weight`): "checked 7985 activities, 2688 events; feasible;
weighted slack = 6134104" and analogous lines for the other five files; `work/A0_official_verifier/*.summary.txt`
(official verifier: R1L1 "Timetable is feasible. Objective is 29824049"; BL1 objective 6134104 with infeasibility
lines). Data hashes: `data_manifest.sha256`.

## Verification
Two implementations with different algorithms: own BFS-potential checker (Python, integers) and the official
Kruskal/fundamental-cycle checker (C++). Negative controls: `verification/test_solution_checker.py` rejects 20/20
mutated R1L1 solutions (single-duration shifts, out-of-bound durations, a dropped line); `verification/check_solution.out`.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (the primal values are published; the
missing-activity convention is an observation about the files).

## Caveats and open questions
The completion convention is mine; whether the PESPlib maintainers intend omitted zero-weight activities to be
implied is not stated on the page. No effect on objective values.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-03. Reproduce: `python3 verification/check_solution.py data/BL1.txt
data/BL1-6134104.sol 6134104 --complete-zero-weight`. Private.

## Promotion
Not promoted.
