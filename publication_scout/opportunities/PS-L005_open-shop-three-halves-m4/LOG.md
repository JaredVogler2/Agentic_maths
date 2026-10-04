# PS-L005 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-04 (run claude/jolly-faraday-7vsbpx)
- 2026-10-04 (run claude/jolly-faraday-7vsbpx): folder created; novelty gate (Woeginger 2018 and EoS Ch. 11 full
  text; 10 web searches; OpenAlex/S2 rate-limited, Springer/ResearchGate/UTS/mathnet blocked → owner tasks O1–O4);
  exact tools (CP-SAT oracle, independent DFS oracle, definition-level checker, 71/71 negative controls);
  reproduced Woeginger's W(m) for m = 2..7 (F02); local search over O4 integer instances, β* ≤ 8, 14 runs,
  217,925 evaluations, best 4/3 (F04); exhaustive M(4, B) = ⌊4B/3⌋ for B = 1..7 via reductions R1–R3, 548,440
  canonical instances at B = 7, all with checked schedules (F03); brute-force cross-check of the reductions for
  small (m, B). Decision: PARK (comparative advantage 2 < 3). Ladder 0 → 1 → 2. ≈ 0.6 CPU-hours.
- Found: no O4 instance with C*/β* > 4/3; best known m = 4 lower bound stays 4/3 (F01).
- Commits / CI: none by this agent (orchestrator commits).
- Next: red team checks R1–R3 and F03; owner tasks O1–O3; unpark only per STATUS.md.
- 2026-10-04 (red team): independent C re-enumeration (different decomposition, canonical key and solver) reproduces every F03 count and histogram for B ≤ 7; reduction-free check agrees up to (4,4) and (3,6); M(4,8) = 10 (single implementation); W(m) re-derived from EoS arXiv Ch. 12; research scripts re-run identically; no prior-art collision. Verdicts: F01–F04 SURVIVE; F03 → VERIFIED_FINITE_RESULT; ladder stays 2 (no skip); PARK upheld. red_team/RED_TEAM_2026-10-04.md.
