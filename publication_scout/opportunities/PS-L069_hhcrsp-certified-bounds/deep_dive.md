# PS-L069 deep dive: HHCRSP (Mankowska et al. 2014 benchmark) certified bounds

Date: 2026-10-03 · Branch: claude/jolly-faraday-03q2px · One work block.

## 1. Frozen statement
Problem (Montemanni, Ceschia, Schaerf, EJCO 13 (2025) 100101, Sec. 3, full text; consistent with the IOLab validator):
patients P = P1 ∪ P2 (one or two services), caregivers C with skills a_ks, depot 0, travel times tau_ij (Euclidean,
3 decimals in the data), service durations sigma_is, time windows [e_i, l_i] for the *start* of service ("If a caregiver
arrives at patient i before time e_i, he/she has to wait ... Late arrivals ... are allowed ... but a penalty, proportional
to the delay itself, is incurred"). Double-service patients: two distinct caregivers; "the second service operation must
start at a time within the interval [t + delta_i^min, t + delta_i^max]"; delta_min = delta_max = 0 means simultaneous.
Objective: "weighted sum of three components" - total distance, total tardiness, maximum tardiness - with
"lambda1 = lambda2 = lambda3 = 1/3" (Sec. 5.1) for the Mankowska dataset. Tardiness is counted per service (validator
`solution.py` line 203; confirmed by exact agreement on 70 solutions, F02).
Question: which of the 70 instances (sets A-G: 10, 25, 50, 75, 100, 200, 300 patients) lack a proven optimum, and can we
close any with a certified bound?
Ambiguities: (i) the Mankowska original (not opened) - we rely on S1 + validator; (ii) whether the global-ordering
restriction of Mankowska/SA solution spaces matters: S1 Sec. 5.4 shows it does (B6: 440.9 vs 464.6) - exact models must
not impose it (ours do not).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Mankowska et al. HCMS 2014 not opened; definition via S1 Sec. 3 (full text) | benchmark of 70 instances, weights 1/3 |
| strongest current work | partly | S1 EJCO 2025 (full text, Tables 3-4); S4 Reula et al. EJOR 2025 (**abstract only**, all full-text routes blocked) | S1: B6, B9, B10 and all of C-G open; S4 claims more optima, unknown which |
| papers citing the strongest work | yes | Semantic Scholar: 9 citations of S1, 3 of S4 (metadata, 2026-10-03) | none by title reports new exact Mankowska results; S2 (unified ITOR) explicitly does not |
| exact equations / distinctive numbers searched | yes | "B6/B9/B10" + Mankowska + optimal (WebSearch) | nothing |
| equivalent formulations / older terminology | partly | "VRPTW with synchronization and precedence", Kummer BRKGA (via S1) | Kummer CPLEX 2 h LBs are the MILP column of S1 |
| recent preprints (last 24 months) | yes | arXiv:2407.06215 (nested B&P, robust variant, snippet), arXiv:2406.19288 (task splitting, snippet) | different variants; no Mankowska closures seen |
| theses / dissertations | partly | Kummer PhD 2021 (UFRGS) cited in S1, not opened; Reula PhD 2021 is on arc routing (snippet) | - |
| code and data repositories | yes | iolab-uniud/hhcrsp (cloned, MIT), hhcrsp-toolbox, afkummer/hhcrsp-dataset-2021 | instances + BKS; no LB/optimality table |
| author pages / errata | no | - | - |
| negative results that could rule out the idea | yes | S1 Sec. 5.1: CP-SAT model "suffers from scalability issues", no feasible solution for F/G in 1 h | large-set closure out of reach |
| source that poses the question verbatim | yes | S3 (ITOR 2026): "We always find the same value for the remaining three, but whether it is optimal is unknown." | B6, B9, B10 |
| competition | yes | Uniud/Unimore group (S1, S2, S3: 2024-2026), Southampton/Valencia (S4, 2025); red team added VU Amsterdam (S11, arXiv 2026, exact B&P-type code for this problem class) and PolyU (S12); active | crowded with exact-method groups having more compute |
| "assume it is already solved" | partly | S1 and S2 read; S4 is the most likely place and is unread | **blocking** |

Openness label: `OPENNESS_UNCONFIRMED` (B6/B9/B10 open as of S1/S3; S4 unread).

Key quoted rows (S1 Table 3; columns MILP LB | ... | MN-SA UB | CP-SAT LB | CP-SAT UB):
B6 405.6 | ... | 464.6 | 393.1 | 440.9; B9 330.3 | ... | 402.7 | 319.3 | 402.7; B10 421.0 | ... | 462.7 | 414.2 | 462.7.
Large sets: C average LB 429.2 vs UB 611.4; E average CP-SAT LB 493.6 vs MN-SA UB 796.8; G average 671.7 vs 1546.7.

## 3. Feasibility pilot
* `verification/check_solution.py`: exact rational checker (stdlib). All 70 IOLab BKS feasible and equal to published
  MN-SA values (F02). `verification/mutation_test.py`: 138 mutants of 20 A/B solutions, 138 rejected (158/158 after the finalizer added a duplicate-caregiver class and check, red team I5). Exactness refers to the IOLab 3-decimal instance version (F04).
* `work/A1_cpsat_compact/hhc_model.py`: integer-scaled (x1000, exactness checked) CP-SAT circuit model and big-M MILP
  (HiGHS/SCIP). Set A: 10/10 optimal with three solvers agreeing, = BKS (F02). B1 90 s: UB = BKS, LB 274.7 (gap 36 %).
* Open-instance attempt (pre-registered: 450 s CP-SAT 2 workers each on B6, B9, B10; F03): LBs 153.5 / 160.7 / 282.0
  vs published 405.6 / 330.3 / 421.0; UBs 441.70 / 403.73 / 462.75 vs best known 440.9 / 402.7 / 462.7. No progress.
  All solutions pass the exact checker; the official IOLab validator also accepts the 10 set-A solutions with equal cost.
Total compute: about 0.9 CPU-hour (3 x 450 s x 2 workers + set A/B1 runs + checkers).

## 4. Scores (0-5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | Only 3 small instances open as of S1/S3, and S4 (unread) explicitly claims more optima; large sets open with gaps 14.0-61.6 % (C8 14.0 %, C4 15.6 %; corrected after red team I1). |
| Significance | 1 | Closing B6/B9/B10 of a 2014 benchmark is a table entry; S3 poses it only in passing. |
| Agent comparative advantage | 1 | S1 used 12 threads x 1 h, Kummer 2 h CPLEX; our 2-worker CP-SAT gets LB 274.7 on the *easy* B1 in 90 s (literature proves 428.1). |
| Verification strength | 3 | UBs: exact checker + validator; LBs: no proof-logging route for CP-SAT/MILP here (VIPR needs exact SCIP, not installed). |
| Compute feasibility | 1 | See pilot; large sets need a new method, not more minutes. |
| Data accessibility | 5 | MIT instances and BKS on GitHub. |
| Time to first falsifiable result | 4 | Hours (done today). |
| Path to minimum publishable unit | 1 | A stronger formulation (B&P with synchronisation) would be the MPU; that is a multi-week research project with established competitors. |
| Prior-art saturation (5 = low risk) | 1 | Three active groups 2024-2026, S4 unread. |
| Venue fit | 2 | EJOR/C&OR need a methodological contribution, not closures of 3 instances. |
| Reproducibility | 5 | One command (`verification/verify_all.sh`). |
| Human-expert dependency | 4 | None beyond obtaining S4. |

Lead class (§5.1): open benchmark instances (pattern 5). Gates for track P: comparative advantage 1 < 3 -> **fails**.
EV per run: P(correct and novel) ~ 0.05 (S4 may already close B6/B9/B10; we cannot prove them at our compute) x value
low -> very low.

## 5. Decision
Gates: safety PASS (synthetic data, no patients); data ethics PASS; IP none; licences MIT (data), CC BY (S2).
High-ceiling test: fails (significance 1).

**Decision: PARK.** Track-P gate fails (comparative advantage 1). Not KILL only because the blocking fact - S4's per-instance table - is unread, and a stronger
formulation could reopen it).

Pre-registered kill criteria (2026-10-03):
* K1: S4 (or any 2025-2026 source) lists B6, B9 and B10 as proven optimal -> KILL (nothing small left).
* K2: if B6/B9/B10 are still open after S4, a 4 CPU-hour budget (2 workers) of CP-SAT/MILP with the best available
  formulation does not raise any of their LBs above the best published LB -> KILL.
* K3: no formulation idea that strengthens the LP/LB on set B by >= 10 % relative to S1's CP-SAT LB within one work block -> KILL.
K2 status after this block: 0.75 of 4 CPU-hours used, no LB improvement, LBs at 38-67 % of published ones; the remaining
budget is not worth spending with this formulation (an A2 formulation change is needed first, K3).
Reopen trigger: owner obtains the S4 PDF (institutional access) or asks for a track-O release of the exact checker +
verified BKS table.

## 6. Red team and final decision (finalizer, 2026-10-03)
Red-team verdict: SURVIVES_WITH_CORRECTIONS (`red_team/RED_TEAM_2026-10-03.md`). Every valid correction has been
applied:
- **I1.** The C-G gaps are 14.0-61.6 %, not 35-60 % (F01, §4).
- **I2.** S3 comes from the same group as S1 and is not independent (F01, SOURCES).
- **I3.** S4 is still unread, so the label stays `OPENNESS_UNCONFIRMED`.
- **I4.** "Exact" refers to the IOLab 3-decimal instance version. Recorded as F04, and F02 is reworded.
- **I5.** The checker now rejects duplicate-caregiver routes and inconsistent `departure_time`. Mutation results:
  158/158 rejected; adversarial cases: 14/14 correct.
- **I6.** The horizon argument in `hhc_model.py` was replaced with "start <= max l + 3*UB <= H" (70/70 instances).
- **I7.** F03 is upheld by an independent CP-SAT model.
- **I8.** F02's novelty class is now "rediscovery".
- **I9.** Missed prior art S11-S16 has been added. It contains no collision, and it strengthens the case for KILL.

No finding was falsified.

**Final decision: PARK, with zero further agent compute** until the owner reads S4.
- Ladder: level 0. Level 1 (openness verified, dated) is not reached, so the reproduced baseline (F02) cannot lift the
  card to level 2 (no skipped levels).
- Status: parked. Portfolio role: none.
- After S4 is read: if it closes B6, B9 and B10, KILL by K1. Otherwise, KILL by K3 unless the owner explicitly asks for
  an A2 (branch-and-price) implementation. Four exact-method groups are active, and S11 already implements A2 for this
  problem class.
- C4 and C8 (gaps 14-16 %) are the only large-set instances worth a look, and only after S4 is read.
