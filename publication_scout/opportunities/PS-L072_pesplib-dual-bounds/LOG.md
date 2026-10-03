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
- Compute: about 1.6 CPU-hours on <= 2 cores, no job over 20 minutes.
- Decision: see deep_dive.md §5 / STATUS.md.
