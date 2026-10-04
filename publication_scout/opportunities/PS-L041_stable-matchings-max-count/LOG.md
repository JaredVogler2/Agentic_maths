# PS-L041 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (run claude/jolly-faraday-hmxakl, high-ceiling probe agent)
- Did: created the folder; re-read OEIS A357269, A357271 (+ revision history), A351413, A069156, A368419, A069124 and
  the Ong et al. 2025 instance file; arXiv API and web searches (deep_dive §2 written before the search compute).
  Wrote two definition-level counters (brute force; Gale-Shapley + rotation lattice), rebuilt and recounted every
  published instance; wrote a C annealer (A1), a regular-group exhaustive search (A2), two CP-SAT models (A4).
  About 100 CPU-minutes in total on at most 2 cores (a few minutes on 3).
- Found: F01 baselines reproduced (all published counts match). F02 order 6: nothing above 48 (annealing, S3/Z6
  enumeration, CP-SAT K=49 UNKNOWN at 600 s). F03 order 7: instances with 85 and 83 stable matchings (> 81 published; 18 random-start restarts ended at 74-85).
  F04 order 9: instance with 388 (> 365 published), annealed from the published 365 instance. F05 regular-group
  enumeration. n = 8 (from G(8) = 268) and n = 11 (from 1690) runs found no improvement; n = 8 from a random start reached only 254 < 268.
  The lead record's n = 7, 9 bounds (71, 330) and its attribution of 3.55^n to KOW were wrong; corrected in lead.md.
- Commits / CI: none by this agent (orchestrator commits).
- Next: red team for F03/F04; then either a family search at n = 11, 13, 15 with a faster incremental counter, or an
  exact attack on M(6) (rotation-poset realizability; proof-logged SAT calibrated on M(5) = 16).

## 2026-10-03 ~16:20 UTC (claude/jolly-faraday-hmxakl, orchestrator after red team)
- Red team (separate agent; `red_team/RED_TEAM_REPORT_2026-10-03.md`): SURVIVES. Card, STATUS and level history updated
  by the orchestrator (correlated verification: same model family).
- Ladder 3 → 4; role exploratory probe; wave 2 follow-up (odd orders n = 11, 13) launched under kill criterion 4.

## 2026-10-03 (run claude/jolly-faraday-hmxakl, wave 2, PS-L041 follow-up agent)
- Did: wrote a rotation-poset counter/annealer (`work/A5_rotation_poset/rp.c`, two algorithms; validated vs brute force
  on 908 instances); annealed n = 11, 13 from the Ong et al. instances and from new seeds; built direct-sum seeds
  (A3); analysed the rotation posets of all record instances (A6); noticed Ong's 81 and our 388 have the helix poset
  H(2k^2; k, k+1); built an explicit swap-schedule family realising it (A7) and generalised lags; §9.6 openness check
  (OEIS, arXiv API, web). About 50 CPU-minutes on at most 2 cores (briefly 3 during a short build/check).
- Found: F06 helix family, certified counts 1790 (n=11), 8048 (n=13), 35525 (n=15), 666498 (n=19) above the
  published bounds (1690, 7123, 27059, 637336); 154684 at n=17 is below 200832. Recounted by the lattice counter,
  the red team's DFS (n <= 17) and brute force (n <= 11). F07: annealing n = 11 -> 1733 and 1790 (a helix); nothing at
  n = 13 by search. F08: lag generalisations lose at even n; family growth ~2.07 per order.
- Decision: kill criterion 4 not triggered; CONTINUE with the family hypothesis (proof + red team), not PARK.
- Commits / CI: none by this agent (no git).
- Next: red team for F06; written proof that S_k realises H(2k^2;k,k+1); defect moves at n = 11, 13 (cf. the 85).

## 2026-10-03 red team wave 2 (F06)
- Independent recount (red_team/wave2/: rt2_dfs.c exhaustive pruned DFS, rt2_heap.c n! brute force n<=11,
  rt2_struct.py GS + rotation-elimination lattice BFS + own rotation poset): 3,16,81,388,1790,8048,35525,154684,666498
  all reproduced; instances equal S_k rebuilt from the prose; poset == H(2k^2;k,k+1) for k<=9.
  Controls 0 FAILS. Literature (~20 min): no collision. Verdict SURVIVES; no label changed.
  Report: red_team/RED_TEAM_REPORT_2026-10-03_wave2.md.

## 2026-10-03 ~18:35 UTC (claude/jolly-faraday-hmxakl, orchestrator after the wave-2 red team)
- Wave-2 red team (`red_team/RED_TEAM_REPORT_2026-10-03_wave2.md`, three new checkers incl. no-pruning brute force for
  n ≤ 11): SURVIVES; all helix counts 3…666498 reproduced; rotation poset ≅ H(2k²;k,k+1) for k ≤ 9 from its own code.
  Level stays 4 (correlated verification); declared a §9.6 high-value signal in MASTER_STATUS (FYI to owner; priority
  risk from the active Eilers/Biola group).

## 2026-10-03 ~21:15 UTC (run claude/jolly-faraday-v8tfe7)
- Did: workflow of 4 research agents + 2 red teams: family proof for S_k (all k), third-party recount (clingo, PySAT),
  defect analysis of the 85 and swap-schedule annealing (A8), literature audit.
- Found: F06 now PROOF_DRAFT for all k (red team SURVIVES); F09 records 420/1855/9936/37622 (red team SURVIVES_WITH_FIXES);
  boundary gadgets on the helix: negative (heuristic evidence).
- Level 4 → 5 (third-party solver recount). Commits: see the daily report.
- Next: realisation-rule proof for F09, fidelity memo, push n = 11/13/15, combined note (level 7).
- Wave 2 (~21:35 UTC): PROOF_realisation.md (general rule), F09 fixes, FIDELITY_F06_F09.md; n = 11/13 reruns: no gain. Level 5 → 6.

## 2026-10-04 run research/run-2026-10-04-2018-psl041
- Owner-directed finish/verification run.
- Audited F09 `PROOF_realisation.md` and F06 family proof; identified the sole external surjectivity input as the classical Irving–Leather / Gusfield–Irving rotation theorem.
- Added `literature/ROTATION_THEOREM_CHECK_2026-10-04.md`; exact dependency is no longer left as `UNVERIFIED_FROM_MEMORY`.
- Hostile referee attacked 17 failure modes; verdict **SURVIVES_WITH_FIXES**. Scope fixes: lower bounds only; no asymptotic claim for helix.
- Added combined private note `manuscript/NOTE_draft.md`.
- Existing definition-level/third-party recount evidence remains: 420, 1855, 9936, 37622 stable matchings for n=9,11,13,15.
- Ladder 6 → 7; label `INDEPENDENTLY_VERIFIED_CANDIDATE`.
- Next: human primary-source/priority check and expert-review packaging. GitHub Actions infrastructure is currently failing repository-wide before job startup.
