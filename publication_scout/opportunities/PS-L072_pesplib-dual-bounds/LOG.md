# PS-L072 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (claude/jolly-faraday-tnc5k0)
- Selected by randomized draw (never worked). Created the folder.
- Novelty/competition gate first (deep_dive.md §2, written after < 2 CPU-minutes): PESPlib page re-read in full;
  Lindner & Masing arXiv:2306.02746 and Riedmüller & Lindner arXiv:2510.12466 read in full; arXiv API searches;
  FU Berlin Refubium blocked (HTTP 429). Found the page's LB column stale vs the 2023 split-closure bounds (F01).
- Downloaded all instance sets and six best solutions; wrote an integer solution checker and compiled the official
  verifier; all six objectives reproduced; BL files omit zero-weight activities (F02).
- Pilots: A1 Lagrangian decomposition on one fundamental basis (weak, F03); A2 cutting-plane LP with simple cycle
  inequalities (HiGHS) with exact rational certificate verifier, brute-force soundness tests and negative controls
  (F04); A3 flip-inequality separation by residue DP (40 s test only, certified, slower per second than A2).
- Compute: about 1.2 CPU-hours on <= 2 cores, no job over 20 minutes.
- Certified (exact) LBs: BL1 3,636,152; BL2 3,495,468; BL3 3,131,082; BL4 2,825,542; R1L1 14,568,537 (70-86% of
  the best literature bounds; no signal).
- Data: kept only the five used instance files, six solutions and the official verifier (tarballs deleted;
  hashes in `data_manifest.sha256`, `data_extracted_manifest.sha256`).
- Decision: PARK (comparative advantage 1 < 3; deep_dive.md §5). Level 0 -> 2 (primal baseline reproduced).

## 2026-10-03 red team c (independent re-check)
- Fresh checkers (`red_team/rt_2026-10-03c/`): all six primal objectives reproduced; all seven certificates reproduce
  the same integer LBs; random-certificate brute-force soundness test passed with 0/1,939 violations (mutation control 126/657).
- Corrections: F01 gap range 30-36% -> 30-50%, and split-closure values are best only for BL1-BL4 and R4L4v; F02 "two checkers" scope
  (objectives yes; BL feasibility only after completion). README, deep_dive, STATUS and opportunity.json updated. Level, label and
  decision unchanged. Report: `red_team/REDTEAM_2026-10-03c_independent-recheck.md`.
