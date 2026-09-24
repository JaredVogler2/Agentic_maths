# P03 results (session `claude/practical-noether-655iz3`)

Sub-goal SG-B: every biplanar graph on 19 vertices is 9-colourable. See `research/P03_STATUS.md` and
`research/P03_SMALL_ORDER_NOTES.md`. Nothing here is labelled SOLVED.

| path | content | status |
|---|---|---|
| `bases/` | Every possible H = G[V(Q)] for the n = 19, α >= 3 leaves t = 11 (1 graph: K6 ∨ C5), t = 12 (4 graphs) and t = 15 (10 graphs, one-to-one with EpsilonPhoenix's attachment bases). Enumerated with SMS and nauty. `check_bases.py` re-checks vertex count, edge window, chi = 9, delta >= 8, omega <= 8, pairwise non-isomorphism and the counts. `SHA256SUMS` holds the file hashes. | VERIFIED_FINITE_RESULT (the counts rest on SMS/nauty enumeration; the per-graph properties are re-checked by `check_bases.py`) |

Format of a base file: `t m u1 v1 u2 v2 ...` (vertices 0..t-1). In the t = 15 files, vertices 0 and 1 are the two
universal vertices (H = K2 ∨ R″).
