# PS-L062 novelty re-audit (2026-10-03)

**Verdict: NO PRIOR REPORT FOUND.** In no source I could open, and no search I ran, does anyone report a
counterexample to Malinovsky's Conjecture 2, or report that GPTA in its best fixed order fails to be an optimal
nested procedure, or compute the order-free nested optimum for heterogeneous p in the R-range. The newest
statements on the conjecture's status that I could read call it open or unresolved: the June 2025 arXiv text
("Conjecture 2 remains open") and the 2025 Vilnius PhD thesis ("unresolved conjectures"). Remaining gaps are listed
at the end. The published TIT 2026 body text is the main one.

Statement fidelity is handled separately in `../red_team/STATEMENT_FIDELITY_2026-10-03.md`, with verdict
FAITHFUL_UNDER_LITERAL_READING_ONLY.

## A. Sources newly opened or re-checked today (rows S9-S22 in SOURCES.md)

| source | inspection | what it says about Conjecture 2 | GPTA definition |
|---|---|---|---|
| arXiv:1805.01345v1 (2018-05-03) | full text | Conj. 2 in "unique ... iff" form; **claims "empirically verified for N <= 10"** (withdrawn in v2) | "fixed order"; returned unit "forms a new testing order Ij2, I3, ..., IN" (front) |
| arXiv:1805.01345v2 (2018-09-12) | full text | same wording, verification sentence deleted | same as v1 |
| arXiv:1805.01345v3 (2020-02-27); MDSOAR copy byte-different (cover page) but text identical | full text (re-read) | final wording; only Conj. 1 verified | "fixed initial order"; "units uj2, u3, ..., un remain" |
| ASMBI 36(6):1029-1036, doi:10.1002/asmb.2555 | abstract (Crossref publisher deposit); body: Wiley HTTP 403 | abstract (b) = v3 abstract in substance; "only able to empirically verify the first one" | not visible |
| arXiv:2506.15797v1; MDSOAR copy (hdl 11603/39260) = arXiv v1 + IEEE cover page; arXiv has no v2 (export API, 2026-10-03) | full text (re-read) | Comment 1(a) "Conjecture 2 remains open" | Def. 2, first two units of binomial set; returned unit back to binomial set |
| IEEE TIT 72(2):1142-1148, doi:10.1109/TIT.2025.3647637 | abstract (publisher abstract via Semantic Scholar API); body: IEEE Xplore HTTP 418 (curl and WebFetch) | abstract mentions only the order-preserving conjecture (proved) | not visible |
| Skorniakov, MCAP 27 (2025) art. 83, doi:10.1007/s11009-025-10211-4 | abstract and public preview via WebFetch (Springer page; curl gets a JS challenge); full text paywalled; OpenAlex: closed access | abstract is about the Kurtz-Sidi ONO procedure and Hwang 1973's O(n^2 ln n) tree method; preview cites Malinovsky 2020 only for the generalisation of Result 1 (footnote 5, per WebFetch summary, not raw text) | n/a (order-preserving procedures) |
| Malinovsky and Albert, Int. Encycl. Stat. Sci. (2025) 1090-1095, doi:10.1007/978-3-662-69359-9_262 | **full text** (typeset publisher PDF, public domain, via MDSOAR hdl 11603/39532) | cites Malinovsky 2020 in a list of GGTP works only; no statement on Conjecture 2 or GPTA | none |
| U. Čižikovienė, PhD thesis "Investigations of Binomial Group Testing Models", Vilnius Univ. 2025, doi:10.15388/vu.thesis.723 (112 pp.) | full text grepped (conjecture/Malinovsky/generalized/pairwise) and passages read | "our results may be useful for the solution of several unresolved conjectures. Namely, the one stated in [85] [Yao-Hwang] ... and the generalized PT optimality conjecture stated in [53] [Malinovsky 2020]" | none |
| Čižikovienė and Skorniakov, arXiv:2207.10331 (BJPS 2024) | full text grepped | same "unresolved conjectures" sentence | none |
| Čižikovienė and Skorniakov, arXiv:2101.04729 | grepped | no mention of Malinovsky 2020 or GPTA | none |
| Malinovsky and Albert 2021 StatsRef, arXiv:2102.03652 | grepped again | citation only | none |
| "Application-oriented mathematical algorithms for group testing", arXiv:2005.02388 (medRxiv 2020) | grepped and passage read | cites Malinovsky 2020; describes the homogeneous pairwise procedure with "put back sample 2 to the list of unexamined samples"; "We conjecture that this algorithm minimizes the number of tests for 27% < P < 38%" (homogeneous) | n/a |
| Malinovsky home page (yaakovmalinovsky.github.io) and CV dated 23 Jan 2026 | read (HTML; CV PDF grepped) | no group-testing paper after TIT 2026 listed, no erratum, no "submitted" GT paper | n/a |
| Statistics Views "layman's abstract" (12 Oct 2020) | WebFetch summary | no technical statement | n/a |
| pith.science review page for 2506.15797 (dated 2026-08-15) | WebFetch summary | discusses only Conjecture 1 | n/a |

## B. Citation searches

* Semantic Scholar citations API, 2026-10-03:
  * arXiv:1805.01345 has 5 citers: Skorniakov MCAP 2025; Malinovsky-Skorniakov TIT 2025/26; Čižikovienė-Skorniakov 2022/BJPS; Malinovsky-Albert StatsRef 2021; arXiv:2005.02388.
  * arXiv:2506.15797 has 1 citer (MCAP 2025).
  * The MCAP paper has 1 citer (TIT).
  * None claims a resolution.
* Crossref is-referenced-by counts: ASMBI paper 5, TIT 1, MCAP 1. OpenAlex counts are ASMBI 7, TIT 0, MCAP 1, arXiv 2506.15797 0. The OpenAlex cited-by *list* could not be retrieved: the free daily budget was exhausted ("Rate limit exceeded", resets at midnight UTC). **Up to 2 OpenAlex citers of the ASMBI paper are therefore unidentified.** This gap is minor, because Semantic Scholar's 5 citers, the Vilnius thesis and the encyclopedia entry account for the known community.
* arXiv export API, 2026-10-03:
  * au:Skorniakov: the latest group-testing item is 2506.15797.
  * au:"Yaakov Malinovsky": the latest group-testing item is 2506.15797; newer items are on tournaments and occupancy.
  * abs:"generalized group testing": 7 hits, none relevant after 2025.
  * abs:nested AND "group testing" AND pairwise: 3 hits (1805.01345, 2207.10331, 2506.15797).

## C. Discovery-terminology searches (brief §12 step 9), all 2026-10-03, snippet level

WebSearch, standard and extended:
* "generalized pairwise testing algorithm" conjecture nested optimal heterogeneous counterexample
* "pairwise testing" not optimal heterogeneous probabilities nested group testing counterexample seven units (extended; the engine ran 4 sub-queries)
* Malinovsky conjecture false generalized pairwise group testing order-dependent adaptive pairing (extended)
* "generalized group testing" nested optimal procedure "all possible testing orders" pairwise 2026
* "optimal nested" group testing unequal probabilities pairwise "history-dependent" OR "adaptive order" OR "fixed order" GPTA
* Malinovsky "Conjecture 2" group testing disproved OR counterexample OR refuted
* "On the Optimal Nested Ordered Algorithm" Skorniakov; "The Optimality of a Nested Generalized Pairwise Group Testing Procedure"; Čižikovienė dissertation; Malinovsky Albert encyclopedia; epublications.vu.lt Skorniakov

Semantic Scholar paper search, 2024-2026: "optimal nested generalized group testing" and "generalized group testing problem nested procedure". Two further queries were rate-limited.

Result: every hit is one of the sources above. The search engine's own summaries also said that no counterexample is reported.

## D. Remaining gaps (do not claim more than this)

1. Published IEEE TIT text (Feb 2026), body not read. Comment 1(a) may have been edited in revision. The abstract
   is unchanged in substance, and the MDSOAR archived copy (file modified 2026-09-01) is still the arXiv v1 text.
2. Published ASMBI 2020 body text not read (Wiley 403). Its abstract matches v3.
3. Skorniakov MCAP 2025 full text not read. Abstract and preview concern order-preserving procedures only.
4. OpenAlex cited-by list (up to 2 unidentified citers of ASMBI), Google Scholar cited-by, and MathSciNet/zbMATH
   reviews: not checked.
5. Papers that reach a similar result in other terminology (multi-access / Kurtz-Sidi line, alphabetic-tree
   literature) were searched only at snippet level.

The openness label `OPEN_CONFIRMED_AS_OF_20261003` stands. The newest status statements I could read are June
2025 (arXiv) and the thesis (defence scheduled 27 Jan 2025, per its title page). Neither the authors' January 2026 CV nor any 2025-2026
citer reports progress on Conjecture 2.
