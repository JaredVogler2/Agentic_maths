# NOVELTY_AUDIT — PS-A01, conjecture (2.34) (13-step protocol)

**Date:** 2026-09-27. **Auditor:** red-team subagent. The companion report is `RED_TEAM/PS-A01_RED_TEAM.md`.

**Target:** Yao (2011) §2.3.2 conjecture (2.34), attributed there to Chang, Chen & Hwang (2002). For linear
consecutive-k-out-of-n (F or G) systems with i.i.d. components:

> i ≻c tk+1 for i > tk+1 and t ≥ 2

Here ≻c means strict BI inequality at p = 1/2, and components are taken in the first half of the line.

**Candidate contribution:**
* (2.34) fails for every k = 3..40, with explicit exact witnesses;
* (2.34) fails for every k ≥ 3 for all sufficiently large n (proof draft);
* (2.34) holds for k = 2.

**Verdict:** `OPENNESS_UNCONFIRMED`. No source I could read resolves or discusses a failure of (2.34), but the sources
most likely to do so were blocked (§3).

## 1. The 13 steps

Source keys S1–S27 refer to the full records in §2. All searches were run on 2026-09-27.

| # | step | what was searched | sources found | outcome |
|---|---|---|---|---|
| 1 | Freeze the statement | Yao 2011 full text, ch. 1–2 (S1) | S1 | Statement, numbering and attribution confirmed (thesis pp. 38–39): "Chang et al. (2002) made the conjectures of (2.32) – (2.36) and (2.38)", and "We neither prove nor find counterexamples to disprove them". Frozen text in `README.md` §1 matches. |
| 2 | Assumptions and definitions | S1: pp. 3, 10, 11, 15, 35–39 | S1 | ≻c is BI at p = 1/2, strict (p. 3). First half: "i ≤ ⌈n/2⌉ … i.e., n ≥ 2i" (p. 10), which is **ambiguous for odd n** (red-team finding 1). Scope is 2 < k < n/2 (p. 15). F and G are covered (p. 10). (2.34) is meant "for all segments" (p. 39). |
| 3 | Earliest relevant work | Crossref, Semantic Scholar and IDEAS lookups for the 2002 origin and its antecedents | S3 (origin, abstract only), S10, S11, S24, S25 (background, metadata or abstract) | The origin could not be read in full (authentication redirect). Its abstract says it observes "what are still provable and what are not with the help of extensive computing". No antecedent resolves (2.34). |
| 4 | Strongest current work | Journal and book versions by the Kuo–Zhu group | S1 (read); S2, S4, S5, S6, S7 (metadata or abstract only; full texts blocked) | The thesis chapter 2 is stated to be reused from S2, so S2 probably matches S1. S4 ch. 8 (the book chapter on consecutive-k importance) is **unread**. It is the likeliest place for a 2012 restatement or status update. |
| 5 | Citing works | Semantic Scholar citations API: 25 records citing S3 and 43 citing S2. OpenAlex counts: 26 and 41 (list query rate-limited). Crossref keyword queries (2011+). Titles screened. | S8, S9, S13–S18 and the records listed in §2 | No title or abstract indicates a treatment of (2.34), of combinatorial BI orderings at large n, or of counterexamples. The citers are about other system types, Markov or exchangeable dependence, joint importance, and component-assignment heuristics. **Screening was at title and metadata level.** |
| 6 | Exact equations / values | WebSearch for "i ≻c tk+1", "tk+1", "combinatorially B-important", "combinatorial importance" with consecutive-k / p = 1/2 / conjecture | S1, S2, S3 only | No other source states or tests (2.34). |
| 7 | Equivalent formulations | The p = 1/2 reduction: counts of binary strings without k-runs of zeros, k-bonacci products F_{i+1}F_{n−i+2}. The sign of the k-bonacci Binet error at multiples of k. WebSearch: "k-bonacci" / "k-step Fibonacci" with reliability and importance; tribonacci Binet error sign; Dresden–Du simplified Binet formula | S19, S20, S21, S22 | The Binet literature bounds the error (below 1/2, geometric decay) but does not study its sign along the subsequence tk. No work links the BI orderings of Con/k/n at p = 1/2 to Binet error signs. |
| 8 | Recent preprints | arXiv via WebSearch restricted to arxiv.org (the arXiv export API returned HTTP 406 through the proxy); search strings in §5 | S20, S21, S26 | Nothing on BI patterns of consecutive-k systems. S20 (Aug 2026) is about eventual monotonicity of generalized k-bonacci sequences and is unrelated. |
| 9 | Theses | TRACE (UTK); WebSearch for later theses on BI patterns | S1 (read); S27 (background, metadata) | No later thesis on (2.32)–(2.39) found. |
| 10 | Code and data | GitHub repository and code search: "Birnbaum importance consecutive"; "Birnbaum" "consecutive" "k-out-of-n" importance | 0 repositories; 44 code hits, all bibliographic datasets or generic reliability packages (paths screened) | No public code tests (2.34). The original authors published no code or data. |
| 11 | Author pages and errata | WebSearch for X. Zhu / W. Kuo publication pages and errata | none relevant | No erratum or status note found. The 1999 PEIS paper by Chang–Cui–Hwang has a 2000 corrigendum (S10); it predates (2.34). |
| 12 | Negative results | Disproved patterns in S1 §2.3.1 | S1 (quoting S3) | (2.22), the **uniform** analogue of (2.34), was disproved by Chang et al. (2002) for t ≥ 3 (thesis p. 37). The combinatorial (2.34) was left open. No report of (2.34) failing. |
| 13 | Search with result-derived terms | "Lin/Con/k/n" with "exponentially small"; tribonacci/k-bonacci with "Birnbaum"; "binary strings without k consecutive zeros" with "importance"; "not ultimately positive" / sign changes of recurrence subsequences with Binet error; "consecutive-3-out-of-72" / "Lin/Con/3/72" / "k = 3, n = 72" (§5) | S22 and generic linear-recurrence papers | Nothing that anticipates the counterexamples or the mechanism in this setting. The mechanism (a dominant non-real pair forces sign changes) is standard for linear recurrences and is not claimed as a contribution. |

## 2. Source records

Access date for all records: 2026-09-27.

### S1 — Yao 2011 (thesis)

* **Record:** Q. Yao (2011). *Birnbaum Importance Patterns and Their Applications in the Component Assignment
  Problem*. PhD dissertation, University of Tennessee, Knoxville (advisors W. Kuo, X. Zhu).
* **Links:** https://trace.tennessee.edu/utk_graddiss/1043/ ; PDF
  https://trace.tennessee.edu/bitstreams/957f7cdc-944b-44a7-ba02-adb66d50d19d/download (sha256 `4880fb3836be…45dd68`).
* **Peer reviewed:** no (dissertation).
* **Inspection:** full text of chapters 1–2 read.
* **Relevance:** primary statement of (2.34); definitions; tested ranges.
  * Yao: 3 ≤ k ≤ 20, 2k+1 ≤ n ≤ 10k+1, p = 0.01..0.99 in steps of 0.01.
  * Chang et al.: 3 ≤ k ≤ 8, n ≤ 50, and n = 60, 70, …, 200.
  * Yao's range never reaches the smallest failing n for any k, under either reading.

### S2 — Zhu, Yao & Kuo 2012 (IIE Transactions)

* **Record:** X. Zhu, Q. Yao, W. Kuo (2012). *Patterns of the Birnbaum importance in linear
  consecutive-k-out-of-n systems*. IIE Transactions 44(4):277–290.
* **Link:** DOI 10.1080/0740817X.2011.566909.
* **Peer reviewed:** yes.
* **Inspection:** Crossref metadata; abstract via IDEAS/RePEc
  (https://ideas.repec.org/a/taf/uiiexx/v44y2012i4p277-290.html). Full text blocked (tandfonline HTTP 403).
* **Relevance:** journal version of S1 chapter 2 (S1 p. 9 footnote).
* **Note:** the task statement gave this paper the thesis title; the correct title is the one above.

### S3 — Chang, Chen & Hwang 2002 (origin)

* **Record:** H.-W. Chang, R.J. Chen, F.K. Hwang (2002). *The structural Birnbaum importance of consecutive-k
  systems*. Journal of Combinatorial Optimization 6(2):183–197.
* **Link:** DOI 10.1023/A:1013803728112.
* **Peer reviewed:** yes.
* **Inspection:** Crossref metadata and abstract via IDEAS/RePEc. Full text not read: Springer redirects to an
  authentication endpoint, which I did not follow.
* **Relevance:** origin of (2.34). **The exact original wording is unverified.**

### S4 — Kuo & Zhu 2012 (book)

* **Record:** W. Kuo, X. Zhu (2012). *Importance Measures in Reliability, Risk, and Optimization: Principles and
  Applications*. Wiley.
* **Links:** DOI 10.1002/9781118314593; ch. 6 "Structure Importance Measures" 10.1002/9781118314593.ch6; ch. 8
  "Importance Measures for Consecutive-k-Out-Of-n Systems" 10.1002/9781118314593.ch8.
* **Peer reviewed:** book, not a journal article.
* **Inspection:** metadata only. Wiley returned HTTP 403; the Google Books API quota was exhausted.
* **Relevance:** likely restatement of the conjectures in 2012. **Unread; main gap.**

### S5 — Kuo & Zhu 2012 (IEEE TR survey)

* **Record:** W. Kuo, X. Zhu (2012). *Some recent advances on importance measures in reliability*. IEEE Trans.
  Reliability 61(2):344–360.
* **Link:** DOI 10.1109/TR.2012.2194196.
* **Peer reviewed:** yes. **Inspection:** metadata only.
* **Relevance:** survey that may mention (2.34); unread.

### S6 — Kuo & Zhu 2012 (IEEE TR)

* **Record:** W. Kuo, X. Zhu (2012). *Relations and generalizations of importance measures in reliability*. IEEE
  Trans. Reliability 61(3):659–674.
* **Link:** DOI 10.1109/TR.2012.2208302.
* **Peer reviewed:** yes. **Inspection:** metadata only.
* **Relevance:** background.

### S7 — Zhu & Kuo 2014 (Annals of OR)

* **Record:** X. Zhu, W. Kuo (2014; online 2012). *Importance measures in reliability and mathematical programming*.
  Annals of Operations Research 212(1):241–267.
* **Link:** DOI 10.1007/s10479-012-1127-0.
* **Peer reviewed:** yes. **Inspection:** metadata only.
* **Relevance:** survey; unread.

### S8 — Chang & Hwang 2002 (NRL)

* **Record:** H.-W. Chang, F.K. Hwang (2002). *Rare-event component importance for the consecutive-k system*.
  Naval Research Logistics 49(2):159–166.
* **Link:** DOI 10.1002/nav.10001.
* **Peer reviewed:** yes. **Inspection:** abstract (Crossref).
* **Relevance:** the p → 0 case; states that the literature studied p = 1/2, p → 1 and p ≥ 1/2. Not a resolution.

### S9 — Hwang 2005

* **Record:** F.K. Hwang (2005). *A hierarchy of importance indices*. IEEE Trans. Reliability 54(1):169–172.
* **Link:** DOI 10.1109/TR.2004.841707.
* **Peer reviewed:** yes. **Inspection:** metadata only.
* **Relevance:** background on importance orderings.

### S10 — Chang, Cui & Hwang 1999 (PEIS) and corrigenda

* **Record:** G.J. Chang, L. Cui, F.K. Hwang (1999). *New comparisons in Birnbaum importance for the
  consecutive-k-out-of-n system*. Probability in the Engineering and Informational Sciences 13:187–192.
* **Links:** DOI 10.1017/S0269964899132042; corrigenda PEIS 14 (2000) 405, DOI 10.1017/S0269964800143104.
* **Peer reviewed:** yes. **Inspection:** abstract (Crossref).
* **Relevance:** background; predates (2.34).

### S11 — Lin, Kuo & Hwang 1999

* **Record:** F.-H. Lin, W. Kuo, F.K. Hwang (1999). *Structure importance of consecutive-k-out-of-n systems*.
  Operations Research Letters 25:101–107.
* **Link:** DOI 10.1016/S0167-6377(99)00038-3.
* **Peer reviewed:** yes. **Inspection:** metadata only (ScienceDirect HTTP 403).
* **Relevance:** combinatorial (p = 1/2) BI patterns, per S1 p. 14. Probably contains the standard counting reduction
  (UNVERIFIED_FROM_MEMORY).

### S12 — Chang, Cui & Hwang (book)

* **Record:** G.J. Chang, L. Cui, F.K. Hwang (2000; Crossref issue date 2001). *Reliabilities of Consecutive-k
  Systems*. Kluwer / Springer, Network Theory and Applications.
* **Link:** DOI 10.1007/978-1-4613-0273-5.
* **Peer reviewed:** book. **Inspection:** metadata only.
* **Relevance:** background monograph. A copy on an unauthorised document-sharing site appeared in search results
  and was deliberately **not** accessed.

### S13 — Kamalja 2012

* **Record:** K.K. Kamalja (2012). *Birnbaum importance for consecutive-k systems*. International Journal of
  Reliability, Quality and Safety Engineering 19(4):1250016.
* **Link:** DOI 10.1142/S0218539312500167.
* **Peer reviewed:** yes. **Inspection:** abstract (Crossref).
* **Relevance:** BI under Markov-dependent components; not about (2.34).

### S14 — Eryilmaz 2013

* **Record:** S. Eryilmaz (2013). *Component importance for linear consecutive-k-out-of-n and
  m-consecutive-k-out-of-n systems with exchangeable components*. Naval Research Logistics 60(4):313–320.
* **Link:** DOI 10.1002/nav.21535.
* **Peer reviewed:** yes. **Inspection:** abstract (Crossref).
* **Relevance:** explicit BI formulas for exchangeable components; no pattern conjectures.

### S15 — Shen, Cui & Du 2015

* **Record:** J. Shen, L. Cui, S. Du (2015). *Birnbaum importance for linear consecutive-k-out-of-n systems with
  sparse d*. IEEE Trans. Reliability 64(1):359–375.
* **Link:** DOI 10.1109/TR.2014.2337074.
* **Peer reviewed:** yes. **Inspection:** metadata only.
* **Relevance:** different system class.

### S16 — Dui, Si & Yam 2018

* **Record:** H. Dui, S. Si, R.C.M. Yam (2018). *Importance measures for optimal structure in linear
  consecutive-k-out-of-n systems*. Reliability Engineering & System Safety 169:339–350.
* **Link:** DOI 10.1016/j.ress.2017.09.015.
* **Peer reviewed:** yes. **Inspection:** metadata and reference list (Crossref).
* **Relevance:** cites S10; not about (2.34) by title.

### S17 — Cui & Dong 2019 (survey)

* **Record:** L. Cui, Q. Dong (2019). *Consecutive k and related models — a survey*. In *Stochastic Models in
  Reliability, Network Security and System Safety* (CCIS 1102), Springer, pp. 3–18.
* **Link:** DOI 10.1007/978-981-15-0864-6_1.
* **Peer reviewed:** conference-book chapter. **Inspection:** metadata and search snippet.
* **Relevance:** survey; may mention the BI conjectures; unread.

### S18 — Triantafyllou 2023/2024

* **Record:** I.S. Triantafyllou (2023 online / 2024). *On the importance measures of Markov chain imbeddable
  reliability systems: some advances for k-out-of-n:G and consecutive-k-out-of-n:G structures*. Int. J. System
  Assurance Engineering and Management 15(4):1434–1443.
* **Link:** DOI 10.1007/s13198-023-01903-6.
* **Peer reviewed:** yes. **Inspection:** metadata and reference list (Springer authentication redirect not followed).
* **Relevance:** G-structures; references S12, not S2 or S3.

### S19 — Dresden & Du 2014

* **Record:** G.P.B. Dresden, Z. Du (2014). *A simplified Binet formula for k-generalized Fibonacci numbers*.
  Journal of Integer Sequences 17, Article 14.4.7. The arXiv v1 (2009) is by Dresden alone.
* **Link:** arXiv:0905.0304.
* **Peer reviewed:** yes (JIS). **Inspection:** arXiv abstract page and HTML v2, summarised by fetch.
* **Relevance:** proves |error| < 1/2; no sign analysis at multiples of k.

### S20 — Ma & Vernon 2026

* **Record:** T. Ma, P. Vernon (2026). *Stable solutions to generalizations of Fibonacci relations of higher order*.
  arXiv:2608.28782 (v1 28 Aug 2026, v2 2 Sep 2026).
* **Peer reviewed:** no. **Inspection:** abstract.
* **Relevance:** unrelated (eventual monotonicity).

### S21 — Mansour & Shattuck 2014

* **Record:** T. Mansour, M. Shattuck (2014). *A monotonicity property for generalized Fibonacci sequences*.
  arXiv:1410.6943.
* **Peer reviewed:** no (arXiv). **Inspection:** abstract.
* **Relevance:** unrelated.

### S22 — Spickerman 1982

* **Record:** W.R. Spickerman (1982). *Binet's formula for the tribonacci sequence*. Fibonacci Quarterly 20(2).
* **Link:** https://www.fq.math.ca/Scanned/20-2/spickerman.pdf
* **Peer reviewed:** yes. **Inspection:** search snippet only.
* **Relevance:** background error bound.

### S23 — Citation lists

* **Semantic Scholar citations API:** https://api.semanticscholar.org/graph/v1/paper/DOI:10.1023/A:1013803728112/citations
  and the same for DOI 10.1080/0740817X.2011.566909.
* **Inspection:** titles, venues and DOIs of 25 + 43 records. Rate limits then blocked the search endpoint.

### S24 — Papastavridis 1987

* **Record:** S. Papastavridis (1987). *The most important component in a consecutive-k-out-of-n:F system*. IEEE
  Trans. Reliability R-36(2):266–268.
* **Link:** DOI 10.1109/TR.1987.5222364.
* **Inspection:** metadata only. **Relevance:** background.

### S25 — Zakaria, David & Kuo 1992

* **Record:** R.S. Zakaria, H.T. David, W. Kuo (1992). *A counter-intuitive aspect of component importance in
  linear consecutive-k-out-of-n systems*. IIE Transactions 24:147–154.
* **Link:** DOI 10.1080/07408179208964255.
* **Inspection:** metadata only. **Relevance:** background.

### S26 — Consecutive k-out-of-n:F systems have unbounded roots

* **Record:** arXiv:2208.14173.
* **Inspection:** search result title only.
* **Relevance:** roots of reliability polynomials; tangential; not read.

### S27 — Zakaria (thesis)

* **Record:** R.S. Zakaria. *The monotonicity of component importance measures in linear consecutive-k-out-of-n
  systems*. Iowa State University thesis.
* **Link:** DOI 10.31274/rtd-180813-11471.
* **Inspection:** metadata only. **Relevance:** background; predates (2.34).

## 3. Openness verdict: `OPENNESS_UNCONFIRMED`

### Evidence for openness

* The thesis (S1, read in full, 2011) lists (2.34) as open, with the explicit remark "We neither prove nor find
  counterexamples".
* None of the 68 citing records (S23), none of the keyword and equivalent-formulation searches (steps 6, 7, 13), and
  no code repository (step 10) shows a later resolution or a reported failure.
* The mechanism was not found in the Binet-formula literature either (S19, S22).

### Why this is not `OPEN_CONFIRMED_AS_OF_2026-09-27`

1. **The original was not read.** S3 is where (2.34) was stated, and only its abstract was seen. There is a concrete
   reason to doubt that Yao's restatement matches it exactly. Yao reports that S3 computed k = 3..8 at
   n = 60, 70, …, 200. On that grid, (2.34) as restated fails 8,106 times, and for k = 3 and 4 the failures are
   visible in ordinary double precision (red-team finding 2). S3 may therefore contain a qualifier (n-range, t-range,
   tolerance) that changes what a disproof must show.
2. **The likeliest status updates were not read.** S2 (the 2012 journal version), S4 ch. 8 (the 2012 book chapter on
   exactly this topic), and the 2012–2019 surveys S5, S7 and S17 were all blocked or metadata-only.
3. **Citing works were screened by title and metadata only.**

### Why this is not `PRIOR_ART_COLLISION`

No source seen reports a failure of (2.34) or proves the asymptotic theorem.

### Parts of the candidate that are not new and must be credited

* **(2.34) for k = 2.** This follows directly from the known uniform k = 2 patterns in S1 Lemma 1(ii), p. 11. Those
  patterns are summarised there from earlier literature. The case is also outside the conjecture's stated scope
  (2 < k < n/2).
* **The p = 1/2 reduction.** Reducing BI at p = 1/2 to counts of binary strings without k consecutive zeros, and the
  Lemma 0 formula, are standard in this literature (S11/S12 likely; UNVERIFIED_FROM_MEMORY).
* **The sign-change argument.** Sign changes of a linear recurrence with a dominant non-real conjugate pair are
  standard facts; the method is not claimed as a contribution.

### Upgrade path

Read S3, S2 and S4 ch. 8 (and ideally S5, S7, S17).

* If none of them reports the failure and S3's wording matches Yao's restatement, relabel as
  `OPEN_CONFIRMED_AS_OF_<date>`.
* If any of them reports the failure, relabel as `PRIOR_ART_COLLISION`.
* If S3's wording differs, re-freeze the statement and re-run the checks under the original wording.

Until then, any manuscript should use `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` at most.

## 4. Sources blocked or not read

| source | status |
|---|---|
| S3, full text (Springer) | HTTP 303 to idp.springer.com authentication; not followed |
| S2, full text (Taylor & Francis) | HTTP 403 |
| S4, ch. 6 and ch. 8 (Wiley Online Library) | HTTP 403 |
| S11 (ScienceDirect) | HTTP 403 |
| J.-C. Chang, F.K. Hwang (2003), "Reliabilities of Consecutive-k Systems", in *Handbook of Reliability Engineering*, Springer, pp. 37–59, DOI 10.1007/1-85233-841-5_3 (Crossref metadata verified) | HTTP 303 authentication redirect; not followed |
| S18 (Springer) | authentication redirect; not followed |
| S5, S6, S7, S9, S15, S16, S17, S24, S25, S27 | metadata or abstract only; full texts not attempted or paywalled |
| S12 (book) | not read. A copy on an unauthorised document-sharing site was **deliberately not accessed**. |
| OpenAlex cites-list endpoint | daily budget exhausted (HTTP 429-type error); single-work lookups succeeded (cited-by counts 26 and 41) |
| Semantic Scholar paper-search endpoint | HTTP 429; the citations endpoint succeeded earlier |
| Google Books API | daily quota exceeded |
| arXiv export API | HTTP 406 through the proxy; arXiv abstract pages were used via WebFetch instead |
| Google Scholar | not used (bot protection) |

No bot protection or paywall was circumvented.

## 5. Search strings used

All searches were run on 2026-09-27 with the WebSearch tool, which is US-only and returns snippets.

1. Qingzhu Yao dissertation 2011 University of Tennessee Birnbaum importance patterns component assignment problem
2. "The structural Birnbaum importance of consecutive-k systems" Chang Chen Hwang Journal of Combinatorial Optimization 2002
3. "combinatorial" Birnbaum importance consecutive-k-out-of-n conjecture counterexample p = 1/2 "tk+1"
4. Kamalja "Birnbaum importance for consecutive-k systems" International Journal of Reliability, Quality and Safety
   Engineering 2012
5. Kuo Zhu "Importance Measures for Consecutive-k-Out-Of-n Systems" chapter 8 conjectures BI patterns combinatorial
6. structural importance consecutive-k-out-of-n system Fibonacci numbers k-bonacci components p=1/2 Birnbaum
7. Dresden Du "simplified Binet formula" k-generalized Fibonacci numbers error term sign
8. "consecutive-k" Birnbaum importance conjecture disproved 2020 OR 2021 OR 2022 OR 2023 OR 2024 OR 2025 OR 2026
   "Chang" "Hwang" combinatorial importance
9. tribonacci Binet formula error term sign changes complex roots "nearest integer" oscillation
10. "Birnbaum importance" "consecutive" "k-bonacci" OR "tribonacci" OR "generalized Fibonacci" importance ordering
    components middle
11. "combinatorial importance" consecutive-k system conjecture Chang Hwang "p = 1/2" Birnbaum patterns proof
12. Kuo Zhu 2012 "Some recent advances on importance measures in reliability" consecutive-k conjectures open problems
13. Lin Kuo Hwang 1999 "Structural importance of consecutive-k-out-of-n systems" Operations Research Letters
14. arxiv Birnbaum importance consecutive-k-out-of-n system components ordering (restricted to arxiv.org)
15. "structural importance" OR "Birnbaum importance" "consecutive" system counterexample conjecture exact arithmetic
    large n
16. "Lin/Con/k/n" Birnbaum importance conjecture false large n exponentially small difference middle components
17. "k-step Fibonacci" OR "k-bonacci" reliability consecutive-k-out-of-n "importance" binary strings without k
    consecutive zeros
18. linear recurrence subsequence sign changes dominant complex conjugate roots "not ultimately positive" Binet error
    term generalized Fibonacci
19. dissertation thesis Birnbaum importance consecutive-k-out-of-n patterns segments conjectures
20. Chang Cui Hwang "Reliabilities of Consecutive-k Systems" chapter Birnbaum importance "structural" conjectures
21. "Importance Measures in Reliability, Risk, and Optimization" Kuo Zhu consecutive-k conjecture "p = 1/2" (restricted
    to books.google.com / google.com)
22. Cui Dong 2019 "Consecutive k and Related Models" survey importance measures conjectures open problems
23. Xiaoyan Zhu University of Tennessee industrial engineering publications Birnbaum importance consecutive erratum
24. "consecutive-3-out-of-72" OR "Lin/Con/3/72" OR "k = 3, n = 72" Birnbaum importance

API queries:

* Crossref works lookups for every DOI in §2.
* Crossref `query.bibliographic` searches from 2011-01-01: "Birnbaum importance consecutive-k-out-of-n patterns",
  "structural importance consecutive-k-out-of-n", "combinatorial importance consecutive k system", "component
  importance linear consecutive k-out-of-n F system ordering".
* Semantic Scholar paper and citations endpoints for S2, S3 and the abstracts of S5, S8, S9, S11, S13, S14, S17.
* OpenAlex single-work lookups for S2 and S3.
* GitHub repository and code search.
