# PS-L015 search ledger

| date | attack | region / parameters | outcome | where |
|---|---|---|---|---|
| 2026-10-04 | literature / competition gate | PrecPack arXiv:2609.17368 full text; site data; arXiv API; web search | ~175 Otto-1000 SALBP-1 unproved (aggregate); no public per-instance list reachable | F01 |
| 2026-10-04 | A1 CP-SAT (station-window binary model, 1 worker, 30 s) + independent checker | 12 n=20, 8 n=100 Otto | 16/20 proved; fails on 4 n=100 with large station counts (gap up to 52..62) | A1_checker_cpsat/pilot.out |
| 2026-10-04 | A2 public BBR (std, bt) cross-check, 30 s | same 20 | 18/20 proved by BBR std; agree with CP-SAT on all 16 common; bt prints stale assignment | A2_bbr_crosscheck/ |
| 2026-10-04 | A3 BBR-bt, 1200 s, 1 core | Otto instance_n=1000_26 (2013 [515,532]) | see F04 | A3_bbr_open_attempt/ |

Not tried: certified LP / column-generation bound (exact rational duals) on Otto-1000; PrecPack itself (repo blocked);
SALBP-2 entirely; Kramer n=250/500/750 sets (data not located).

## Red team
| date | attack | region / parameters | outcome | where |
|---|---|---|---|---|
| 2026-10-04 | red team: independent C ideal-DP + raw-XML xlsx recount | all 525 Otto n=20; 6825 xlsx rows | 525/525 optima consistent with xlsx; 1575/1575 negative controls rejected | ../red_team/ |
| 2026-10-04 | red team: 6 web searches + 4 arXiv API queries | Pereira 2015, R-SALSA 2024, ZIB 26-03 (DIDP), arXiv 2512.11435, 2403.06780 | no SALBP-1 Otto-1000 closures found; ZIB 26-03 is a missed competitor | ../red_team/RED_TEAM_2026-10-04.md |
