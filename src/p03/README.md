# P03 code (Earth–Moon small-order program)

Session `claude/practical-noether-655iz3`. Background: `research/P03_STATUS.md`, `research/P03_SMALL_ORDER_NOTES.md`.

## Setup
* `sms_setup.sh`: builds SAT Modulo Symmetries v1.0.0 (pinned commit), which provides `smsg`/`smsd`, the Earth–Moon
  encoding and the thickness-2 propagator.
* `biplanarCounting.{hpp,cpp}`: our addition to SMS (`--biplanar-counting`). It is a fully-defined-graph checker that
  forbids violations of e(G[A]) <= 6|A|−12 and e(A,B) <= 4(|A|+|B|)−8. To install, copy the files into
  `sms100/src`, add `biplanarCounting.cpp` to the sources in `src/CMakeLists.txt`, and register the option in
  `main.cpp`, as in our patched copy.
* Controls, all passing:
  * K_{5,12}: accepted.
  * K_{5,13} and K_{6,9}: rejected.
  * 9-chromatic graphs on 11 vertices with min degree >= 8: exactly one, K6 ∨ C5.

## Scripts
| file | purpose |
|---|---|
| `schnyder.py` | Schnyder 3-order SAT encoding of planarity. Validated against networkx on all 1,249 graphs with 3–7 vertices and 400 random graphs. |
| `gallai_cases.py`, `gallai_cases2.py` | Gallai join reduction for n <= 18: the residual cases under three edge-bound regimes. |
| `factor_table.py` | Join-factor structures of k-critical graphs with bounded edges (the bases for n = 19). |
| `arith19.py` | The independent-triple arithmetic at n = 19. |
| `geng_bases.py` | Independent nauty-based enumeration of small bases (t = 11, 12). |
| `attach.py` | Engine E1. PySAT/CaDiCaL attachment search with lazy colouring, density, bipartite and K9 cuts, lex symmetry breaking, and cut logs with witnesses. |
| `sms_attach.py`, `sms_struct.py` | Engine E2. SMS encodings of the n = 19 leaves: fixed base, or universal vertices plus a factor. |
| `bip_obstruct.c` | Exact brute-force density and bipartite obstruction over all vertex subsets (n <= 31). |
| `em_gallai.py`, `fixed_thickness.py`, `verify_sms_solution.py` | SMS Earth–Moon encodings with apex structure, a fixed-graph thickness test (use `--no-SMS`), and an independent check of solutions. |
| `maxtf.py`, `count_obstruct.py` | CP-SAT experiments on triangle-free subgraphs. Too slow; kept for the record. |
