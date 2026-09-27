# PS-L042 feasibility pilot (exploratory — not a result)

Written 2026-09-27. python3.11 (standard library only), gcc -O2. Single process, single thread. Total pilot CPU ≈ 8 min.

## Model (shared by all implementations)
Sweep an interval representation (distinct endpoints) from left to right. State = the set of open intervals, each as
(colour c, seen-set S ⊆ {1..c−1} of colours already met). OPEN colour c (not open, fewer than w open): the new interval
has S = open colours below c; open intervals above c add c. CLOSE an interval whose S = {1..c−1}. Paths from the empty
state back to the empty state = interval graphs with clique number <= w together with a Grundy colouring (KST's walls);
First-Fit applied in order of increasing colour reproduces the colouring, so FF(w) = the largest colour opened on such a
path. A colour cap K >= k is exact for "colour k reachable" (a wall for colour k uses only colours <= k).
Unit (proper) interval graphs: intervals close in opening order (FIFO) — `--unit`.

## Files
* `ff_automaton.py` — implementation 1 (Python): exact BFS over all reachable states + reverse BFS (completability).
* `ff_bfs.c` — implementation 3 (C, 64-bit packed states, w <= 4, K <= 13): same exact model, written independently.
  `ff_bfs5.c` — the same with 128-bit states for w <= 5, K <= 16 (used only to measure state growth at w = 5).
  Build: `gcc -O2 -o ff_bfs ff_bfs.c` (binaries are not committed).
* `ff_dominance.py` — implementation 2 (Python): forward search over *maximal* reachable states + backward search over
  *minimal* completable states (dominance = same colours, seen-sets superset; a simulation). Its first version wrongly
  propagated completability from a dominating to a dominated state and returned 8 at w = 3; it was caught by the
  disagreement with implementations 1 and 3 and replaced (the current file). Exact but slow (K <= 9 at w = 4).
* `ff_witness.py` — extracts an explicit wall (intervals + colours) from implementation 1 and checks it with an
  independent checker that only sees the intervals (intersection graph, First-Fit in colour order, clique by sweep).
* `wall_w{w}_k{k}[_unit].json` — explicit walls: w = 2 (4 colours, 8 intervals), w = 3 (7 colours, 20 intervals),
  **w = 4 (11 colours, 66 intervals)**, unit w = 3 (5 colours), unit w = 4 (7 colours).
* `run_w4_K12.log` — log of the decisive Python run.

## Commands, runtimes and output
| command | runtime | output |
|---|---|---|
| `python3 ff_automaton.py 2 6` | 0.0 s | max colour 4 (110 states) → **FF(2) = 4** (known, Li–Wu 2012; KST Fig. 3) |
| `python3 ff_automaton.py 3 8` | 0.0 s | max colour 7 (6,918 states) → **FF(3) = 7** (known, Li–Wu 2012) |
| `python3 ff_automaton.py w 2w+2 --unit`, w = 1..4 | <= 1.5 s | 1, 3, 5, 7 = 2w − 1 (known, Chrobak–Ślusarek 1988) |
| `python3 ff_automaton.py 4 11` | 48 s, 1.6 GB | colour 11 reachable (2,061,875 states) → FF(4) >= 11 (known, Li–Wu) |
| `python3 ff_automaton.py 4 12` | 193 s, 3.7 GB | **max colour 11**; 4,833,667 states, 10,251,252 transitions → colour 12 unreachable |
| `./ff_bfs 4 12`, `./ff_bfs 4 13` | 2.9 s, 5.8 s | max colour 11; identical state/transition counts at K = 12 (4,833,667 / 10,251,252); 163,395 completable states for every K >= 11 |
| `python3 ff_dominance.py w K` for (1,3), (2,6), (3,7), (3,8), (4,9) | <= 22 s | 1, 4, 7 (cap reached), 7, 9 (cap reached) — agrees with implementations 1 and 3; K >= 10 at w = 4 exceeded 115 s |
| `python3 ff_witness.py 4 11` | 45 s | 66 intervals; independent check: First-Fit uses 11 colours, clique number 4, colours reproduced |
| `./ff_bfs5 5 9`, `./ff_bfs5 5 10` | 1 s, 6 s | reachable states 662,126 and 4,094,609 (×6.2 per colour) → exact BFS for FF(5) (needs K = 16) would need ~10^11 states: infeasible without pruning |

**Pilot finding (label `EXPERIMENTAL_SIGNAL`, two independent exhaustive implementations agree): FF(4) = 11.**
Before any claim: a proof write-up of the model equivalence (walls ↔ sweep paths, colour-cap argument), a third
check (e.g. the dominance method in C up to K = 12, or a SAT/DRAT certificate), and the prior-art checks listed in the
deep dive (Li–Wu, Chrobak–Ślusarek, Ślusarek).
