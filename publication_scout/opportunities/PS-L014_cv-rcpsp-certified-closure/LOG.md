# PS-L014 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (claude/jolly-faraday-rc4neg)
- Did: created folder; novelty/competition gate (read Coelho & Vanhoucke 2026 C&OR 186:107308 in full via Ghent
  biblio, CC BY; parsed OR&S workbook v6; OptalCP 2025 preprint; PMS 2026 abstracts; arXiv API 2025-2026); downloaded
  RCPLIB.zip from ugent.be (GitHub mirror blocked by session policy; SolutionsUpdate portal DNS failure); wrote
  CP-SAT model, independent schedule checker and negative controls, HiGHS time-indexed second solver.
- Found: only 4 CV and 4 RG30 instances are open (F01; lead record stale). CP-SAT 2w/30 s: UB-lit on 10/12 sampled
  closed CV, OPTIMAL on 3/12 (F02; 12/12 schedules PASS, 48/48 mutations rejected). 16 decision tests on the open 8:
  all UNKNOWN (F03). HiGHS time-indexed MIP on cv111: T=44 feasible (106 s), T=43 undecided in 240 s (no
  second-solver confirmation of CP-SAT's optimality claim). Compute about 0.95 CPU-hour (A1 12, A2 32, A3 12 CPU-min).
- Decision: KILL (K1-K3 triggered).
- Commits / CI: none by this agent (orchestrator commits).
- Next: none.

## 2026-10-03 (claude/jolly-faraday-rc4neg) — finalizer after red team
- Did: read `red_team/RED_TEAM_2026-10-03.md` (verdict SURVIVES_WITH_CORRECTIONS) and verified each issue against raw
  files: `work/RT_A1_sat/sample_30s.log` (6/12 UNSAT at opt-1: cv29, cv111, cv297, cv307, cv400, cv53; UB-lit found
  11/12), `open_90s.log` (13 lines, all UNKNOWN), `cv108_T46_480s.log` (UNKNOWN), portal extracts in `work/RT_data/`,
  and re-fetched http://solutionsupdate.ugent.be/rcpsp myself (HTTP 200; CV 4 open, RG30 4 open). No new compute
  beyond one HTTP fetch.
- Applied (both major issues accepted): K3 restated as triggered for CP-SAT only and dropped as evidence about
  RG300/J120/DC2; portal cited for F01 and the "cannot be ruled out" caveat withdrawn. Minor issues also applied: F03
  says 13 distinct problems (16 runs); aggregate open counts date-stamped (S1 852 / workbook 849 / portal RG300 336, J120
  272); competition row adds owner uploads through 2026-09 and Hexaly RG300 (S14); S9 raised to full text (red-team
  read) with the McIlree 2026 nuance (S15); F02 notes CaDiCaL second-solver agreement (still uncertified). Card label
  changed REPRODUCED_BASELINE -> RETIRE_OR_REFRAME (optional red-team suggestion; the brief's §8.3 names it for a
  novelty collision); ladder level stays 2. No disagreements with the red team.
- Decision: KILL stands (K1, K2, comparative-advantage gate). Caveat: all checks agent-written, correlated evidence.
- Commits / CI: none by this agent (orchestrator commits).
- Next: none.
