# PS-L037 sources (accessed 2026-10-04 unless stated)

PDFs were downloaded to scratch for reading and are not committed (license). SHA-256 of the files read:
2609.24878v1 cbee474f4e28a274dc71f480cc185802a9d06e695f90a633843edd73355d6a6b; 2411.12385v3
9e7d66d4d44ef8b16738ba23a9308b5f2be39b6d76f5fa3cb89ea9d81ff901d4.

| id | source | inspection | peer reviewed | relevance |
|---|---|---|---|---|
| S1 | C. Ickstadt, T. Theobald, B. von Stengel, "Equilibrium Numbers in Non-Square Bimatrix Games", arXiv:2609.24878v1 (21 Sep 2026; only v1 exists on 2026-10-04) | full_text | no | strongest current work: 3xn settled, 4x5 = 17 (Thm 9), 4xn/6xn cyclic constructions optimal within dual-cyclic pairs (Thms 10, 11), Conjectures 15/16 |
| S2 | C. Ickstadt, T. Theobald, B. von Stengel, "A Stable-Set Bound and Maximal Numbers of Nash Equilibria in Bimatrix Games", arXiv:2411.12385v3 (22 Sep 2025); Math. Oper. Res., doi:10.1287/moor.2024.0809 | full_text (arXiv v3) | yes | Theorem 3 (stable-set bound) with proof; 5x5 = 31 |
| S3 | M. Firsching, "Realizability and inscribability for simplicial polytopes via nonlinear optimization", Math. Program. 166 (2017) 273-295, arXiv:1508.02531v2 | full_text (arXiv) | yes | "There are precisely 162 004 distinct combinatorial types of simplicial 4-polytopes with 10 vertices" (Table 3 / item i); data used here |
| S4 | Firsching data repository github.com/mo271/polytope-data release v1.0, files polytopalsimplicialspheres{8,9,10}_4 (via firsching.ch/polytopes) | data, full | n/a | rational realizations: 37, 1142, 162004 lines (hashes in work/A2_stable_set_4x6/data_manifest.sha256) |
| S5 | B. von Stengel, "New maximal numbers of equilibria in bimatrix games", Discrete Comput. Geom. 21 (1999) 557-568 | UNVERIFIED_FROM_MEMORY (only as cited in S1) | yes | 6x6 game with 75 equilibria |
| S6 | Keiding 1997 (GEB 21), McLennan-Park 1999 (GEB 26), Quint-Shubik 1994/1997 | as cited in S1 only | yes | 4x4 = 15; Quint-Shubik bound (n^2+5n+2)/2 for 4xn |
| S7 | arXiv API search abs:"Nash equilibria" AND abs:bimatrix, newest 12 (to 2026-10-04) | metadata | - | nothing after S1 on equilibrium numbers |
| S8 | WebSearch "maximum number Nash equilibria 4 x 6 bimatrix game nondegenerate 29" | snippet | - | no source stating the 4x6 maximum |

## Key verbatim quotes (S1)
- "Generic 4 × 5 games are shown to have at most 17 equilibria, using computer calculations with existing datasets for all combinatorial types of the relevant polytopes." (abstract)
- Theorem 9: "The maximum number of Nash equilibria in a nondegenerate 4 × 5 game is 17."
- Proof of Thm 9: "Among all 1142 types of simple 4-polytopes with 9 facets, the maximum of the stable-set bounds according to Theorem 3 has been found to be 20. There are 39 types where the stable-set bound gives 20."
- §5.1: "For 4 × 𝑛 games, Theorem 1 shows that they can have at most [C(n+2,2)+C(n+1,1)] = (𝑛² + 5𝑛 + 4)/2 many equilibria." and (16): σ(2,k)+σ(1,k−1) = "𝑛²/2 + 2𝑛" for n = 2k.
- Theorem 10: "For a 4 × 𝑛 game with even 𝑛 where 𝑃 and 𝑄 in (1) are dual cyclic polytopes, the swap permutation (10) for the labels of 𝑄 gives the maximum number of equilibria."
- After Thm 10: "One may therefore conjecture that Theorem 10 describes games with the maximum possible number of equilibria. However, this conjecture is near-impossible to prove when considering all dual-neighborly polytopes because they are extremely numerous".
- Theorem 11 remark: "It gives rise to 76 equilibria in a 6 × 6 game; each polytope has 112 vertices." (76 includes the artificial equilibrium, i.e. 75 Nash equilibria.)
- Conjecture 16: "Consider nondegenerate 𝑑 × 𝑛 games for any even 𝑑 and 𝑛. Then the maximum number of equilibria is obtained for dual cyclic polytopes 𝑃 and 𝑄 with 𝑄 labeled with the swap permutation 𝜋 in (10)."
- "they are by far too numerous to collect any computational evidence to support Conjecture 16."
- Theorem 3 (S1 p.10, = S2 Thm 3): "Let 𝐺 be the graph of 𝑃 and 𝑆1 and 𝑆2 be two disjoint stable sets of 𝐺 of equal size |𝑆1|, and let this size be maximal among all such pairs. Then the game has at most 2|𝑆1| equilibria."
