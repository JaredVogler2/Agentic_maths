# T2-N05 pilot (smallest snark of girth >= 7) — code and data

Report: `../../verify_T2-N05.md` (Part 2). All runs single-threaded, 2026-09-26.

| file | what | how to run |
|---|---|---|
| `snarkcheck.c` / `snarkcheck` | exact girth, bridges, cyclic 4-edge-connectivity (all 2-/3-cuts), optional cyclic 5 (all 4-cuts) | `gcc -O2 -o snarkcheck snarkcheck.c`; `./snarkcheck [5] < graph.edges-without-comment` |
| `snarklib.py` | constructions (Petersen, McGee, Coxeter, flower J_k), SAT 3-edge-colouring (CaDiCaL/pysat), NZ Z2^2-flow SAT (independent encoding), helpers | library |
| `validate.py`, `validate_output.txt` | checker validation on 7 known graphs | `python3 validate.py` |
| `kmns.py`, `run_kmns.py` | KMNS (arXiv:2106.12205) Kochol-type superposition as quotient Q (106 v, 20 degree-5 slots) + expansion | `python3 run_kmns.py` (~6 s) |
| `kmns_Q.json` | the quotient Q (edges, slot list, parameters) | |
| `kmns_mcgee_506.edges` | 506-vertex girth-7 snark (all slots = McGee minus a 2-path); format: comment line, `n m`, edges | |
| `kmns506.cnf` | its 3-edge-colouring CNF (UNSAT; DRAT proof verified by drat-trim, see report 2.3) | `cadical --no-binary kmns506.cnf p.drat; drat-trim kmns506.cnf p.drat` |
| `shrink.py`, `shrink_helpers.py`, `kmns_shrunk_best*.{edges,json}` | attempt to replace McGee slots by 3-vertex tree slots (none possible) | `python3 shrink.py 0 40 240` |
| `explore_glue.py`, `glue_k34.out`, `glue_k5.out`, `glue_k4.out` | boundary-pattern calculus: two-Petersen gluings always have a NZ 4-flow (k<=5) | `python3 explore_glue.py K MAXDEL TLIMIT` |
| `lifts.py`, `lifts_summary.json` | random Z_m lifts of Petersen/J5/J7 with girth >= 7: 0 of 996 uncolourable | `python3 lifts.py 1 95` |
| `poles_girth7_existence.out` | no connected girth-7 5-pole on 5..19 vertices except the 3-vertex path (geng+countg) | see report 2.6 |

Claim labels: the 506-vertex graph is a VERIFIED_FINITE_RESULT instance of a KNOWN construction (not new; 506 > 298).
No girth-7 snark below 298 vertices was found.
