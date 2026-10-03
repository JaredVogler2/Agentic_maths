# PS-L079 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-03q2px)
- Did: created folder; deep dive + novelty gate (7 web searches, 2 arXiv papers read in full); pilot on MATPOWER
  case33bw: tree enumeration + matrix-tree check, BFS and NR float load flows on all 50,751 trees, rigorous certifier
  (python-flint ball arithmetic: Brouwer existence + monotone branch-flow lower bound), soundness cross-check,
  0.95 p.u. infeasibility check, negative controls, 50-digit spot checks; 69-bus matrix-tree count with unverified ties.
- Found: F01-F05 (see README). Negative: 33-bus enumeration is prior art; 69-bus tie data not found openly.
- Commits / CI: none (orchestrator commits).
- Next: deep_dive.md §5 next gate; decision KEEP_SCOUTING.

## 2026-10-03 22:21 UTC run claude/jolly-faraday-03q2px: finalizer
- Did: read the red-team report (verdict SURVIVES_WITH_CORRECTIONS; blind re-implementation reproduced the tree set,
  the existence enclosure by a different method (Krawczyk), the all-tree LB, 6,071 infeasibility certificates and the
  0.941287133 voltage bound). Applied every correction:
  - F01: added arXiv:2511.22957.
  - F02/F03: stated the LB > NR + 1e-9 convention (3,226), versus a direct float comparison (12,613), same max 3.48e-7 kW.
  - F03: cited Chiang-Baran 1990 and Wang et al. 2016 as the method family; tightened the interval to the intersection
    [139.551347221053, 139.551347231650] kW.
  - F04: BFS fails on 6,116 trees (6,071 + 45 at the iteration cap); NR fails on exactly the 6,071.
  - F05: allowed a reporting or solver error; recorded the negative data-variant attack.
  - Sources S11-S16 added.
  Re-checked the ANU record of Hijazi-Thiebaux 2014: the PDF is behind "request a copy", so it was not read.
- Found: new F06 (`OPENNESS_UNCONFIRMED`, negative result): the K1 sources are unreadable, so the residual's openness
  is unconfirmed. `red_team/lit/taylor_hover2012.pdf` is an HTML error page, not the paper.
- Decision: KEEP_SCOUTING; status parked; ladder stays 1 (narrowed residual only); no level change today.
  Kill criteria K1-K4 unchanged, none triggered.
- Commits / CI: none (orchestrator commits).
- Next: STATUS.md next gate (K1 reading, data pinning with an explicit kW unit, 69-bus certificate, 119-bus B&B).
