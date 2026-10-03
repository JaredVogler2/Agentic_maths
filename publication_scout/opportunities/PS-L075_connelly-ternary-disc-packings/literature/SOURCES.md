# PS-L075 sources (all accessed 2026-10-03; downloads kept in /tmp/l075, not committed)

| # | authors, year | title | venue / id | peer reviewed | inspection level | relevance |
|---|---|---|---|---|---|---|
| S1 | T. Fernique, D. Pchelina, 2023 | When Ternary Triangulated Disc Packings Are Densest: Examples, Counter-Examples and Techniques | SoCG 2023, LIPIcs 258, 32:1-32:17, doi:10.4230/LIPIcs.SoCG.2023.32 (CC BY 4.0) | yes | full text (pdftotext; Sec. 1-1.3 read, Theorem 4 quoted) | statement of Connelly's conjecture (Conj. 3), 164/149 cases, Theorem 4 (16 + 15 proven, 40 counterexamples) |
| S2 | T. Fernique, D. Pchelina, 2022 | Density of triangulated ternary disc packings | arXiv:2211.02905v1 (only version, 5 Nov 2022) | no (full version of S1) | full text (pdftotext; counterexample section grepped: "40 counter examples") | same as S1 |
| S3 | D. Pchelina, 2023 | Density of Disc and Sphere Packings: Theoretical and Computational Aspects of Local Density Approach (PhD thesis, Univ. Sorbonne Paris Nord, defended 26 Oct 2023) | https://perso.ens-lyon.fr/daria.pchelina/PhD_thesis.pdf | thesis | full text of Ch. 3 opening, Sec. 3.6, App. 3.B headings, Ch. 5.1 read | Thm 3.1 (16+16), Thm 3.2 (45 counterexamples, list), Sec. 5.1 lists of the 72 open cases (18 two-corona, 50 empty-polytope, 4 "mysterious"); App. 3.B: counterexamples grouped by source binary packing b1, b3-b9, bA, bB (none from b2) |
| S4 | D. Pchelina, 2026 | Optimal packings of coins and oranges | Pittsburgh Interdisciplinary Mathematics Review 4 (2026) 18-55, https://pimr.pitt.edu/pimr/article/view/66 (CC BY 4.0) | journal (student-run review) | full text Sec. 3.3-3.4 read | "the conjecture is false: there are at least 45 counterexamples"; reproduces the case-73 example (0.924545 > 0.920565) |
| S5 | T. Fernique, 2022 | Density of binary disc packings: lower and upper bounds | Experimental Mathematics (2022); arXiv:2107.14079v3; ancillary lower_bound.sage (sha256 d6c88c3e...56f7) | yes | full text Sec. 1-2 read; ancillary file read in full | binary flip-and-flow flows incl. the b2 flows r9<->r2 and r2<->1 used in F01 |
| S6 | T. Fernique, A. Hashemi, O. Sizova, 2021 | Compact packings of the plane with three sizes of discs | Discrete Comput. Geom. 66 (2021); arXiv:1808.10677 (French version v2 read) | yes | first pages (metadata + intro) | the 164 cases and their numbering |
| S2J | T. Fernique, D. Pchelina, 2023 | Density of triangulated ternary disc packings (journal version of S2) | Computational Geometry 115 (Dec 2023) 102032, doi:10.1016/j.comgeo.2023.102032 | yes | metadata only (Crossref/OpenAlex; ScienceDirect 403), added by red team 2026-10-03 | counterexample list not yet read; required before ladder 8 |
| S7 | T. Fernique, 2025 | Packing unequal disks in the Euclidean plane (survey) | Computational Geometry 124-125 (2025) 102134, doi:10.1016/j.comgeo.2024.102134; arXiv:2305.12919 | yes | full text density section read | states "40 such cases ... 75 open cases"; suggests ternary flip-and-flow lower bounds as future work |
| S8 | T. Fernique, D. Pchelina, 2021 | Compact Packings are not always the Densest | arXiv:2104.12458 | no | metadata (title/authors/date) | first counterexample (case 110) |
| S9 | T. Fernique, 2019 | A densest ternary circle packing in the plane | arXiv:1912.02297 | - | first page | case 53 context |
| S10 | R. Connelly, S. Gortler, 2021 | Packing disks by flipping and flowing | Discrete Comput. Geom. (2021) | yes | UNVERIFIED_FROM_MEMORY (cited in S3, not opened) | flip-and-flow method |
| D1 | D. Pchelina | ternary_triangulated_disc_packings (SageMath code + cases.csv) | https://github.com/tooticki/ternary_triangulated_disc_packings, commit 9c0e7249 (18 Jul 2023); no licence file | - | read in full: c/search_for_denser_bin.sage, c/library/*.sage; cases.csv sha256 90c7514d...820b | the case data used everywhere here; the b2 deformation formulas in c/search_for_denser_bin.sage give 0.5999 at r = r2 instead of 0.9116 (see F01) |

Forward-citation checks (2026-10-03): Semantic Scholar citations of arXiv:2211.02905 -> S4 (2026), "On dense tetrahedra in binary sphere packings" (2025, 3D), two 2023 unequal-disk/algorithm papers, S7, S1; of arXiv:2107.14079 -> S4, a 2025 hard-disk simulation paper, a 2026 chemistry paper, S7, S2. OpenAlex: S1 has 1 citation. arXiv API searches ("disc packings", "Connelly conjecture", ternary+packing+density, au:Pchelina) sorted by date: nothing after S4 on ternary disc packings. Web search (extended) "ternary disc packings Connelly conjecture counterexamples 2025 2026": only S1-S2, S5, S7, S8.

## Addendum 2026-10-03 (novelty re-audit, run claude/jolly-faraday-8pbn9a; all accessed 2026-10-03)
Details and sha256 prefixes are in `NOVELTY_REAUDIT_2026-10-03.md` §4.

| # | source | inspection level | relevance |
|---|---|---|---|
| S2J | update: CG 115 (2023) 102032 | still metadata only. Abstract seen at search-snippet level ("40 pairs"). ScienceDirect and SSRN 4372746 return 403; no HAL or arXiv v2 copy | owner task O1 |
| S3h | thesis, HAL tel-04550154 (same text as S3) | full text: footnote 6, Thm 3.2, §3.6, App. 3.B, §5.1 | footnote 6: the journal version of these results is [FP23a]. The 45 counterexamples exclude 78 and 123 |
| S11 | R. Connelly, Z. Zhang, "Rigidity of Circle Packings with Flexible Radii", DCG (2025) doi:10.1007/s00454-025-00776-9; arXiv:2206.07165v5 | full text, grepped | cites CG 115 only for the 3-size ratio record q ≈ 0.651 |
| T1-T4 | Pchelina slides: SIESTE (Oct 2024), popular talk (Nov 2024), course cr10 (Dec 2025), JCB 2026 (Feb 2026) | full text (pdftotext) | all say "45 counter examples"; no b2-derived example |
| S12 | T. Fernique, arXiv:2606.28415 (2026) | abstract | unrelated (footballs) |
