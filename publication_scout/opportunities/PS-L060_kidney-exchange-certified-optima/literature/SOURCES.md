# PS-L060 sources

All accessed 2026-10-03 unless stated. Inspection levels: full text / abstract / metadata / snippet. Nothing
copyrighted is committed (the paper PDF, the instance zip and the Petris xlsx were kept in /tmp only; the instance
data are CC BY 4.0 but 24 MB, so only checksums are committed).

| # | source | venue / id | peer reviewed | inspection | relevance |
|---|---|---|---|---|---|
| S1 | Barkel M., Colley R., Delorme M., Manlove D., Pettersson W. "Operational research approaches and mathematical models for kidney exchange: A literature survey and empirical evaluation" | arXiv:2504.04091v2 (31 Aug 2025); EJOR 331 (2026) 325-350, DOI 10.1016/j.ejor.2025.08.059 (journal metadata via Crossref) | yes (EJOR) | full text of arXiv v2 (PDF via pdftotext: Sec. 3.1 definitions, Sec. 4.1-4.3, App. J/Table 10 read; table layout partly garbled) | the benchmark; defines KE-Opt, K/L conventions, instance set, 3600 s single-thread Gurobi runs; states "Some instances remain unsolved, in particular weighted instances with many RDPs, few NDDs and/or high maximum cycle or chain length limits" (Sec. 4.3) |
| S2 | Instances: University of Glasgow Enlighten research data, record 1878 | DOI 10.5525/gla.researchdata.1878, `KEP_Survey_Experimentation_Instances.zip` (24,079,162 bytes, sha256 9067f8d4...; 180 JSON graphs + README) | n/a | downloaded in full; README read | the 180 compatibility graphs; x {K} x {L} x {weighted} = 4,320 instances. CC BY 4.0 per S1 |
| S3 | KEPSurvey code (Barkel et al.) | Zenodo DOI 10.5281/zenodo.14905243, licence GPL-3.0-or-later | n/a | README.md, main.cpp read in full; readInstance() in main_functions.cpp read | confirms weights = JSON `score` (1..90 in the files), arcs to tau weight 0, unweighted = all real arcs weight 1 |
| S4 | Results web app (R Shiny) | https://www.optimalmatching.com/kep-survey-2025/ | n/a | queried programmatically over its websocket (same messages a browser sends) for all 432 parameter groups ("Number solved optimally") and for LP value / LP gap on 5 groups | the only public source of results; resolution is a 10-instance group, not a single instance |
| S5 | Petris M., Archetti C., Cattaruzza D., Ogier M., Semet F. "A Branch-Price-and-Cut Algorithm for the Kidney Exchange Problem" | INFORMS J. Computing (2025), DOI 10.1287/ijoc.2024.0664; code/data github.com/INFORMSJoC/2024.0664 (MIT) | yes | abstract (Semantic Scholar API); repository README; `KEP_detailed_results.xlsx` inspected (sheets PrefLib, Pansart2022, Delorme2023_#TR, Delorme2023_MB, KEP_hard) | strongest 2025 exact method found; NOT among S1's 49 methods; tested on Delorme2023 (same generator family) and new KEP_hard instances; its BPC leaves many weighted instances with 400-1000 pairs unsolved (e.g. Delorme2023_MB: 400 pairs, K = 5..8: 0/20 solved per K) |
| S6 | Riascos-Álvarez L.C., Bodur M., Aleman D.M. "A Branch-and-Price Algorithm Enhanced by Decision Diagrams for the Kidney Exchange Problem" | arXiv:2009.13715; MSOM (2024) DOI 10.1287/msom.2022.0192 | yes | snippet (search result); not re-read | = BP-MDD in S1 (tested; 931/2160 unweighted, 828/2160 weighted solved) |
| S7 | Arslan A.N., Omer J., Yan F. "KidneyExchange.jl: a Julia package for solving the kidney exchange problem with branch-and-price" | Math. Prog. Computation (2024), DOI 10.1007/s12532-023-00251-7 | yes | metadata (S5 readme, search result) | = JL-BNP / JL-BNP-PICEF in S1 |
| S8 | Delorme M., García S., Gondzio J., Kalcsics J., Manlove D., Pettersson W., Trimble J. "Improved instance generation for kidney exchange programmes" | Computers & OR 141 (2022) 105707 | yes | metadata (S3 README) | generator ("SplitPRA BandXMatch PRA0" profile) used for S2 |
| S9 | Delorme M., Manlove D., Smeets T. "Half-cycle: a new formulation for modelling kidney exchange problems" | Oper. Res. Letters (2023), DOI 10.1016/j.orl.2023.02.009 | yes | metadata (S5 xlsx readme) | HCF-CYCLE; its instances are re-used by S5 |
| S10 | Delorme M., Liu W., Manlove D. "Mathematical Models and Exact Algorithms for Kidney Exchange Problems with Immunosuppressants" | INFORMS J. Computing (2025), DOI 10.1287/ijoc.2024.1071 | yes | metadata (S2 citation list) | cites S1; different problem variant |
| S11 | Semantic Scholar forward citations of S1 (6 citing works) | API, arXiv:2504.04091 | - | metadata | none re-solves S1's instances: Nau et al. (Decision Analytics 2026, fairness), Ashlagi & Roth (Annu. Rev. Econ. 2026), van de Laar et al. (Kidney Int. Rep. 2026, review), S10, Peralta Clarke et al. arXiv:2510.14013 (equity), Benedek et al. (AAMAS) |
| S12 | Semantic Scholar forward citations of S6 (2025-2026 subset) | API | - | metadata | S5; "DD-suite" arXiv:2608.10957 (2026, decision-diagram package); "An Algorithm Based on Connectivity Properties for Finding Cycles and Paths on Kidney Exchange Compatibility Graphs" (Computation 13(5) 110, 2025) - none closes S1 instances by title/venue |
| S13 | arXiv listing, abs:kidney AND abs:exchange, newest 60 (to 2026-09-17) | export.arxiv.org API | - | metadata; abstracts of 2603.18471 (Tian & Xiao, FPT) and 2605.20070 (Chang, Khare, Shmoys, fairness) read | no 2025-2026 preprint on exact solution of S1's benchmark |
| S14 | Banik A., Bhore S., Dey P., Sahu A. "Kidney Exchange: Faster Parameterized Algorithms and Tighter Lower Bounds" | arXiv:2512.24037 | no | metadata (title) | parameterized complexity, not benchmark solving |
| S15 | Dickerson J.P., Manlove D.F., Plaut B., Sandholm T., Trimble J. "Position-indexed formulations for kidney exchange", ACM EC 2016 | - | yes | UNVERIFIED_FROM_MEMORY | origin of PIEF / PICEF formulations implemented here |
| S16 | Lam E., Mak-Hau V. "Branch-and-cut-and-price for the cardinality-constrained multi-cycle problem in kidney exchange", Computers & OR (2020) | - | yes | UNVERIFIED_FROM_MEMORY (not searched) | cycles-only BCP; not in S1's tests |

Blocked / failed access (2026-10-03): OpenAlex API returned "Rate limit exceeded ... daily budget shared by everyone on
your network's IP address" (no API key), so OpenAlex forward-citation search was not possible; Semantic Scholar was
used instead and itself returned HTTP 429 on some calls. GitHub search API is blocked for this session (repository-
scoped tokens), so a GitHub-wide search for re-uses of the instance set was not possible; raw.githubusercontent.com
worked for named repositories. The EJOR full text (ScienceDirect) was not opened; the arXiv v2 was used.

## Red-team novelty attack (2026-10-03)
- **Manlove publication list**, https://www.dcs.gla.ac.uk/~davidm/publications.html: page fetched (summary level).
  The 2025-2026 kidney-exchange entries are S1, S10, two German-programme policy papers, a Transplantation review and
  an EC'25 complexity paper. None re-solves S1's instances.
- **Semantic Scholar citations of arXiv:2504.04091** (API, metadata): same 6 citing works as S11.
- **OpenAlex** `doi:10.1016/j.ejor.2025.08.059` resolves to W4413984369, with cited_by_count = 2 (metadata). The
  `cites:` filter was rate-limited again.
- **arXiv API**, newest 12 abstracts matching kidney AND exchange (titles and dates only): no exact-benchmark preprint.
- **Web searches** (extended): "Barkel Colley Delorme Manlove Pettersson instances unsolved weighted";
  "10.5525/gla.researchdata.1878"; "Barkel Tilburg PhD dissertation kidney exchange"; 2026 branch-and-price kidney
  exchange at 1000 pairs. No thesis and no re-solve was found (snippet level).
