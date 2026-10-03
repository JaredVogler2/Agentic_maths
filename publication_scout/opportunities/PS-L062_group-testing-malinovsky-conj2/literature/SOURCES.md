# PS-L062 sources (accessed 2026-10-03)

PDFs were downloaded for reading only and are not stored here; SHA-256 in `pdf_SHA256SUMS`.

| # | source | URL | inspection | relevance |
|---|---|---|---|---|
| S1 | Y. Malinovsky, "Conjectures on optimal nested generalized group testing algorithm", arXiv:1805.01345v3 (27 Feb 2020); Appl. Stoch. Models Bus. Ind. 36 (2020) 1029-1036 (venue per S2's reference list) | https://arxiv.org/pdf/1805.01345 | full text (arXiv v3; published version not read) | Poses Conjecture 2 (p.12); nested class definition (p.3); GPTA Def. 1 (p.9); Example 1 / Table 1 (baseline); states only Conjecture 1 was checked empirically. |
| S2 | Y. Malinovsky, V. Skorniakov, "The Optimality of a Nested Generalized Pairwise Group Testing Procedure", arXiv:2506.15797v1 (18 Jun 2025); IEEE Trans. Inf. Theory 72 (2026) 1142-1148, doi:10.1109/TIT.2025.3647637 | https://arxiv.org/pdf/2506.15797 | full text (arXiv v1, only version on arXiv as of 2026-10-03); published version: Crossref metadata only | Proves Conjecture 1; Comment 1(a): "Conjecture 2 remains open". |
| S3 | Y. Malinovsky, P. S. Albert, "Nested Group Testing Procedures for Screening", arXiv:2102.03652 (Wiley StatsRef 2021) | https://arxiv.org/pdf/2102.03652 | full text grepped for "conjecture"/"pairwise" | No statement on Conjecture 2. |
| S4 | V. Skorniakov, "On the Optimal Nested Ordered Algorithm", Methodol. Comput. Appl. Probab. 27 (2025), doi:10.1007/s11009-025-10211-4 | https://link.springer.com/article/10.1007/s11009-025-10211-4 | metadata (Crossref, Semantic Scholar); paywalled | Ordered (order-preserving) DP, O(n^2) per S2. Gap: not read. |
| S5 | Y. Malinovsky, P. S. Albert, "Group Testing Procedures for Screening: Probabilistic Model", International Encyclopedia of Statistical Science (2025) 1090-1095, doi:10.1007/978-3-662-69359-9_262 | Springer | metadata only | Could restate status of Conjecture 2. Gap: not read. |
| S6 | U. Cizikoviene, V. Skorniakov, "On the optimal pairwise group testing algorithm", Braz. J. Probab. Stat. 38 (2024) 253-265, arXiv:2207.10331 | https://arxiv.org/pdf/2207.10331 | metadata (citation list) | Homogeneous pairwise algorithm moments; not about Conjecture 2. |
| S7 | Semantic Scholar citations API for arXiv:2506.15797 and arXiv:1805.01345 | api.semanticscholar.org | metadata | Citers listed in deep_dive.md §2; none claims Conjecture 2 resolved. |
| S8 | WebSearch (standard/extended) x3, 2026-10-03: "Malinovsky generalized pairwise testing algorithm conjecture optimal nested group testing 2026"; "generalized group testing nested optimal order heterogeneous probabilities 2025 OR 2026 arXiv Skorniakov"; "counterexample pairwise testing nested group testing heterogeneous ... Malinovsky conjecture" | - | snippet | Nothing beyond S1-S6; a UMBC repository record (mdsoar.org) of S2 exists but returned HTTP 400. |

Known only through S1/S2 restatements (UNVERIFIED_FROM_MEMORY as to exact wording of originals): Sobel-Groll 1959,
Sobel 1960, Ungar 1960, Hwang 1976, Kurtz-Sidi 1988, Yao-Hwang 1988a,b, 1990.

Gaps before any novelty claim: S2 published text, S4, S5; MathSciNet/zbMATH (human-only); Vilnius theses.

## Additions 2026-10-03 (novelty re-audit and statement-fidelity pass; see NOVELTY_REAUDIT_2026-10-03.md)

Rows S1-S8 above are kept unchanged. New PDFs were downloaded to the agent scratchpad for reading only; their
SHA-256 hashes are appended to `pdf_SHA256SUMS`.

| # | source | URL | inspection (2026-10-03) | relevance |
|---|---|---|---|---|
| S9 | Malinovsky, arXiv:1805.01345**v1** (3 May 2018) | https://arxiv.org/pdf/1805.01345v1 | full text | Conj. 2 in "unique ... iff" form; claims "empirically verified for N <= 10" (later withdrawn); Def. 1 "fixed order", returned unit "forms a new testing order Ij2, I3, ..., IN". Table 1 GPTA column differs from v2/v3 (e.g. order 9: 3.8270 vs 3.8449). |
| S10 | Malinovsky, arXiv:1805.01345**v2** (12 Sep 2018) | https://arxiv.org/pdf/1805.01345v2 | full text | Same Conj. 2 wording as v1; N <= 10 verification sentence deleted; Table 1 corrected. |
| S11 | S1 published version: Appl. Stoch. Models Bus. Ind. 36(6) (2020) 1029-1036, doi:10.1002/asmb.2555 (published 22 Jul 2020) | https://onlinelibrary.wiley.com/doi/abs/10.1002/asmb.2555 | abstract only (Crossref publisher deposit); Wiley PDF/full text HTTP 403 | Abstract (b) wording = v3 abstract in substance; "only able to empirically verify the first one". Body not read. |
| S12 | UMBC MDSOAR record of S1 (hdl 11603/36919), file 1805.01345v3.pdf | https://mdsoar.org/items/569877b3-d006-4dea-8fd7-63619afc258c | full text (= arXiv v3 + cover page; diffed) | Labels v3 "pre-peer reviewed version" although v3 thanks AE and reviewers. No new content. |
| S13 | UMBC MDSOAR record of S2 (hdl 11603/39260), file 2506.pdf (20 pp., modified 2026-09-01) | https://mdsoar.org/items/60838cf3-bcd8-49d9-a90c-fc76e5efc32a | full text (= arXiv v1 + IEEE copyright cover; diffed) | The published IEEE text is NOT in the repository; Comment 1(a) "Conjecture 2 remains open" is in this archived copy. |
| S14 | S2 published abstract, IEEE TIT 72(2) 1142-1148 | Semantic Scholar API (publisher abstract); https://ieeexplore.ieee.org/document/11313606 returns HTTP 418 | abstract only | Abstract = arXiv v1 in substance (order-preserving conjecture confirmed). Body not read. |
| S15 | S4 Skorniakov MCAP 27 (2025) article 83, published 24 Oct 2025 | https://link.springer.com/article/10.1007/s11009-025-10211-4 | abstract + public preview via WebFetch (summary; curl hits JS challenge); OpenAlex oa_status closed | Abstract: Kurtz-Sidi ONO procedure, Hwang (1973) tree approach O(n^2 ln n). Cites Malinovsky 2020 for Result 1 generalisation (per WebFetch). Nothing on Conjecture 2 visible. |
| S16 | S5 Malinovsky and Albert, Int. Encycl. Stat. Sci. (2025) 1090-1095 (public-domain typeset PDF at MDSOAR hdl 11603/39532) | https://mdsoar.org/items/3a557ad5-0c94-46a1-ad21-fa81b59c0721 | **full text** | Cites Malinovsky 2020 only in a GGTP literature list; no statement on Conjecture 2 or GPTA. |
| S17 | U. Čižikovienė, "Investigations of Binomial Group Testing Models", PhD thesis, Vilnius University 2025, doi:10.15388/vu.thesis.723 (supervisor V. Skorniakov; defence scheduled 27 Jan 2025) | https://epublications.vu.lt/object/elaba:219073698/219073698.pdf | full text grepped + passages read | Calls "the generalized PT optimality conjecture stated in [Malinovsky 2020]" unresolved. |
| S18 | Čižikovienė and Skorniakov, arXiv:2207.10331 (BJPS 38 (2024) 253-265) | https://arxiv.org/pdf/2207.10331 | full text grepped | Same "unresolved conjectures" sentence; homogeneous PTA only. Upgrades S6 from metadata. |
| S19 | Čižikovienė and Skorniakov, "On a Couple of Unresolved Group Testing Conjectures", arXiv:2101.04729v2 | https://arxiv.org/pdf/2101.04729 | grepped | About MD/Sterrett conjectures; no mention of Malinovsky 2020 / GPTA. |
| S20 | "Application-oriented mathematical algorithms for group testing", arXiv:2005.02388 (medRxiv 2020) | https://arxiv.org/pdf/2005.02388 | grepped + passage read | Cites Malinovsky 2020; homogeneous pairwise procedure with return of sample 2 to the unexamined list; conjectures optimality for 27% < P < 38% (homogeneous). Not about heterogeneous order. |
| S21 | Y. Malinovsky home page and CV dated 23 Jan 2026 | https://yaakovmalinovsky.github.io/ | read (HTML + CV PDF grepped) | No group-testing paper after TIT 2026, no erratum, no submitted GT paper. |
| S22 | Citation/metadata APIs: Semantic Scholar (citations of 1805.01345: 5; of 2506.15797: 1; of MCAP: 1), Crossref is-referenced-by (ASMBI 5, TIT 1, MCAP 1), OpenAlex counts (ASMBI 7, TIT 0, MCAP 1; cited-by list blocked by daily budget), arXiv export API (au:Skorniakov, au:"Yaakov Malinovsky", abs:"generalized group testing"; no arXiv v2 of 2506.15797) | api.semanticscholar.org, api.crossref.org, api.openalex.org, export.arxiv.org | metadata | No citer claims resolution of Conjecture 2; up to 2 OpenAlex citers of ASMBI unidentified. |
| S23 | WebSearch (standard/extended) x13 with discovery terminology (listed in NOVELTY_REAUDIT_2026-10-03.md §C); WebFetch of statisticsviews.com layman's abstract (12 Oct 2020) and pith.science review of 2506.15797 | - | snippet / WebFetch summary | Nothing beyond S1-S22; no counterexample reported. |

Still not read (gaps): S2 published TIT body; S11 ASMBI body; S15 MCAP body; OpenAlex/Google Scholar cited-by
lists; MathSciNet/zbMATH (human-only).
