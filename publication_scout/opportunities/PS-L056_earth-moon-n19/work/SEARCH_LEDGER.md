# Search ledger (PS-L056)

| date | attack | what was searched | parameters | outcome | CPU |
|---|---|---|---|---|---|
| 2026-09-24 | A1 lazy CEGAR, attachment bases (`src/p03/attach*.py`) | t = 11, 12, 15 attachments | lazy colour cuts | did not converge | hours |
| 2026-10-02 | A3 three-level exact enumeration (`src/p03/leaf16/`) | leaf 16 | geng/SMS + exact partition clauses | 0 survivors (F01) | ~3 h |
| 2026-10-02 | SMS on leaf 11 (`src/p03/leaf11/leaf11_sms.py strong`) | 19-vertex G with fixed K6 v C5 | SMS, lazy chromatic cuts | no answer after 5 h, stopped | 5 h |
| 2026-10-03 | A4 case split + exact colouring clauses (`work/A4_leaf11_exact/`) | leaf 11: all 299 orbits of G[W u I] (S5 x S3), 88 cross-edge variables each | CaDiCaL 1.5.3 via PySAT, K6 column lex + twin-row lex | see LOG / F02 | see LOG |
| 2026-10-03 | independent CEGAR (`verification/leaf11_cegar_verify.py`) | same cases | Glucose4 master + DSATUR oracle + networkx K9 test | see LOG / F02 | see LOG |
| 2026-10-03 | DRAT certificates (`work/A4_leaf11_exact/drat_case.py`) | same CNFs as A4 | CaDiCaL (git c607304) + drat-trim | see LOG / F02 | see LOG |
| 2026-10-03 | positive controls | case 0 with K9-freeness dropped and edge budget +10 | solve.py --dropk9 --slack 10 | SAT; 3 graphs, each confirmed 10-chromatic by check_models.py | < 1 min |
