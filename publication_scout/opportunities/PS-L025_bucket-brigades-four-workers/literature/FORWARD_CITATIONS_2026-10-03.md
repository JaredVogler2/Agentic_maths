# PS-L025 forward-citation and prior-art check (2026-10-03)

Purpose: test kill criterion 1 (STATUS.md): "KILL on prior art for n >= 4 fastest-to-slowest found in a
citation-index/preprint check". Target statement: the asymptotic behaviour of the no-station Bartholdi-Eisenstein
bucket brigade (constant speeds, blocking, instantaneous walk-back) for n >= 4 workers, first for v1 > v2 > v3 > v4.
Posed as open in ADLM, arXiv:2604.17127v1, p. 9, Sec. 3.3 (S1 in SOURCES.md).

All accesses on 2026-10-03. Raw API responses were kept in the session scratchpad only (not committed); the counts
and titles below are copied from them. No one was contacted; nothing was posted.

## 1. Citation-index queries (raw counts)

| # | endpoint | target | result |
|---|---|---|---|
| Q1 | `GET https://api.semanticscholar.org/graph/v1/paper/arXiv:2604.17127/citations?fields=title,year` | ADLM 2026 (S1) | `{"offset":0,"data":[]}`: **0 citing papers** (first call 429, retried) |
| Q2 | `GET https://api.openalex.org/works/doi:10.48550/arXiv.2604.17127` | S1 | OpenAlex W7155048986, **cited_by_count = 0** |
| Q3 | `GET https://api.semanticscholar.org/graph/v1/paper/DOI:10.1287/opre.44.1.21` | BE96 (S3) | citationCount = **351**; full citation list fetched by paging `/citations?limit=100&offset=0..300` (351 rows) |
| Q4 | `GET https://api.semanticscholar.org/graph/v1/paper/DOI:10.1287/opre.47.3.488` | BBE99 (S2) | citationCount = **118**; full citation list fetched (118 rows). This also confirms S2's DOI string (was UNVERIFIED_FROM_MEMORY in SOURCES.md) |
| Q5 | `GET https://api.openalex.org/works/doi:10.1287/opre.44.1.21` | BE96 | W2164129489, cited_by_count = **317** |
| Q6 | `GET https://api.openalex.org/works/doi:10.1287/opre.47.3.488` | BBE99 | W2099795393, cited_by_count = **102** |
| Q7 | `GET https://api.openalex.org/works?filter=cites:W2164129489,from_publication_date:2022-01-01` and `works?search=...` | citing lists | **blocked**: "Insufficient budget" (shared daily budget, resets midnight UTC). Only single-work lookups (Q2, Q5, Q6) succeeded. OpenAlex citing *lists* were therefore not inspected; the Semantic Scholar lists (larger counts than OpenAlex for both papers) were used instead |
| Q8 | `POST https://api.semanticscholar.org/graph/v1/paper/batch` (fields title, year, abstract, tldr) | 25 dynamics-related citing papers picked by title keywords | abstracts/TLDRs read (most have none in S2) |
| Q9 | `GET https://api.crossref.org/works/{doi}` for 10.1080/00207540802426128, 10.1016/j.cie.2005.06.008, 10.1007/s00170-015-7951-z, 10.1080/00207543.2016.1190472 | metadata check | metadata confirmed; no abstracts deposited |

### Screening of the BE96 (351) and BBE99 (118) citing sets
- Citing papers dated 2026: BE96 -> Wallner-Krupke-Schmidt-Fekete (arXiv:2608.27085, S7), Lyu-Li-Jin-Zhang (J. Intell.
  Manuf., seru scheduling, DOI 10.1007/s10845-026-02926-z), ADLM (S1), Jin-Cantor-Kenney (IJPDLM, helping behaviour,
  DOI 10.1108/ijpdlm-01-2025-0029), Dmytrow (Polish monograph on order picking, DOI 10.18276/978-83-8419-081-4).
  BBE99 -> S7 and S1 only. None other than S1 is about the deterministic reset-map dynamics; S7 is a different
  (collision-reversal robot) model already screened in SOURCES.md.
- 2018-2025 citers (about 75 titles): seru systems, order picking, stochastic bucket brigades (Bukchin-Hanany-Khmelnitsky),
  discrete stations (Wang-Pan-Yan-Lim 2021), simulation studies. No title or available abstract concerns n >= 4
  asymptotics with constant speeds and blocking.
- Pre-2018 dynamics-type citers, all screened by title, and by abstract/TLDR where available: Bratcu (2002 IFAC; 2001
  hybrid-systems papers; 2003 survey), Bratcu-Dolgui (2005 survey; 2009 IJPR), Hirotani et al. (2005 IEMS; 2006 CIE;
  2011), Armbruster-Gel (2006), Armbruster-Gel-Murakami (worker learning), Bartholdi-Eisenstein-Lim (2006 in-tree; 2007
  "Chaos and convergence on bucket brigade assembly lines"; 2009 NRL deterministic chaos), Gurumoorthy-Banerjee-Paul
  2009 (2 workers), Lim 2011 cellular, Zhou-Wang-Zhang 2015, Nakade 2016/17 (U-line chase mode, 2-worker periodicity
  result), Xu et al. 2014 (2 trucks), Song et al. 2011 (return velocities), Webster-Ruben-Yang 2012 (storage). None
  claims a classification of the asymptotics for n >= 4 in a non slowest-to-fastest order.

## 2. arXiv listing searches (`https://export.arxiv.org/api/query`, sorted by submittedDate desc)

| query | total | relevant hits |
|---|---|---|
| `all:"bucket brigade"` (all 38 listed) | 38 | S1 (2604.17127) and S7 (2608.27085) only; rest quantum RAM / spin shuttling / other |
| `all:"bucket brigades"` | 38 | same set |
| `all:"self-balancing" AND all:"production line"` | 1 | S1 |
| `abs:workers AND abs:"walk back"` | 0 | - |
| `abs:"piecewise affine" AND abs:workers` | 0 | - |
| `abs:"piecewise linear" AND abs:"production line"` | 0 | - |
| `all:Bartholdi AND all:Eisenstein` | 1 | S1 |
| `au:Meunier AND all:bucket` | 1 | S1 |
| `abs:"work sharing" AND abs:blocking AND abs:workers` | 0 | - |
| `au:Alghouass OR au:Driouch OR au:Lagmah` | 9 | S1 only bucket-brigade paper; the others (CG4AI 2608.26375, robust scheduling 2608.00848, 6G, SPEA2, ...) are unrelated |
| `abs:"assembly line" AND abs:"self-organizing"` | 1 | unrelated (molecular assembly lines) |

arXiv abs page of 2604.17127: submission history shows **[v1] only** (no revised version adding n = 4).

## 3. Web searches (WebSearch, US index)
1. (extended) "bucket brigade four workers fastest to slowest ordering asymptotic behavior blocking proof" -> S1 (abs,
   html, pdf), Bukchin et al., Bartholdi-Eisenstein-Foley 2001, Hong 2015, Armbruster-Gel 2006. Nothing on n >= 4.
2. (standard) Armbruster "Dynamical systems and production systems" -> Armbruster-Gel 2006 (2 workers), NSF grant
   DMS-0204543 page, BEL 2009. The 2004 Armbruster chapter itself was not found online (title from S2 only).
3. (extended) "bucket brigades" "n workers" periodic orbit chaos "faster workers" blocked dynamics 2025 OR 2026 -> S1,
   pith.science mirror of S1, older 2- and 3-worker papers.
4. (standard) Hirotani Morikawa Takahashi "Analysis and design of self-balancing production line" -> J-STAGE, KoreaScience
   (IEMS 2005 pdf), Hiroshima repository; abstracts mention imbalance conditions / initial-position influence only.
5. (standard) Bratcu-Dolgui 2009 abstract -> HAL hal-00387689 (blocked by Anubis), IFAC 2002 pdf.
6. (extended) "not slowest-to-fastest convergence condition n workers theorem blocking fastest-to-slowest" -> S1,
   Bartholdi 2006 finite walk-back (S2 page), Lim cellular, Gurumoorthy 2009. Nothing on n >= 4.

## 4. Point (c): works on orderings other than slowest-to-fastest for n >= 4

| source | authors, year, title, venue, id | inspection | what it says about n >= 4 non-sorted orders |
|---|---|---|---|
| C1 | A. Bratcu (2002), "On the modelling of bucket brigades", IFAC 15th World Congress, Barcelona; DOI 10.3182/20020721-6-ES-1901.00019; pdf https://skoge.folk.ntnu.no/prost/proceedings/ifac2002/data/content/02497/2497.pdf (sha256 591affd4...16fb92) | **full text** (pdftotext; Secs. 3-6 read) | Simulation remark only: "typical nonlinear dynamics - such as limit cycles or behaviour depending of the initial positions of workers ... occurring when the 'proper' sequence is not respected or/and it happens that workers be blocked". Says well-order is only sufficient, citing Bratcu-Minzu 1999 for other converging orders. Conclusion: the general case is left "probably in the frame of chaos theory". No theorem for n >= 4 non-sorted. |
| C2 | D. Hirotani, Myreshka, K. Morikawa, K. Takahashi (2005), "Influence of time to walk back and comparing for the self-balancing production line", IEMS 4(1):36-46; https://koreascience.kr/article/JAKO200529256819511.pdf (sha256 5813270a...43e1) | **full text skimmed** (pdftotext, keyword search and Secs. 2.3, 5.1 read) | Walk-back-time policies; defines blocking/starving conditions; states that under blocking positions "will not converge to a fixed point". No asymptotic classification. |
| C3 | D. Hirotani, Myreshka, K. Morikawa, K. Takahashi (2006), "Analysis and design of self-balancing production line", Computers & Industrial Engineering; DOI 10.1016/j.cie.2005.06.008 | metadata (Crossref) + S2 TLDR | "less restrictive conditions" for self-balancing, imbalance condition, influence of initial position. Convergence-type conditions, not a classification of the fastest-to-slowest attractor. Not read in full (paywalled). |
| C4 | A.I. Bratcu, A. Dolgui (2009), "Some new results on the analysis and simulation of bucket brigades (self-balancing production lines)", IJPR 47(2):369-388; DOI 10.1080/00207540802426128 | metadata (Crossref) + S2 TLDR | Matlab/Simulink simulation technique. Not read in full. |
| C5 | D. Armbruster, E.S. Gel (2006), EJOR 172(1):213-229, DOI 10.1016/j.ejor.2004.08.044 | metadata/snippet (as S5) | 2 workers with crossing speeds. |
| C6 | Y.F. Lim (2011), "Cellular bucket brigades", Oper. Res., DOI 10.1287/opre.1110.0958; Y.F. Lim, Y. Wu (2014) POM; Zhou-Wang-Zhang (2015) IJAMT, DOI 10.1007/s00170-015-7951-z | metadata (S2 / Crossref) | Cellular / U-line variants; different model. |
| C7 | K. Nakade (2016), "Effect of worker sequence on cycle time in a U-shaped line with chase mode", IJPR, DOI 10.1080/00207543.2016.1190472 | metadata + S2 TLDR | U-line chase mode; TLDR: no periodicity for two workers. Different model. |
| C8 | S. Webster, R.A. Ruben, K. Yang (2012), POM, DOI 10.1111/j.1937-5956.2011.01267.x | title/metadata (S2) | Storage assignment in BB order picking; not dynamics. |
| C9 | J.J. Bartholdi, D.D. Eisenstein, Y.F. Lim (2007, "Chaos and convergence on bucket brigade assembly lines"; 2009 NRL, DOI 10.1002/nav.20337) | title (S2) / as S6 | Finite walk-back / discrete model; chaos. Different model. |
| C10 | "Duenyas", "Hirotsu" | not found | No bucket-brigade dynamics paper by an author "Duenyas" or "Hirotsu" appears among the 351 + 118 citing papers or in the searches. "Hirotsu" is probably Hirotani (C2, C3) (inference, not confirmed). |

## 5. Conclusion

- **ADLM (arXiv:2604.17127) has 0 forward citations** in both Semantic Scholar and OpenAlex as of 2026-10-03, and
  is still at v1.
- Of the 351 (S2) / 317 (OpenAlex) citers of BE96 and 118 / 102 citers of BBE99, none besides ADLM itself treats the
  deterministic no-station reset-map dynamics for n >= 4. The 2026 citers are a robot model (S7), seru scheduling,
  behavioural OM and an order-picking monograph.
- The older dynamics-type literature (Bratcu, Hirotani et al., Armbruster-Gel, Lim, Nakade, Bartholdi-Eisenstein-Lim)
  has only simulation remarks (limit cycles, non-convergence under blocking) or treats other models (2 workers,
  cellular/U-lines, finite walk-back, stations). This agrees with ADLM's own framing of n >= 4 as open in April 2026.
- No work found proves the n = 4 fastest-to-slowest asymptotics. **Kill criterion 1 is not triggered.** The folklore
  statement in the BE 1998 teaching note (S11, already in SOURCES.md) remains the only informal prior statement of
  the generic outcome.

**Verdict: NO_PRIOR_ART_FOUND.**

### Residual gaps (honest limits of this check)
1. OpenAlex citing lists were not readable (budget exhausted); only counts were. Semantic Scholar lists were used
   instead; works indexed only by OpenAlex (about 0 extra expected, since S2 counts are higher) were not seen.
2. Google Scholar "cited by" was not checked. It usually indexes more theses and conference papers (e.g. Japanese or
   Chinese venues such as J. Japan Ind. Manag. Assoc., IEMS) than S2.
3. C3, C4 and the 2004 Armbruster chapter "Dynamical systems and production systems" (S2 title only, no DOI) were not
   read in full. Their TLDRs/abstracts do not suggest an n >= 4 classification, but this is not proven.
4. Bratcu-Minzu 1999 (cited in C1 for "other than slowest-to-fastest sequences" converging) was not located;
   UNVERIFIED. From C1's wording it concerns convergence to the fixed point, not the fastest-to-slowest cycle structure.
5. Non-indexed theses, and work in progress by the ADLM group, cannot be ruled out. Re-run Q1/Q2 and the arXiv
   author query before any external use.
