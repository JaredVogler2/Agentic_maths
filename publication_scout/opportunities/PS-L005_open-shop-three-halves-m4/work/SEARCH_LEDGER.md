# PS-L005 search ledger

Explored regions and dead approaches. Every entry states the exact domain.

## 2026-10-04 (claude/jolly-faraday-7vsbpx)

| attack | domain | method | outcome | files |
|---|---|---|---|---|
| A0 reproduction | W(m), m = 2..7; W(3) + empty machine | CP-SAT + DFS oracle + checker | matches Woeginger 2018 exactly | `A0_tools/reproduce_output.txt` |
| A1 local search (m = 3 validation) | m = 3, n = 4, B = 6 and n = 5, B = 9; unseeded | Metropolis on C*/β* + 0.03·work/(mB) | reaches 4/3 in 1 of 3 runs at (4,6); only 11/9 at (5,9) in 2 runs: the search is weak, plateaus are large | `A1_hillclimb/runs/val_*.jsonl` |
| A1 local search (m = 4 production) | m = 4, integer entries in [0, B], β* ≤ B, B ∈ {7, 8}, n ∈ {4, 5, 6, 7} (B = 8: n ≤ 6), 2 seeds each, 25,000 iterations per run, 20% restarts from W(3)-scaled seeds | as above, CP-SAT evaluation | 14 runs, all complete (sweep over B = 9..12 stopped to free the core); 217,925 candidate evaluations; best certified ratio 4/3 (no instance above 4/3) | `A1_hillclimb/runs/m4_*.jsonl`, `A1_hillclimb/verify_best_output.txt` |
| A2 exhaustive | m = 3, B = 1..6 and m = 4, B = 1..7 (all integer instances with β* = B, any n, via reductions R1–R3, up to machine permutation) | DFS oracle on every canonical instance, checked schedules; maxima re-solved by CP-SAT | see F03 | `A2_exhaustive/results/*.json` |

Dead or weak: unseeded local search on C*/β* alone (huge plateau at ratio 1; fixed by the work tie-break, still weak).
Not tried: B ≥ 8 exhaustive (estimated > 3 h in Python at B = 8; a C port with the same reductions would make B = 8–9
reachable); real-valued / LP-parametrised families; structured families generalising W(3) to 4 machines.
