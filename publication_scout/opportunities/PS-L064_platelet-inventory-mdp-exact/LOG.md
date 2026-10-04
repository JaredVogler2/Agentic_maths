# PS-L064 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-04 (run claude/jolly-faraday-7vsbpx)
- Did: folder created. Identified the paper: IJOC doi:10.1287/ijoc.2023.0245 = arXiv:2307.09395v2 (full text). Read
  the authors' code (github INFORMSJoC/2023.0245 @ b9c4b01, MIT), Farrington et al. arXiv:2303.10672v1 (full), the
  Mirjalili 2022 thesis (partial), the MDPax header and the citation list of Farrington et al. Wrote the novelty gate
  (deep_dive §2) before the main compute. Wrote two exact solvers: A1 numpy enumeration, A2 numba recursive
  convolution, both with weekly MacQueen bounds. Wrote replicas of the authors' VI loop and simulation estimator, and
  an independent plain-Python Bellman verifier with a negative control. Ran m = 3 (36 settings), m = 5 (36 settings,
  ~25 min one core) and m = 8 exogenous settings (A2, ~80 s each); the m = 8 endogenous run was started under a 20-min
  timeout.
- Found: F01 partial prior art (2/36 m = 5 settings on GPU, per-age capacity rule). F02 m = 3 reproduced exactly;
  published optimal values under-converged by 1.24-1.73; Fig. 4 data scaled by 0.95. F03 coded m = 5 model has 74,382
  states; 36/36 certified; Myopic iteration-0 costs reproduced to 2.3e-13. F04 true gaps (ADP 3.7%/2.8% mean,
  max 12.1%/5.9%; IR LB looseness 4.3%/3.5% mean). F05 loop-variable defect in ExpDisCost (grep: `src/ m = 5/ADP.py`
  lines 183 `for i in range(rep):`, 190 `for i in range(m):`, 195 `y = RV_Multinomial(order, P, U[i])`; same at m = 8
  lines 121/128/133; a toy loop shows only U[m-1] is used). F06 m = 8 exogenous: 6,216,210 states, V* certified (6/6, ~90 s each);
  CRN-estimated true gaps of the published ADP(best) 2.2-7.5%; endogenous Bellman step 2.2 s/day (m8_endogenous_timing.txt); 3 baseline-endogenous κ = 10 settings also certified (9/36 total); spot residual check verify_m8.txt (3.1e-11, 15 states).
  Negative/caveats: the authors' ADP was not re-run; ADP gaps rest on their published estimates (selection bias of
  "best iteration"); all checks are agent-correlated.
- Commits / CI: none by this agent (orchestrator commits). No CI.
- Next: red team K1; owner tasks T1-T4; m = 8 endogenous settings; (s,S,S(x)) structure tests; quantify the F05 impact
  by re-running the authors' ADP with the defect fixed and evaluating policies exactly.
- 2026-10-04 red team (independent agent): blind re-implementation (policy iteration + contraction certificate, own ExpCost simulator, 3 negative controls rejected). F02 SURVIVES 36/36; F03 SURVIVES on 4/36 (kappa = 10; kappa = 100 unverified); F04 SURVIVES with corrected Table-3 subset (drop exo-base, keep exo-emp; reproduces Table 3 in 16/16 cells); F05 SURVIVES (code); F06 UNVERIFIED; F01 + Farrington UCL thesis (same 2 settings, no collision). Ladder 3 -> 4 (correlated caveat). red_team/RED_TEAM_2026-10-04.md
