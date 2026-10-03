# PS-L007 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-rc4neg)
- Did: created the folder. Novelty/competition gate: read arXiv:2001.01125, 2207.04931, 2201.12393, 1404.5569 (full
  text, relevant sections), 2407.08376 (intro + references), 2405.19071, 2506.17271; the bohm/binstretch and
  lhommeant READMEs; arXiv author/keyword queries to 2026-10. dblp/OpenAlex/Semantic Scholar, GitHub API and Springer
  were blocked. Wrote an own exact minimax solver (`work/A1_minimax/bs.cpp`) and a stdlib definition-level tree checker
  (`verification/check_tree.py`) with negative controls. ~0.3 CPU-hours total.
- Found: lead record stale (m = 3 LB is 56/41, not 19/14; UBs for m = 4..8 improved in LATIN 2024; 139/93 for large
  m). Böhm's README claims unpublished 41/30 (m = 3) and 19/14 (m = 9–12). F01: 4/3 and 19/14 (m = 3, 4) reproduced,
  trees VALID. F03: solver memory-bound at g = 22 (m = 3); m = 5 19/14, m = 4 30/22 and m = 6 15/11 ran out of memory (5 GB) within 300 s. An attempt to compile
  the competitor's public code for calibration was denied by the permission system; its source was removed from the
  folder and not used. Decision: PARK (comparative advantage 1 < 3).
- Commits / CI: none (the orchestrator commits).
- Next: re-check arXiv and the binstretch README in 2027-04 (K1).
- Finalizer pass (same run, 2026-10-03): applied the red-team report `red_team/RED_TEAM_2026-10-03.md`
  (SURVIVES_WITH_CORRECTIONS). Verified each issue before applying: (major) Lhomme PhD thesis HAL tel-05732592 confirmed
  via the HAL API (defended 2025-12-08, deposited 2026-08-31) and by re-downloading the PDF (SHA-256 86bd853e…7996,
  same as the red team's) and reading §1.3, Table 2.1, §2.2 and Ch. 6 — no new deterministic bound, exact LATIN UB
  fractions 39/28, 31/22, 20/14, 16/11, 19/13, i5-4690/16 GB hardware, "still open for 3 bins"; PDF not kept. (minor)
  Crossref confirmed the two SSRN DOIs; HAL API listed the 2025 deposits; dspace.cuni.cz landing page confirmed Böhm's
  dissertation. Edits: sources S14–S16; lead.md corrections 2 and 6, UB table, comparative-advantage paragraph (F03
  reference, software-not-hardware, growth per unit of g); deep_dive §2–§5 and new §6; F01 (red-team cross-check), F02
  (thesis, fractions), F03 rescoped and relabelled `INFEASIBLE_WITH_CURRENT_RESOURCES` → `OBSERVED_PATTERN`; compute
  feasibility 1 → 2; K1 extended. No issue rejected. Decision PARK unchanged; ladder 2. All verification is agent-only
  (correlated). ~0 extra CPU-hours.
