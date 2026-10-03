# A4: leaf 11 by a case split on G[W u I] and exact colouring clauses

Reproduce (one core, about 65 CPU-minutes for the main run):

    python3 cases.py                      # 299 orbits of G[O] under S5 x S3 -> cases.txt (sha256 2f913a7b...)
    python3 solve.py cases.txt > out.jsonl  # one SAT call per orbit (PySAT CaDiCaL 1.5.3); all must say "sat": false
    python3 collate.py                    # checks coverage, writes results_A4.jsonl, prints hashes
    ./run_drat.sh drat_results.jsonl /path/to/cadical /path/to/drat-trim   # DRAT proof per case, checked by drat-trim

Files:
* `cases.py`, `cases.txt`, `cases.log`: the case split (68,406 labelled G[O], 299 orbits).
* `solve.py`: the exact encoding (see its docstring). sha256 in `solve.py.sha256`.
* `shard*.jsonl`: raw outputs of the 2026-10-03 run (shardA.jsonl contains cases 0-122 written by one process,
  shardA3 cases 123-149, shardB cases 150-298; overlapping lines agree, checked by `collate.py`).
* `results_A4.jsonl`: one line per case (no models), all UNSAT.
* `posctrl_dropk9_slack10.jsonl`: positive control (case 0, K9-freeness dropped, edge budget + 10): SAT; the three
  graphs are 10-chromatic by `../../verification/check_models.py`.
* `drat_case.py`, `run_drat.sh`, `drat_results.jsonl`: DRAT certificates (CNF hashes recorded; proofs not stored,
  they are regenerated in seconds).
* `t_case*.jsonl`: timing pilots (case 0 without twin-row lex took 132 s; with it, 23 s).
