# Red team 2026-10-03c: PS-L072 (certified PESPlib dual bounds)

Independent red-team pass (brief §9.4, §11). Code written fresh, without importing project code: `red_team/rt_2026-10-03c/`
(`rt_verify.py` union-find solution checker and integer-scaled exact certificate checker; `rt_bruteforce.py` soundness test
with numpy brute force). Outputs: `sol_checks.out`, `cert_checks.out`, `official_verifier_rerun.out`, `bruteforce.out`,
`mutation_control.out`, `gaps.out`. Compute: about 15 CPU-minutes, 1 core.

## Verdicts

| # | claim | verdict | evidence |
|---|---|---|---|
| 1 | Page LB column is out of date compared with arXiv:2306.02746 Table 4 | SURVIVES_WITH_CORRECTIONS | Re-read `pesplib_text_20261003.txt` and `lm2306.txt` lines 1814-1884: BL1 3,668,148 vs 4,252,778, BL2 3,943,811 vs 4,299,517, BL3 3,571,976 vs 4,290,946, BL4 3,131,491 vs 3,923,974, R4L4v 32,296,041 vs 38,307,814 all match. Correction: the column is below the cited literature for 20 of 22 instances (all except R4L4 and R1L1v). The split-closure values are the best known bounds only for BL1-BL4 and R4L4v, not for all instances. The F01 gap range "about 30-36%" is wrong: it is 29.9% (R1L1) to 49.8% (R4L4) (`gaps.out`). |
| 2 | Six best published solutions match their claimed weighted slack exactly | SURVIVES_WITH_CORRECTIONS | A fresh union-find (offset) checker gives objectives 6,134,104 / 6,205,768 / 6,282,830 / 6,337,431 / 5,775,151 / 29,824,049, with no bound or cycle violations among the listed activities and every omitted activity completable. I recompiled `verification.cpp` and re-ran it on all six files: every objective matches, and only R1L1 is "feasible". Correction: "two checkers" holds for the objectives. For feasibility of the BL files it holds only after completing the omitted activities, which the official verifier does not do. The folder stored official output for 2 of 6 files only. |
| 3 | BL files omit zero-weight span-58 activities, and the official verifier flags BL1 infeasible (2,056 / 2,119 lines) | SURVIVES | Re-run: BL1 edge=2056, cycle=2119. Every omitted activity has w=0 and u-l=58 (BL1 2,056; BL2 1,881; BL3 2,256; BL4 3,715). Missing durations default to 0 through `map<int,int>` in `verification.cpp`. Also: the activity-count mismatch with the page affects all four BL instances (+3 each), not only BL1. |
| 4 | BL1 optimum >= 3,636,152, certified | SURVIVES | The independent exact checker (all-integer after scaling by the LCM of the float denominators) gives LB = 3,636,151.664..., ceil 3,636,152. I re-derived the validity proof in SPEC.md and found no gap: coefficients are nonnegative, w_a >= g_a - mu_a, and s <= cap. |
| 5 | BL2 >= 3,495,468, BL3 >= 3,131,082, BL4 >= 2,825,542, R1L1 >= 14,568,537 | SURVIVES | Same checker reproduces each ceiling exactly. It also reproduces BL1 60 s = 2,814,959 and the A3 flip certificate = 1,774,163. |
| 6 | Verifier sound on 60 brute-forced instances and rejects 5/5 mutants | SURVIVES | Not re-run. My own test is stronger: 1,939 random certificates (random simple closed walks, random flips, random y, 3-5 events, parallel arcs, spans 0..70), with 0 violations of LB <= brute-force OPT. Negative control: replacing r(60-r) by 60r gives 126/657 violations, so the test has detection power. |
| 7 | No certified bound exceeds any best literature bound | SURVIVES | Ratios recomputed: 85.5 / 81.3 / 73.0 / 72.0 / 69.7% of literature; 99.13 / 88.63 / 87.66 / 90.23 / 72.01% of the page. |

## Literature collision check
WebSearch, 2026-10-04. Found the Masing-Lindner-Ebert forward-cycle-basis paper (SN Oper. Res. Forum 2023; already cited
through Table 4) and the Bortoletto dissertation (FU Berlin 2024, defended July 2025, d-nb.info/1375313258). The
dissertation states that no PESPlib instance has been solved to optimality, and its new PESPlib results are primal only
(tropical neighbourhood search). I found no newer published dual bound. Refubium returned HTTP 429 again, so the
Masing-dissertation gap noted in F01 remains.

## Honesty of the folder
The labels are not above the evidence. F03 and F04 are labelled OBSERVED_PATTERN and are negative. F02 REPRODUCED_BASELINE
is justified for primal values, and level 2 is justified on that basis. The PARK decision is consistent with deep_dive §4-5
(comparative advantage 1 < 3) and with signal=false.

## Corrections applied
1. F01 FINDING.md: gap range changed from "30-36%" to "30-50%" with examples; added a note saying split-closure values are
   best only for BL1-BL4 and R4L4v and that the column is stale for 20 of 22 instances.
2. F02 FINDING.md: red-team corrections paragraph on the scope of "two checkers", the official re-run on all six files,
   and the activity counts.
3. opportunity.json: F01 and F02 summaries corrected to match.
4. README.md: gap range; F02 bullet wording.
5. deep_dive.md: gap range in the scoring table; A0 wording.
6. STATUS.md: wording of the 1 -> 2 level-history row (level unchanged).
