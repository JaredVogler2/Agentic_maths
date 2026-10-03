# PS-L026 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-hmxakl)
- Did: novelty gate (deep_dive.md Sec. 2; S1-S4 and S11 read in the relevant parts, S2 in full; Semantic Scholar /
  OpenAlex rate-limited, so the forward-citation step was not done). Exact Poisson-chain objective (A1); reproduced
  arXiv:2312.02723 Tables 1-3 (scv = 1). Symbolic Lindley cross-check (46 points). Float sweeps V1 (195) and V2 (384).
  arb Krawczyk certification of all 579, plus 5 large-n instances (n = 20..30). Negative controls.
- Found: the S4 numbers match only with 41 clients ("n = 40" counts gaps). All 584 certified optima are dome-shaped;
  the counterexample hunt is negative (F02). Plateau approach is monotone, not oscillatory. Regimes with no end decline
  were found (F03). A bug in the first V2 sweep (overtime branch for t_n > T) was fixed; that file is kept as SUPERSEDED.
  Peak-position extraction for F03: for each certified row, index of max(x) == len(x)-1.
- Commits / CI: none by this agent (orchestrator commits).
- Next: PARK. Reopen conditions are in deep_dive.md Sec. 5. The red team should attack F02 (see STATUS.md evidence).

## 2026-10-03 ~16:20 UTC (claude/jolly-faraday-hmxakl, orchestrator after red team)
- Red team (separate agent; `red_team/RED_TEAM_REPORT_2026-10-03.md`): SURVIVES. Card, STATUS and level history updated
  by the orchestrator (correlated verification: same model family).
- Level unchanged (0, OPENNESS_UNCONFIRMED, parked); F02 certification-radius wording corrected per red team.
