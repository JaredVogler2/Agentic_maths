# PS-L014 deep dive: certified closure of the CV RCPSP dataset (and RG30)

Date: 2026-10-03 · Run: claude/jolly-faraday-rc4neg · Author: deep-dive agent (Claude)

## 1. Frozen statement
RCPSP (single-mode, renewable resources, finish-start precedence, integer durations, minimise makespan) on the OR&S
CV dataset (Coelho & Vanhoucke 2020; 623 instances, 20-30 non-dummy activities, 1-4 resources) and RG30
(Vanhoucke et al. 2008; 1,800 instances, 30 activities). Dataset info file (RCPLIB.zip, CV/info_CV.rtf, July 2022):
"the CV dataset consist of 623 HARD PROJECT INSTANCES. This is a call to researchers to try to solve these instances to
optimality!" An instance is *open* when the best published lower bound (LB-lit) is below the best published upper
bound (UB-lit) in the OR&S best-known workbook. A *result* would be: (a) a schedule with makespan < UB-lit (checkable
by anyone), (b) a proof that no schedule of makespan LB-lit exists (needs a certificate), or (c) certificates
(proof logs) for already-claimed optima, which no published source provides.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Coelho & Vanhoucke 2020 C&OR 121:104976 (abstract + dataset info file; full text paywalled), 2026-10-03 | defines CV as instances unsolvable by 2020 B&B codes |
| strongest current work | yes | Coelho & Vanhoucke 2026 C&OR 186:107308 (CC BY, full text, Tables 5, 18, §4), 2026-10-03 | CV: 22 open (Aug 2024) -> 18 closed by SAT (up to 20 h) -> **4 open**, AG 2.2. RG30: 116 -> **4 open**, AG 1.5. All 13,413 instances: 1,142 -> 852 open (S1 figure; dated, see §2 note). No proof logging. |
| papers citing the strongest work | partly | OpenAlex record W4415355121 (metadata); arXiv API 2025-2026 RCPSP titles; Google-style web search | no citing work found that attacks CV/RG30 (paper only 1 year old) |
| exact equations / distinctive numbers | yes | OR&S workbook v6 (Feb 2025) parsed: LB-lit/UB-lit for CV and RG30 | exactly 4 CV and 4 RG30 instances with LB<UB; identical counts to S1 Table 18 |
| equivalent formulations / older terminology | partly | "Patterson format", "destructive lower bounds", "forbidden sets", MILP time-indexed/continuous-time (PMS 2026 Klein et al.) | MILP (Gurobi 60 s) proves optimality for at most 42/623 CV (PMS 2026 abstract, Table 1) |
| recent preprints (24 months) | yes | arXiv API: RCPSP 2025-2026 (8 titles); OptalCP FDS (arXiv:2508.20056, full text) | OptalCP improves LBs of 226/393 open PSPLIB instances in 900 s; no CV/RG30. Nothing targets CV/RG30 closure |
| theses / dissertations | partly | red team: McIlree 2026 PhD thesis, Glasgow (grep of full text) | VeriPB cumulative proof logging listed as future work; no thesis attacking CV/RG30 found (not exhaustive) |
| code and data repositories | partly | OR&S RCPLIB.zip + workbook downloaded; GitHub RCPLIB repo BLOCKED (session policy 403); SolutionsUpdate portal: www. host fails DNS, but http://solutionsupdate.ugent.be (bare host) returns HTTP 200 (red team, re-checked by finalizer 2026-10-03) | instance files and BKS obtained from ugent.be directly; portal RCPSP table (2026-10-03): CV 4 open, RG30 4 open |
| author pages / errata | yes | OR&S rcpsp page, sat_research page, data page (full HTML) | workbook change log: last BKS update Feb 2025 (RG300 UBs) |
| negative results | yes | S1 §4.3.5: remaining instances run 20 h by five other procedures without any new bound | strong negative evidence on attackability |
| source that poses the question verbatim | yes | info_CV.rtf: "This is a call to researchers to try to solve these instances to optimality!" | posed by dataset owners (2020/2022) |
| competition (last 12 months) | yes | S1 (owners, Oct 2025), OptalCP/Heinz-Vilim-Hanzalek (Aug 2025, PSPLIB), Klein et al. PMS 2026 (CV with MILP), Pumpkin proof logging (TU Delft, CP 2024, full text via red team); OR&S portal results list (owner uploads through 2026-09, incl. RG300_4C 2026-03); Hexaly blog 2024-08-12 (RG300 improvements on 165/480; snippet-level) | high: the owners closed 18 of the last 22 CV instances and keep uploading best-known files (last 2026-09); CP and commercial solver groups are active on RCPSP bounds |
| "assume it is already solved" | yes | S1 read in full for its tables; workbook read in full | the scout's question ("how many CV still open?") is answered in print: 4 (literature identification, F01) |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for the 4 CV + 4 RG30 instances. Three sources agree: S1 Table 18,
workbook v6, and the live SolutionsUpdate portal (http://solutionsupdate.ugent.be/rcpsp, accessed 2026-10-03: CV 4 open
/ AG 2.2, RG30 4 open / AG 1.5; no CV or RG30 upload after CV24c, 2024-11). The earlier "portal unreachable" caveat is
withdrawn (only the www. host failed).

Dated aggregate counts (not needed for the decision): S1 gives 852 open over 13,413 instances (RG300 348, J120 274);
workbook v6 (Feb 2025) gives 849 over the same 8 sets (RG300 347); the portal on 2026-10-03 gives RG300 336 (after the
RG300_4C upload, 2026-03) and J120 272 (red-team extracts `work/RT_data/portal_*_20261003.txt`).
The scout's broader framing ("CV largely open") is stale: it is a literature identification.

## 3. Feasibility pilot
Code: `work/A1_cpsat/` (CP-SAT interval/cumulative model, 2 workers), `work/A2_cpsat_decision/` (decision tests),
`work/A3_highs_ti/` (HiGHS time-indexed MIP), independent checker `verification/check_schedule.py` +
`verification/negative_controls.py`. Total compute about 0.9 CPU-hour.
* A1 reproduction (12 closed CV instances sampled with seed 20261003, 30 s each): UB-lit matched on 10/12 (cv541 68 vs
  66, cv532 59 vs 58); optimality proved by CP-SAT on 3/12 (cv111 44, cv307 66, cv53 57); final CP-SAT bounds on the
  other 9 were 12-30 units below the optimum. All 12 schedules pass the independent checker; 48/48 mutated schedules
  rejected.
* A2 decision tests on all 8 open instances (makespan <= UB-1 and makespan <= LB, 60 s each, 16 runs = 13 distinct problems): all UNKNOWN.
  No improved UB, no raised LB.
* A3 HiGHS pulse time-indexed MIP (2 threads) on cv111 as a second solver: T = 44 feasible (Optimal status, 106 s);
  T = 43 (CP-SAT claims infeasible) undecided at the 240 s limit. At deep-dive time the CP-SAT optimality claims were single-solver (the red team's CaDiCaL later agreed, below),
  uncertified (EXPERIMENTAL_SIGNAL-grade, and they only re-confirm known values).
* Red team (independent re-implementation, `work/RT_A1_sat/`): time-indexed order-encoding CNF + CaDiCaL 1.9.5, 1
  core; encoder agreed with brute force on 40/40 tiny instances. On the same 12-instance sample: UB-lit found on 11/12,
  optimum proved (T = opt-1 UNSAT) on 6/12 (cv29, cv111, cv297, cv307, cv400, cv53) in <= 30 s per test; this
  includes all 3 CP-SAT optimality claims (second-solver agreement, still uncertified: no DRAT log written). On the
  open 8: 13 distinct decision problems at 90 s (for cv108, RG30 S1 Pat42 and S4 Pat22 LB = UB-1, so the 16 CP-SAT
  runs contain 13 distinct questions) and cv108 T=46 at 480 s: all UNKNOWN. Red-team C++ checker agrees with ours on
  all 194 mutated schedules. Verified by the finalizer from the raw logs.
Conclusion: on 2 cores a generic CP solver is several orders of magnitude short of what closed the last instances
(SAT, 20 h per instance, plus five 20 h procedures that failed on the 8 survivors).

## 4. Scores (0-5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 1 | Only 8 CV/RG30 instances remain open (S1 Table 18; workbook v6), each survived 20 h SAT and five other 20 h procedures. |
| Significance if correct | 1 | Closing a handful of benchmark entries is "an extra table entry" (§8.2 scale 1); the owners' table is maintained but not a community record table of DS1/MIPLIB stature; certifying already-closed optima is at most 2. |
| Comparative advantage | 1 | Neither CP-SAT (2 workers) nor SAT/CaDiCaL (1 core) moves any of the 8 open instances; certified re-closure of the closed ones is routine with public tools (Pumpkin; SAT + DRAT), so the agent brings nothing others lack. |
| Verification strength | 4 | UBs are trivially checkable (independent checker + negative controls written); LBs would need DRAT/VeriPB logs, which are feasible for SAT encodings of 30-activity instances. |
| Compute feasibility | 1 | Remaining instances needed >20 h per instance with specialised SAT encodings on the owners' hardware and still did not close. |
| Data accessibility | 5 | Instances and BKS workbook downloadable from ugent.be (GitHub mirror blocked in this session only). |
| Time to first falsifiable result | 4 | Decision tests give a yes/no in minutes; all came back UNKNOWN today. |
| Path to MPU | 1 | A certified re-closure of CV/RG30 or 1-2 closed instances is a short data note at best; no named venue issue. |
| Prior-art saturation (5 = low risk) | 2 | The dataset owners published the closing campaign 12 months ago and keep a live portal; OptalCP/LCG groups active. |
| Venue fit | 2 | C&OR / J. Scheduling short note only if many instances close or a method is new. |
| Reproducibility | 5 | Public instances, deterministic checker, one-command scripts. |
| Human-expert dependency (5 = low) | 4 | Benchmark results need no expert to verify; venue/novelty framing would. |

Lead class (§5.1): benchmark frontier / certified computation. Track-P gates: comparative advantage 1 < 3: FAILS.
EV per run: P(correct and novel) low (~0.05 for closing any of the 8 within a few runs on 4 CPUs) × value 1 ×
P(terminal) moderate / several runs => among the lowest in the pool.

## 5. Decision
Gates: safety pass; data ethics n/a; IP/employment pass; licenses: instances are public research data (no license
stated; redistribution not needed, we reference URLs and hashes); S1 is CC BY.

High-ceiling test: no (significance 1).

**KILL** for track P (confirmed after red team, verdict SURVIVES_WITH_CORRECTIONS, `red_team/RED_TEAM_2026-10-03.md`;
card label RETIRE_OR_REFRAME, ladder level 2). The kill rests on K1, K2 and the comparative-advantage gate; K3 is
triggered for CP-SAT only and is not used as evidence about larger sets (SAT/CaDiCaL proves 6/12). Reason: the scout's open question is answered in print (S1, Table 18: 4 CV and 4 RG30 instances
remain open, LB/UB listed in the OR&S workbook v6), the survivors resisted 20 h SAT runs and five other 20 h procedures,
neither our 2-core CP-SAT pilot nor the red team's SAT/CaDiCaL runs made progress on any of them, and the remaining "certified re-closure" angle has
significance <= 2 and no comparative advantage (public proof-logging CP solver exists). A well-founded negative.
Reopen only under the kill-criteria exceptions in STATUS.md (e.g., a cheap proof-logged SAT pipeline becomes available
in-repo for another lead and can be pointed at CV for free, or the owner asks for a track-O certified-closure release).

Verification caveat: all searches, checkers, negative controls and the red team were agent-written (correlated
evidence, not independent human verification).
