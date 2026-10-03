# PS-L007 search ledger

All runs single-threaded, `ulimit -v 5000000` (5 GB), 300 s cap, shared 4-CPU container, 2026-10-03.
Solver: `A1_minimax/bs.cpp` (args m S T mon [treefile]); logs `A1_minimax/runs.out`, `A1_minimax/runs2.out`.

| attack | m | t/g | mon | outcome | states | time | notes |
|---|---|---|---|---|---|---|---|
| A1 | 2 | 4/3 | -1 | adversary wins | 13 | <0.01 s | tree 5 nodes, VALID |
| A1 | 2 | 13/9 | -1 | algorithm wins | 148 | <0.01 s | control: above tight 4/3 |
| A1 | 2 | 9/6 | -1 | algorithm wins | 39 | <0.01 s | control |
| A1 | 3 | 4/3 | -1 | adversary wins | 14 | <0.01 s | tree 6 nodes, VALID |
| A1 | 3 | 19/14 | 0 | algorithm wins (restricted game) | 76k | 0.11 s | our monotonicity convention |
| A1 | 3 | 19/14 | 1 | algorithm wins (restricted) | 255k | 0.46 s | |
| A1 | 3 | 19/14 | 2 | adversary wins | 266k | 0.41 s | tree 161, VALID |
| A1 | 3 | 19/14 | 3 | adversary wins | 380k | 0.68 s | |
| A1 | 3 | 19/14 | -1 | adversary wins | 466k | 0.83 s | tree 160, VALID |
| A1 | 3 | 22/16 | -1 | algorithm wins | 1.31M | 3.0 s | matches published "No" |
| A1 | 3 | 26/19 | -1 | algorithm wins | 8.15M | 34.5 s | matches published "No" |
| A1 | 3 | 30/22 | -1 | stopped | — | 1.7 CPU-min | 2.9 GB resident and growing; killed for memory budget |
| A1 | 4 | 19/14 | -1 | adversary wins | 9.48M | 40.2 s | tree 182, VALID |
| A1 | 5 | 19/14 | -1 | out of memory (bad_alloc at 5 GB) | — | < 300 s | published: yes (10 s, S1) |
| A1 | 4 | 30/22 | -1 | out of memory | — | < 300 s | published: no (S2, 18 s) |
| A1 | 6 | 15/11 | -1 | out of memory | — | < 300 s | published: yes (S2, 14 s) |
| A2 | — | — | — | not run | — | — | calibration with public competitor code denied by the permission system; source deleted from folder |

Dead approaches: naive string-keyed memo with only GS1 pruning (memory wall at ~10^7 states). Unexplored: canonical
64-bit hashing with a fixed-size table, offline-configuration DP (as in S1/S2), "good situations", pruned-state
propagation (S2) — these re-create the competitors' tools and do not by themselves give a comparative advantage.
Total compute ~0.3 CPU-hours.
