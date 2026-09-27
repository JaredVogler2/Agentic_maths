# PS-L029 / PS-L030 feasibility pilot (exploratory — not a result)

Written 2026-09-27. Single-threaded (HiGHS `threads=1`), python3.11, highspy 1.15.1, python-flint 0.9.0, numpy, networkx.

## Data
`data/` holds the CC BY 4.0 files `vertices6..10.txt`, `half_integral_vertices6..10.txt` and `README.txt` of
W. Cook, S. Hougardy, M. Petrich, *Vertices of the Subtour Polytope*, bonndata, doi:10.60507/FK2/JK95PC (dataset v3.0,
2026-09-08), downloaded 2026-09-27 via `https://bonndata.uni-bonn.de/api/access/datafile/<id>`; MD5 sums matched the
Dataverse metadata. `./fetch_data.sh <dir>` downloads and MD5-checks the n = 11..14 files (not committed: 1–68 MB).

## What the code does
* `subtour_gap.py` — for each vertex x of SEP_n: cutting-plane LP (warm-started HiGHS) for
  `V_TSP(x) = min{x.c : c >= 0 metric, c(T) >= 1 for all tours}` (Held–Karp separation) and, for vertices whose TSP gap
  can still beat the best 2EC gap, `V_2EC(x)` with 2-edge-connected-subgraph separation (persistent HiGHS MIP with
  degrees 2..3 and lazy cut constraints). The final basis is re-solved **exactly** (python-flint `fmpq_mat`): the exact
  dual is checked for sign/reduced-cost feasibility (certificate `V >= sum y_H`), the exact primal `c` is checked against
  the pool and then against *all* tours by integer Held–Karp (TSP) or by an integer-cost MIP (2EC; float MIP on integer
  data — pilot level only). `--tsp-stop r` stops the TSP loop once `V >= 1/r` is certified (pruning mode).
* `onetwo.py` — PS-L030: per-vertex 1,2-TSP gap by Dinkelbach iterations on Qian et al.'s IP
  `max{z - α c.x : z <= c(T) ∀T, c ∈ {1,2}^E}` (edges off the support fixed to 2), lazy tours by exact Held–Karp;
  pruned by the metric gap from `subtour_gap.py --json`.

## Commands, runtimes (this container, 1 core) and output
| command | runtime | output |
|---|---|---|
| `python3 subtour_gap.py data/vertices6.txt --all-2ec` (also 7, 8) | 1.8 s, 0.7 s, 4.4 s | TSP 10/9, 9/8, 8/7; 2EC 10/9, 9/8, 8/7 |
| `python3 subtour_gap.py data/vertices9.txt --all-2ec --json out_n9.json` | 46 s (2EC LP on all 56 vertices) | TSP 7/6, 2EC 7/6, attained at the same vertex (idx 3) |
| `python3 subtour_gap.py data/vertices10.txt --json out_n10.json` | 146 s (TSP phase, mean 44 LP rounds/vertex) + 1 s (2EC phase) | TSP **20/17** (idx 293), 2EC **7/6** attained at **two** vertices (idx 276, 293), costs in {0, 1/14, 1/7} on the support |
| `python3 subtour_gap.py <scratch>/vertices11.txt --tsp-stop 7/6 --time-limit 150 --json out_n11_partial.json` | 151 s for the first 388 of 4,973 vertices (0.39 s/vertex, mean 27 LP rounds) | 387 vertices certified TSP gap <= 7/6 (exact duals); 1 vertex (idx 192) with TSP gap 20/17 whose 2EC gap is 7/6 |
| `python3 onetwo.py data/vertices{6..9}.txt out_n{6..9}.json` | 0.1–2.7 s | 1,2-TSP gap 16/15, 16/15, 18/17, 10/9 |
| `python3 onetwo.py data/vertices10.txt out_n10.json` | 51 s (380 of 462 vertices needed the MIP) | 1,2-TSP gap 11/10 (idx 293, 290, 346, 348) |

All exact-certificate assertions passed. Reproduced: ABEM Table 1 (2EC, n = 6..10, including "two extreme points" at
n = 10), CHP Table 4 (TSP, n = 6..10), Qian et al. Table 1 (1,2-TSP, n = 6..10).
Total pilot CPU about 9 minutes. Nothing here is a new result (n = 11 was only sampled).

## Throughput extrapolation (for planning, not a claim)
Python prototype: n = 11 about 0.4 s/vertex in pruning mode → about 35 CPU-min for all 4,973 vertices;
n = 12 (68,342 vertices, larger Held–Karp) roughly 1–2 s/vertex → about 20–40 CPU-hours (5–10 h on 4 cores);
n = 13 (1,050,837) needs a compiled implementation (CHP report 20 s wall on 96 cores for their TSP `gap+` at n = 13 with
CPLEX, i.e. about 32 core-minutes) — plausible on 4 cores in C++ within hours, infeasible in this Python prototype.
