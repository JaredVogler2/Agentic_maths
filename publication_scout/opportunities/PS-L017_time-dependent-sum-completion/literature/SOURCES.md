# PS-L017 sources (all accessed 2026-10-04 unless stated)

| id | authors, year, title | venue, DOI/URL | peer reviewed | inspection | relevance |
|---|---|---|---|---|---|
| S1 | S. Gawiejnowicz, W. Kurc (2020), "New results for an open time-dependent scheduling problem" | J. Scheduling 23(6):733-744, doi:10.1007/s10951-020-00662-7; PDF https://d-nb.info/1217407707/34 (CC BY 4.0; local copy `gk2020_CC-BY.pdf`, sha256 fe98043878512626089ffe7e2fb9824418903eda48e3fe896f24c8f8d02137ee; text `gk2020_fulltext_pdftotext.txt`) | yes | full_text | frozen statement, Properties 1-3, Theorems 1-5, Examples 1-5, Table 1, future work; "the time complexity of problem (P) is still unknown" |
| S2 | G. Mosheiov (1991), "V-shaped policies for scheduling deteriorating jobs" | Operations Research 39(6):979-991, doi:10.1287/opre.39.6.979 | yes | metadata (+ IDEAS/HUJI abstract snippet) | origin of (P); Properties 1-3 as quoted in S1 |
| S3 | M. Atsmony, G. Mosheiov (2022), "Minimizing total completion time with linear deterioration: A new lower bound" | Computers & Industrial Engineering 163:107867, doi:10.1016/j.cie.2021.107867 | yes | abstract (HUJI CRIS page) | "The complexity status of these problems has been an open question for the last three decades."; lower bound + heuristic |
| S4 | S. Gawiejnowicz (2020), "A review of four decades of time-dependent scheduling: main results, new topics, and open problems" | J. Scheduling 23(1):3-47, doi:10.1007/s10951-019-00630-w | yes | metadata (closed; Springer IdP redirect) | open-problem list; NOT READ - owner task |
| S5 | S. Gawiejnowicz (2025), "Theory and methodology of time-dependent scheduling: Past, present and future" | EJOR 329(3):719-746, doi:10.1016/j.ejor.2025.05.024 (CC BY-NC-ND per Crossref) | yes | abstract (OpenAlex); ScienceDirect 403/Cloudflare | most recent survey; NOT READ - owner task |
| S6 | S. Gawiejnowicz, W. Gajda (2023), "A note on exact algorithms and heuristics for generation of V- and Λ-shaped sequences" | Computers & Industrial Engineering 178:109081, doi:10.1016/j.cie.2023.109081 | yes | metadata (closed; abstract elided) | cites S1 and S3; may contain heuristic results for (P); NOT READ - owner task |
| S7 | S. Gawiejnowicz, W. Kurc, L. Pankowska (2006), "Analysis of a time-dependent scheduling problem by signatures of deterioration rate sequences" | Discrete Applied Mathematics 154:2150-2166, doi:10.1016/j.dam.2005.04.016 (bronze OA per Semantic Scholar; ScienceDirect blocked) | yes | metadata | signature-based greedy algorithms for (P); possibly results on regular sequences; NOT READ - owner task |
| S8 | M. Kubale, K. M. Ocetkiewicz (2009), "A new optimal algorithm for a time-dependent scheduling problem" | Control and Cybernetics 38:713-721 | yes | snippet (as cited in S1) | O(n log n) special case; condition quoted in S1 |
| S9 | K. M. Ocetkiewicz (2010), "A FPTAS for minimizing total completion time in a single machine time-dependent scheduling problem" | EJOR 203:316-320, doi:10.1016/j.ejor.2009.07.025 | yes | metadata | FPTAS when rates >= u > 0 |
| S10 | K. M. Ocetkiewicz (2013), "Partial dominated schedules and minimizing the total completion time of deteriorating jobs" | Optimization 62:1341-1356 | yes | snippet (as cited in S1) | branch and bound |
| S11 | S. Kubo, K. Makino, S. Sakamoto (2024), "Composition orderings for linear functions and matrix multiplication orderings" | arXiv:2402.10451 | no (preprint) | full_text (pdftotext + grep of intro and theorems) | equivalent-formulation search: Theorem 4(ii) "strongly NP-hard ... m × m matrices with m ≥ 3, even if all matrices are nonnegative ... and upper triangular"; (P) is such a 3x3 instance class, but the theorem does not settle (P); no mention of total completion time |
| S12 | Y. Kawase, K. Makino, K. Seimi (2016), "Optimal composition ordering problems for piecewise linear functions" | arXiv:1601.05480 | no (preprint version) | abstract | composition ordering (makespan-type objective); not (P) |
| S13 | A. Gkikas, D. Letsios, T. Radzik, K. Steinhöfel (2023), "New bounds for time-dependent scheduling with uniform deterioration" | arXiv:2307.00627 | no | abstract | different problem (release times, uniform beta) |
| S14 | W. Skowrońska, S. Gawiejnowicz (2021), "Algorithms generating V-shaped sequences and their applications" | ECCO 2021 abstract, https://ecco2021.euro-online.org/en/papers/1869/ | no | abstract | V-shaped sequence generation (precursor of S6) |

## Searches run
- OpenAlex `cites:` for S1 (7 works), S2 since 2021 (16), S3 (14), S7 since 2021 (1), S9 since 2021 (0): titles screened;
  none claims a resolution of (P).
- Semantic Scholar citations of S1: empty response.
- arXiv API: `all:"time-dependent scheduling"` newest 50; `all:deteriorating AND all:completion` newest 50.
- Web search: "linearly deteriorating" + unit basic + complexity; Gawiejnowicz 2025 survey open problems;
  "p_j(t) = 1 + alpha_j t" V-shaped exact algorithm; Gawiejnowicz-Gajda note.
- Blocked: ScienceDirect (403 Cloudflare) for S5, S6, S7; Springer IdP for S4; Elsevier API (needs key);
  iwdsp2021.wmi.amu.edu.pl (connection reset; workshop slides by S. Gawiejnowicz, URL
  https://iwdsp2021.wmi.amu.edu.pl/wp-content/uploads/2021/07/iwdsp2021-ws-sg.pdf).

UNVERIFIED_FROM_MEMORY: none of the scout's descriptions of S8-S10 beyond what S1 quotes were re-read.

## Added 2026-10-04 by salvage run claude/jolly-faraday-yp0iq0 (from the q88f9i red-team report, not re-read by the salvage run)
| id | source | where | inspection (by the red team) | relevance |
|---|---|---|---|---|
| S11 | K. M. Ocetkiewicz (2009), "Algorytm branch-and-bound dla pewnego problemu szeregowania zadań uwarunkowanych czasowo", Automatyka (AGH) 13(2):521-529, ISSN 1429-3447 | repo.agh.edu.pl handle AGH/46146; PDF sha256 5fee72c5b457e83f210745c0c7aaa7ec117ed15a65f0efea086436feee304318 (per red team) | full text (Polish, pdftotext), accessed 2026-10-04 by the red team | swap identity eq. (6) generalises Lemma L1's identity; dominance rule gives P4 when c_1 >= 1/alpha_min; closest prior art for L1 (PARTIAL_PRIOR_ART); constants of the second condition garbled in extraction (UNVERIFIED) |
