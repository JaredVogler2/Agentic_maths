# T2-N02 pilot — Bulgarian solitaire basin sizes (Pham's geometric-growth conjecture)

Report: `../../verify_T2-N02.md`. Created 2026-09-26. Single core, about 6 CPU-minutes in total.

| file | contents |
|---|---|
| `bsorb.c` | backward-preimage DFS basin counter (modes `neck WORD [budget] [levels]`, `all n`) |
| `fwd.c` | independent forward check: all partitions of n, Floyd cycle detection, Brandt labels derived and checked |
| `validate.py` | validation suite (forward vs backward n <= 60; sum = p(n) for n <= 100; thesis table; Theorems 3.1.1/3.1.2; Table 1; pure-Python backward counter) |
| `run_table.py` | |O_{P^k}| for all Lyndon words P, PMIN <= |P| <= PMAX, k while the predicted size is under budget |
| `analyze.py` | exact geometric test, integrality, swap / reversal / dual P* symmetry tests -> `data/orbit_table.md` |
| `levels_recurrence.py` | probe of D_k = p(x) D_{k-1} + q(x) for level generating functions (negative) |
| `data/orbit_sizes.csv` | ALL computed orbit sizes (P, |P|, b, k, m, r, n, size, period, maxlevel, minlen, maxlen, secs, status) |
| `data/orbit_table.md` | table per P and symmetry summary |
| `data/validation_log.txt` | validation output (0 failures) |
| `data/fwd_n72.txt`, `data/bsorb_all_n72.txt` | the two independent orbit decompositions of P(72) (80 necklaces, identical) |
| `data/CERTIFICATE_colour_swap.md` | the counterexample certificate |

Build: `gcc -O2 -march=native -o bsorb bsorb.c && gcc -O2 -march=native -o fwd fwd.c`.
Run: `python3 validate.py 60 100`; `python3 run_table.py 3 5 2.5e8 250 12`; `python3 run_table.py 6 6 2.5e8 250 12`;
`python3 run_table.py 7 8 1.2e8 330 12`; the k-extension block recorded in the report; `python3 analyze.py`.
Canonical words in the tables: least rotation under ASCII order (B < W). fwd/bsorb-all print the least rotation under W < B.
