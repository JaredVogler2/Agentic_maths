# PS-L034 literature ledger (accessed 2026-10-03)

Inspection levels: FULL_TEXT (read), ABSTRACT, METADATA, SNIPPET (search-engine snippet), UNVERIFIED_FROM_MEMORY.
No PDFs are stored in the repo; scratch copies only in /tmp/claude-0/ps34/.

| # | authors, year, title | venue / id | inspection | relevance |
|---|---|---|---|---|
| S1 | J. Martinovic, "A note on the integrality gap of cutting and skiving stock instances: Why 4/3 is an upper bound for the divisible case?" TU Dresden preprint MATH-NM-01-2020 (March 2020); published as 4OR 20 (2022) | optimization-online.org/wp-content/uploads/2020/08/7952.pdf ; DOI 10.1007/s10288-020-00469-4 | FULL_TEXT of preprint (pdftotext) | Definition of gap (Def. 2) and statement that MIRDP is open; quotes below. Peer reviewed (4OR version, not read). |
| S2 | V.M. Kartak, A.V. Ripatti, "Large proper gaps in bin packing and dual bin packing problems", J. Global Optim. 74(3) 467-476 (2019, online 2018-08-03) | DOI 10.1007/s10898-018-0696-0 | ABSTRACT (IDEAS/RePEc, istina.ips.ac.ru) | "The best known dual gap is raised from 1.0476 to 1.1795. The proper dual gap is improved to 1.1319." Dual bin packing = SSP. LARGEST KNOWN SSP GAP IN PRINT FOUND: 1.1795. Instance data NOT accessed (paywall). |
| S3 | V.M. Kartak, A.V. Ripatti, "New heuristic for searching BPP and DBPP instances with large proper gap", BAIKAL 2017 abstract (MOPT 2017) | isem.irk.ru/conferences/mopt2017/Abstracts/BAIKAL_2017_paper_136.pdf | FULL_TEXT (1-page abstract) | Dual gap 1.1775; "The main open problem here is whether there is an instance with the gap or the dual gap greater than 2." Method: B&B with dominance cuts, rank function of Stanley's poset M(n). |
| S4 | J. Martinovic, G. Scheithauer, "New theoretical investigations on the gap of the skiving stock problem", Pesquisa Operacional 39(1) 1-35 (2019) | DOI 10.1590/0101-7438.2019.039.01.0001 | SNIPPET only (SciELO returned HTTP 403 to fetch) | Snippet: "the largest known gap is currently given by 325/276 ≈ 1.1775"; residual instances; IRDP for two new classes; construction principles for gaps >= 1. |
| S5 | J. Martinovic, G. Scheithauer, "Integer rounding and modified integer rounding for the skiving stock problem", Discrete Optim. 21 118-130 (2016) | DOI 10.1016/j.disopt.2016.06.004 | METADATA + citation via S1 | MIRDP for divisible case; gap -> 22/21 for an infinite sequence (S1 cites [20, Cor. 16]). |
| S6 | J. Martinovic, G. Scheithauer, "An upper bound of Delta(E) < 3/2 for skiving stock instances of the divisible case", DAM 229 161-167 (2017) | via S1 ref [21] | METADATA | divisible case < 3/2; improved to 4/3 in S1. |
| S7 | J. Martinovic, G. Scheithauer, "Combinatorial investigations on the maximum gap for skiving stock instances of the divisible case", Ann. Oper. Res. 271(2) 811-829 (2018) | DOI 10.1007/s10479-018-2762-x | METADATA + S1 | Conjecture 1: 22/21 is best possible upper bound for divisible case. |
| S8 | J. Martinovic, G. Scheithauer, "The proper relaxation and the proper gap of the skiving stock problem", Math. Meth. Oper. Res. 84 (2016) | DOI 10.1007/s00186-016-0552-2 | METADATA | proper gap (patterns with a_i <= b_i). |
| S9 | E.J. Zak, "The skiving stock problem as a counterpart of the cutting stock problem", ITOR 10 637-650 (2003) | DOI 10.1111/1475-3995.00433 | METADATA + S1 | S1: MIRDP "Delta_SSP(E) < 2 was introduced in [35]" (= Zak 2003). |
| S10 | Martinovic, Delorme, Iori, Scheithauer, Strasdat, "Improved flow-based formulations for the SSP", C&OR 113 (2020); Korbacher, Irnich, Martinovic, Strasdat, DAM (2023); Delorme, Martinovic, EJOR (2026) | DOIs 10.1016/j.cor.2019.104770, 10.1016/j.dam.2023.04.003, 10.1016/j.ejor.2026.04.027 | METADATA | Solution methods, not gap records. |

## Verbatim quotes (S1, preprint, Section 2)
- Definition 2: "Delta_SSP(E) := z_LP^{SSP,*}(E) - z^{SSP,*}(E)" ... "are called the (additive integrality) gap of E".
  So the gap is z_LP - z_IP (NOT floor(z_LP) - z_IP).
- "With respect to the SSP, a similar claim (the modified integer round-down property (MIRDP) Delta_SSP(E) < 2) was
  introduced in [35]. Even nowadays, it is still an open question whether these inequalities hold or not."
- Remark 1: "E = (3, (21, 14, 6), 42, (1, 2, 6)) with Delta_SSP(E) = 43/42 > 1" and
  "E = (9, (62, 40, 37, 32, 29, 16, 9, 6, 4), 81, (1, 1, 1, 1, 1, 1, 1, 2, 1)) with Delta_SSP(E) = 20/21 < 1".
- "The largest known gaps for the divisible case are ... Delta_SSP(E) = 22/21 approximated by an infinite sequence of
  instances, see [20, Corollary 16]."

## Citation sweep (Semantic Scholar, 2026-10-03)
Citers of S2: only S1 (4OR), C&OR 2020 flow formulations, Ripatti-Kartak CSP papers (2019-2020 MOTOR, J. Appl. Ind.
Math. 2020 "minimum size non-IRUP"), "Sensitive instances of the CSP" (MOTOR 2020). None reports a larger SSP gap
(titles/metadata only).
Citers of S4: S1, S7, Karaca et al. (2023, 2025, application papers), Wang et al. EJOR 2020 (2D). No larger gap.
Citers of S5: application/solution-method papers; no larger gap by title.
arXiv API "all:skiving" (2026-10-03): no gap papers.

## Correction to the lead text
The lead says "largest known gap reported 1.2 (Pesquisa Operacional 2019)". Not confirmed: the snippet of S4 says
325/276 ~ 1.1775, and S2 (2019) reports 1.1795. The working record is 1.1795 (S2), instance data not accessed.
