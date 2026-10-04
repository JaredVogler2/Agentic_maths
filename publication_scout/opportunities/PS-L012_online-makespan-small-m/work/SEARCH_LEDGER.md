# PS-L012 search ledger

Solver `A1_minimax/game.cpp` (args m G N p q mono [tree]); raw outputs `A1_minimax/runs.out`. Single-threaded,
`ulimit -v` 5–6 GB, shared 4-CPU container, 2026-10-04. Total ≈ 0.15 CPU-hours.

| attack | m | G | N | ratio | mono | outcome | states | time |
|---|---|---|---|---|---|---|---|---|
| A1 | 2 | 4 | 3 | 3/2 | 0 | adversary wins, tree VALID | 12 | <0.01 s |
| A1 | 2 | 6 | 6 | 1.55 | 0 | algorithm survives (control, above tight 3/2) | 996 | <0.01 s |
| A1 | 3 | 6 | 7 | 5/3 | 1 | adversary wins, tree VALID | 876 | <0.01 s |
| A1 | 3 | 6 | 8 | 1.70 | 1 | survives (control) | 1716 | <0.01 s |
| A1 | 4 | 8 | 9 | 1.70 | 1 | survives | 12.9k | 0.02 s |
| A1 | 4 | 12 | 9 | 1.70 | 1 | adversary wins, tree VALID | 74.7k | 0.16 s |
| A1 | 4 | 16/24 | 9 | 1.7069 | 1 | survives | 0.74M / 10.5M | 2.8 s / 91 s |
| A1 | 4 | 29 | 9 | 1.7069 | 1 | out of memory (6 GB) | — | — |
| A1 | 4 | 16/12/12/14 | 10/11/13/12 | 1.7069 | 1 | survives | up to 4.5M | ≤ 36 s |
| A1 | 4 | 20 | 9 | 1.705 | 1 | survives | 3.1M | 16 s |
| A1 | 4 | 10 | 8 | 1.70 | 0 | survives (non-monotone, small grid) | 181k | 0.5 s |
| A1 | 5 | 12 | 11 | 1.70 | 1 | adversary wins, tree VALID | 350k | 1.2 s |
| A1 | 5 | 12 | 11 | 1.72 | 1 | survives | 647k | 2.0 s |
| A1 | 5 | 12 | 13 | 1.746 | 1 | survives | 2.7M | 14 s |
| A1 | 5 | 16 | 12 | 1.746 | 1 | survives | 13.0M | 98 s |
| A1 | 5 | 16 | 13 | 1.72 | 1 | out of memory (5 GB) | — | — |

Dead approach: string-keyed memo over (loads, job multiset) with an unbounded OPT cache: memory wall at ~10^7
states, the same wall as PS-L007 F03. Unexplored: canonical hashing with fixed tables; scaled/irrational-ratio grids
(job sizes as multiples of 1 and 1+sqrt2 etc.); non-monotone adversaries at useful G; OPT lower-bound pruning;
reconstructing the CvVW 1994 adversary (paper not read).
