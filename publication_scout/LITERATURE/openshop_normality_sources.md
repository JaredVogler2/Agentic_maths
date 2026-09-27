# Open-shop normality / abnormality: primary sources read (orchestrator, 2026-09-27)

Supports leads O-04 (normality threshold Nor(3)), O-05 (C* <= 3/2 LB for m >= 4) and O-10 (Sviridenko's conjecture).
PDFs were downloaded to the session scratchpad and hashed on receipt; they are not committed (copyright). Only
metadata, hashes and short quotations are recorded here.

## Sources read in full

| # | source | where | read | SHA-256 of file read |
|---|---|---|---|---|
| S1 | G. J. Woeginger, *The Open Shop Scheduling Problem*, STACS 2018, LIPIcs 96, 4:1–4:12, DOI 10.4230/LIPIcs.STACS.2018.4 (peer reviewed) | <https://drops.dagstuhl.de/storage/00lipics/lipics-vol096-stacs2018/LIPIcs.STACS.2018.4/LIPIcs.STACS.2018.4.pdf> | full text | `e5bfe40de60c8762bf41054dbada178c5a85094a312e6e50d8c4538636a0bd07` |
| S2 | G. J. Woeginger, *Chapter 11: Open shops*, in *Elements of Scheduling* (book draft chapter, undated) | <https://elementsofscheduling.nl/PDF/Ch11.pdf> | full text | `f8753c08c239a56b5990af751a130779634380de19953ef01c4cf7843717509e` |
| S3 | S. V. Sevastyanov, *Some positive news on the proportionate open shop problem*, Siberian Electronic Mathematical Reports 16 (2019) 406–426, DOI 10.33048/semi.2019.16.023 (peer reviewed) | <https://www.mathnet.ru/php/getFT.phtml?jrnid=semr&paperid=1065&what=fullt&option_lang=eng> | full text | `744c8581fa3a11b01e4e51d222a894da438a2856c16874be8f17641232625869` |
| S4 | I. Chernykh, S. Sevastyanov, *On the abnormality in open shop scheduling*, abstract, 17th Baikal school-seminar MOPT 2017 (not peer reviewed as a paper) | <https://isem.irk.ru/conferences/mopt2017/Abstracts/BAIKAL_2017_paper_95.pdf> | full text (1 page) | `7493d39fd3f107a961a3204a6880cd00de38c9ca4cee63744bec9421a7d7f85f` |

## Sources seen only as metadata / abstract / snippet

| source | what was seen | how |
|---|---|---|
| S. V. Sevast'janov, *Vector summation in Banach space and polynomial algorithms for flow shops and open shops*, Math. Oper. Res. 20(1) (1995) 90–103, DOI 10.1287/moor.20.1.90 | abstract (defines μ(m) and η(m); bounds derived) | OpenAlex `W2081422334` (51–52 citing works; titles of all citing works listed and checked 2026-09-27) |
| S. V. Sevastianov, *Nonstrict vector summation in multi-operation scheduling*, Ann. Oper. Res. 83 (1998) 179–211, DOI 10.1023/A:1018908013582 | metadata + Semantic Scholar TLDR; the bound φ5(3) = 7 is reported by S3 | Springer page blocked (JavaScript challenge) |
| S. V. Sevast'yanov, *Nonstrict vector summation in the plane and its applications to scheduling problems*, in *Operations Research and Discrete Analysis*, Kluwer 1997, 241–272, DOI 10.1007/978-94-011-5678-3_19 | metadata | OpenAlex |
| A. Kononov, S. Sevastianov, I. Tchernykh, *When difference in machine loads leads to efficient scheduling in open shops*, Ann. Oper. Res. 92 (1999) 211–239, DOI 10.1023/A:1018986731638 | metadata + TLDR ("(0,0,2) is the unique minimal normalizing vector" for m = 3) | Semantic Scholar |
| S. V. Sevastianov, I. D. Tchernykh, *Computer-aided way to prove theorems in scheduling*, ESA 1998, LNCS 1461, 502–513 | cited in S1–S3 (PoP[3] = 4/3 via 200 h of computer case enumeration) | not read |
| V. A. Strusevich, *Complexity and approximation of open shop scheduling to minimize the makespan: A review of models and approaches*, Computers & OR 144 (2022) 105732 | metadata only | ScienceDirect (paywalled) — must be read before any novelty claim |
| M. M. Ahmadian, M. Khatami, A. Salehipour, T. C. E. Cheng, *Four decades of research on the open-shop scheduling problem to minimize the makespan*, EJOR 295(2) (2021) 399–426, DOI 10.1016/j.ejor.2021.03.026 | abstract | RePEc — must be read before any novelty claim |

## Key statements (verbatim, short)

* S1: "Open problem 6. Derive good upper and lower bounds on η(m) for m ≥3." and "Sevastianov [18] establishes the
  upper bound η(m) ≤m2 −1 + 1/(m −1) … [18] also establishes the lower bound η(m) ≥2m −2."
* S1: "Open problem 10. Prove that any instance of Om||Cmax satisﬁes C∗max ≤3β∗/2."
* S3 §3.1: "The best known result of this type was obtained in (Sevastianov, 1998), where it was proved that the value
  ϕ5(3) = 7 speciﬁes an eﬃciently-normal class of instances." … "nobody proved that ϕt(3) = 7 is the least possible
  value" … "the problems of ﬁnding the exact values of the functions Nor(m) … PS(m) … still remain open for the basic
  Open Shop problem."
* S3 §3.1: "no one scheduler managed to ﬁnd an instance with PoP(I) ≥1.5" and "Sviridenko’s conjecture … (that for
  any I ∈I, its optimum is never greater than LB(I) + pmax(I)), but no counter-example to this conjecture has been
  found up today (even for arbitrarily large m)."
* S3 Theorem 3: for the proportionate open shop, normality for ML ≥ (2m − 2) pmax, tight for every m ≥ 3; the tight
  instance is one job J1 plus 2m − 3 equal "small" jobs of length 1 − ε/(2m − 3).
* S4: PoP[3] = 4/3 is attained by the instance with rows (1 2 0 0), (1 0 2 0), (1 0 0 2) (machines × jobs).

## Consequence for the leads

* The surveys S1/S2 cite only the 1995 upper bound (8.5 for m = 3). The correct current bounds are
  **4 ≤ Nor(3) ≤ 7** (S3). Any write-up must cite Sevastianov (1998) and Sevastyanov (2019).
* For m = 3, Sviridenko's conjecture is implied by OPT ≤ (4/3) LB only when LB ≤ 3 pmax, and by normality when
  ML ≥ 7 pmax; the open window is 3 pmax < LB < 7 pmax (our derivation, to be checked in the deep dive).
* Open before any claim: read S. V. Sevastianov (1998) itself, Strusevich (2022) and Ahmadian et al. (2021) in full,
  and search Chernykh's later papers for classical (non-routing) m = 3 normality results.
