# A1 reduction audit: files

- `construct.py`: literal transcription of Chen-Hall Sec. 3.1, plus canonical schedules and a definition-level cost.
- `dp_exact3.cpp`: exact generic DP, the certifying method. Build it with
  `g++ -O2 -std=c++17 -o dp_exact3 dp_exact3.cpp`.
  `dp_exact.cpp` and `dp_exact2.cpp` are earlier, weaker-pruning versions kept for the record (identical results where
  they finished).
- `solve_mip.py`: SCIP time-indexed MIP (solver-reported).
- `lp_dual_cert.py`: exact rational LP-dual lower bound.
- `solve_cpsat.py`, `solve_ti.py`, `cps_test.py`, `ti_test.py`: the CP-SAT dead end (no useful bound in 240-300 s at n = 3).
- `run_table.py`: the driver. `canonical_sweep.py` checks the canonical identity for n <= 6. `summarize.py` builds the
  summary. `dump.py` writes DP input.
- `results/`:
  - `table_graphs_n{2,3,4}.jsonl`: exact.
  - `table_delta_n{3,4}.jsonl`: exact, general Delta.
  - `table_graphs_n5_scip.jsonl`, `table_graphs_n6_scip.jsonl`: all 34 and all 156 graphs.
  - `table_graphs_n6_scip_part2.jsonl`: a duplicate run of atlas indices 100-155, identical verdicts.
  - `SUMMARY.txt`, `canonical_sweep.txt`, `magnitudes.txt`, `dp_n5_path_ubclaimed.txt` (the DP at n = 5 is infeasible).

Reproduce the exact table: `g++ -O2 -std=c++17 -o dp_exact3 dp_exact3.cpp && for n in 2 3 4; do python3 run_table.py $n exact; done`
(about 2.5 min).
