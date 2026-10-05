# PS-L012 sources (accessed 2026-10-04 unless stated)

Hashes are of the PDFs as downloaded to the session scratchpad (full texts not committed: copyright).

| # | source | inspection | peer reviewed | relevance |
|---|---|---|---|---|
| S1 | J. Sgall, "On-line scheduling — a survey", in Fiat & Woeginger (eds.), Online Algorithms: The State of the Art, LNCS 1442, Springer 1998, 196–231. Author copy https://iuuk.mff.cuni.cz/~sgall/ps/schsurv.pdf (sha256 d34c83d2…7d87) | full text (pdftotext) | yes | Table 1: deterministic LB/UB for m = 4..7: 1.7310/1.7333, 1.7462/1.7708, 1.7730/1.8000, 1.7910/1.8229; "The other lower bounds for small m are due to [17]" = Chen–van Vliet–Woeginger 1994; notes Chandrasekaran's claimed sqrt3 for m = 4 |
| S2 | N. Megow, A. Wiese, "Competitive-ratio approximation schemes for minimizing the makespan in the online-list model", arXiv:1303.1912 | full text | unknown (arXiv) | Sec. 1.1 quote: "ρ∗(4) ∈ [1.732, 1.733], ρ∗(5) ∈ [1.770, 1.746], ρ∗(6) ∈ [1.8, 1.773], . . . , ρ∗ ∈ [1.88, 1.9201]" (intervals for m = 5, 6 printed upper-first); no new small-m computation |
| S3 | D. Dwibedy, R. Mohanty, arXiv:2001.04698 (SIGACT News 53(2) 2022 version not read) | full text (arXiv v1) | arXiv v1 no | Table 4 lists only Faigle 1.707 (m ≥ 4), R–C sqrt3−ε (m = 4), general-m bounds; no m = 5..7 entries |
| S4 | L. Chen, D. Ye, G. Zhang, arXiv:1302.3946 (APJOR 2015 version not read) | full text | arXiv | "better algorithms exist for m = 4, 5, 6, 7, see [10] [16] [22]" ([10] = CvVW 1994, [22] = Rudin–Chandrasekaran 2003) |
| S5 | Z. Huang, N. Kang, Z. G. Tang, X. Wu, Y. Zhang, arXiv:1806.02207 (APPROX 2018) | full text (grep of sec. 1) | yes | m = 4: UB 1.7333 (Chen et al. 1994a), LB 1.7321 (Rudin–Chandrasekaran 2003) |
| S6 | O. Braun, F. Chung, R. L. Graham, "Lower bounds for online scheduling on four processors", J. Sched. 28(5):529–544, 2025, doi:10.1007/s10951-025-00843-2 (CC BY 4.0) | abstract + reference list (Crossref API); full text blocked (Springer bot wall) | yes | asymptotic sqrt3 for m = 4 (with additive 2 − sqrt3); cites CvVW 1994, R–C 2003, Rudin thesis 2001, Tan–Li 2015; does not cite Gormley et al. |
| S7 | B. Chen, A. van Vliet, G. J. Woeginger, "New lower and upper bounds for on-line scheduling", Oper. Res. Lett. 16 (1994) 221–230, doi:10.1016/0167-6377(94)90071-X | metadata + abstract (search snippet); ScienceDirect 403; WRAP has no full text | yes | origin of the m = 5, 6, 7 lower bounds per S1; abstract: "for m=4 ... almost matching upper and lower bounds" |
| S8 | J. F. Rudin III, R. Chandrasekaran, "Improved bounds for the online scheduling problem", SIAM J. Comput. 32 (2003) 717–735 | metadata only (ACM DL 403) | yes | sqrt3 LB for m = 4; S2 citation list (108 citing works) scanned by title |
| S9 | J. F. Rudin III, PhD thesis, UT Dallas 2001 | metadata only | thesis | 1.88 general LB; whether it contains m = 5..7 bounds: UNKNOWN (not accessible) |
| S10 | Z. Tan, R. Li, "Pseudo lower bounds for online parallel machine scheduling", Oper. Res. Lett. 43 (2015) 489–494, doi:10.1016/j.orl.2015.07.002 | snippet only (search engine summary); ScienceDirect 403 | yes | per snippet: pseudo lower bounds (best ratio provable with three standard OPT lower bounds) "match the competitive ratio of the current best algorithm when m=4,5,6" — i.e. the UBs 1.7333/1.7708/1.8 are at the limit of standard analysis. UNVERIFIED wording |
| S11 | T. Gormley, N. Reingold, E. Torng, J. Westbrook, "Generating adversaries for request-answer games", SODA 2000, 564–565 | metadata (via S3 bibliography) | yes (2-page abstract) | computer-generated adversary for general m (1.853, m ≥ 80); whether small-m values were computed: UNVERIFIED_FROM_MEMORY/unknown |
| S12 | Semantic Scholar citations of S8 (API, 2026-10-04): 108 citing works, titles 2003–2026 listed | metadata | — | no title indicates a new deterministic small-m (m = 5..7) lower or upper bound for P||Cmax online-list after 2003 except S6 (m = 4) |
| S13 | PS-L007 folder (this repo), STATUS.md | full | — | same computational pattern (bin stretching); from-scratch minimax hit a memory wall; competitors' edge is software |

Searches run (WebSearch, 2026-10-04): "online scheduling identical machines lower bound competitive ratio m=5 m=6 1.746 1.773";
"computer search adversary lower bound online makespan scheduling small number of machines arXiv 2023 2024 2025";
"deterministic online scheduling five machines OR six machines makespan lower bound"; numeric strings "1.7333" "1.7708"
"1.7462"/"1.7310"; Böhm/Simon/Lieskovský/Tichý + online scheduling makespan; arXiv API abs:"online scheduling" AND
makespan AND "lower bound" (newest first; nothing relevant after 2023). OpenAlex rate-limited (not used).
