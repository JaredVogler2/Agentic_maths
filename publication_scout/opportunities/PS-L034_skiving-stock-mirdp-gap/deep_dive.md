# PS-L034 deep dive: MIRDP gap of the 1D skiving stock problem (2026-10-03)

## 1. Frozen statement
Instance E = (m, l, L, b), l_i, b_i, L positive integers. Packing pattern: a in Z_+^m with l.a >= L. SSP:
z(E) = max sum_j x_j s.t. sum_j a_ij x_j <= b_i, x_j in Z_+ over all packing patterns; z_LP(E) = LP relaxation
(x_j >= 0). Gap Delta(E) = z_LP(E) - z(E) (Martinovic 2020 preprint / 4OR 2022, Definition 2, quoted in
literature/SOURCES.md). MIRDP (Zak 2003, as stated in Martinovic 2020): "Delta_SSP(E) < 2" for all E; per Martinovic
2020 "it is still an open question whether these inequalities hold or not".
Solution: a proof of MIRDP, or an instance with Delta >= 2. Partial results: instances with gap larger than the
largest known gap in print (1.1795, Kartak-Ripatti 2019), certified exactly.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes (metadata) | Zak 2003 ITOR (metadata), Johnson-Rennick-Zak 1997 (metadata) | MIRDP attributed to Zak 2003 |
| strongest current work | partial | Martinovic 2020 preprint (full text); Kartak-Ripatti JOGO 2019 (abstract only, paywalled) | MIRDP open; best gap 1.1795; divisible case < 4/3 |
| papers citing the strongest work | yes (titles) | Semantic Scholar citers of JOGO 2019, Pesquisa Op. 2019, Disc. Optim. 2016 | no larger SSP gap reported by title/metadata |
| exact equations / distinctive numbers | yes | "1.1795", "325/276", "dual gap" web searches | only Kartak-Ripatti sources |
| equivalent formulations / older terminology | partial | "dual bin packing" gap, "bin covering" (not deeply: CS literature studies asymptotic, not additive-constant gaps; UNVERIFIED) | none found |
| recent preprints (24 months) | yes | arXiv API all:skiving; Crossref 2018+ | none on gaps |
| theses / dissertations | no | Strasdat / Martinovic habilitation not checked | open item |
| code and data repositories | partial | web search for instance data of Kartak-Ripatti | none found |
| author pages / errata | partial | TU Dresden publication page appeared in search, not read | open item |
| negative results | yes | none ruling out gaps > 1.1795 | upper bounds only for divisible case (4/3) and residual-instance bounds |
| source posing the question verbatim | yes | Martinovic 2020 preprint, Section 2 (quoted) | MIRDP open |
| competition / AI-assisted preprints | yes (arXiv only) | none found | - |
| "assume already solved" | partial | Pesquisa Op. 2019 full text blocked (HTTP 403); JOGO paywalled | risk: a larger gap might be in those texts |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for MIRDP itself (statement of openness from 2020/2022 plus a citation
sweep with no disproof). The "largest known gap = 1.1795" is the best value found; it carries residual uncertainty
because two key full texts (Pesquisa Op. 2019, JOGO 2019) were not read.

## 3. Feasibility pilot
See LOG.md and work/SEARCH_LEDGER.md. Exact rational column-generation LP + exact IP recursion reproduce both published
gaps of Martinovic 2020 Remark 1 (43/42 and 20/21); independent checker with CP-SAT optimality proof and 16/16 negative
controls rejected.

## 4. Scores
(filled below in Section 5 with the decision)
