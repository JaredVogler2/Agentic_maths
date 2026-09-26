# verify_T2-N04 — adversarial openness check + feasibility pilot

T2-N04 (smallest open (n,r)-arc cells: (44,5)- and (90,9)-arcs in PG(2,11), (39,4)-arcs in PG(2,13); scout key
GD-ARCS-PG2; record in `SCOUTING/scout_geometry-designs-codes.md` § GD-ARCS-PG2).
Agent run started 2026-09-26. Status of this file: IN PROGRESS (written incrementally; sections marked TODO are unfinished).

Claim labels follow Prompt2 §12/§13. Pilot code and data: `SCOUTING/pilots/T2-N04/`.

Definitions used throughout: an (n,r)-arc in PG(2,q) is a set of n points meeting every line in at most r points;
m_r(2,q) = max n. Q1: (44,5)-arc in PG(2,11)? Q2: (90,9)-arc in PG(2,11)? Q3: (39,4)-arc in PG(2,13)?

## Part 1 — hostile literature check (all sources accessed 2026-09-26)

Summary: **no evidence that any of Q1-Q3 is solved; no sign of a computational push beyond Braun 2021; no sign of
AI-lab / distributed activity.** Two source defects found (1.3, 1.4) and one unresolved lead (1.5). Openness is
confirmed only up to the newest *dated* sources that list the cells as open (Ball 2019 table, Braun 2021 preprint);
no 2022-2026 source lists them either way, so the honest label is LIKELY_OPEN, not OPEN_CONFIRMED.

### 1.1 Primary table (Ball), re-downloaded and parsed
* S. Ball, "Table of bounds on three dimensional linear codes or (n,r) arcs in PG(2,q)",
  http://web.mat.upc.edu/simeon.michael.ball/codebounds.html (page footer "12 November 2019"; fetched with curl and
  the HTML table parsed programmatically). Rows are r, columns q. q = 11: r=3 21, r=4 32, **r=5 "43 ... 45"**, r=6 56,
  r=7 67, r=8 78, **r=9 "89 ... 90"**, r=10 "100 ... 102". q = 13: r=3 23, **r=4 "38 ... 40"**, r=5 "49 ... 53",
  r=6 "64 ... 66", r=7 79, r=8 92, r=9 105, r=10 "118 ... 119", r=11 "132 ... 133", r=12 "145 ... 147".
  Last amendment: November 2019 (a (144,10)-arc in PG(2,16), Braun). Amendments list Cook (Jan 2012: no (33,4)-,
  (34,4)-arcs in PG(2,11)) and nothing later for q = 11, 13.
* The per-cell justification pages (`45.5.11.html`, `90.9.11.html`, `40.4.13.html`, `43.5.11.html`,
  `89.9.11.html`, ...) return **HTTP 404** on both hosts (`mat-web.upc.edu/people/simeon.michael.ball/` and
  `web.mat.upc.edu/simeon.michael.ball/`). So the provenance of the upper bounds 45 / 90 / 40 cannot be checked from
  the table itself. (45 = (r-1)q+1 and 40 = (r-1)q+1 are the classical prime-q bound for r <= (q+3)/2; 90 for r = 9 >
  (q+3)/2 comes from a different argument that I did not trace.)
* Daskalov & Wassermann, "The best known (n,r)-arcs in PG(2,13)" (PDF linked from Ball's table as `daskalov13.pdf`,
  downloaded; text extracted by zlib-decompressing the PDF streams): lists m_r(2,13) bounds identical to Ball's
  (r=4: 38-40) and **cites Ball's table as the source of the bounds** (so it is not independent). It gives explicit
  point lists, e.g. a (38,4)-arc with secant distribution (24,14,19,24,102) and group of order 12; used in Part 2 for
  validation.

### 1.2 Braun 2021 (the rigidity source) — read in full (arXiv HTML)
* M. Braun, "Update: Some new results on lower bounds on (n,r)-arcs in PG(2,q) for q <= 31", arXiv:2106.05908,
  https://arxiv.org/abs/2106.05908 — only **v1 (10 Jun 2021)**, no journal reference on the arXiv page.
  Its Table 2 "Open cases of m_r(2,q) for q = 11, 13": m_5(2,11) in {43,44,45}, m_9(2,11) in {89,90},
  m_4(2,13) in {38,39,40}, m_5(2,13) in {49..53}, m_6(2,13) in {64,65,66}, m_10(2,13) in {118,119},
  m_11(2,13) in {132,133}, m_12(2,13) in {145,146,147}.
* Method: for every representative of the conjugacy classes of nontrivial cyclic subgroups of PGL(3,q)
  (|Conj(11)| = 132, |Conj(13)| = 184, computed with GAP) an ILP with the orbits as variables was solved with
  **Gurobi**, "runtime less than 3 hours on a 1.2 GHz Intel Core m3". No certificates; floating-point MIP solver;
  no independent re-run reported. For q = 13, r in {5,6,10,11,12} one order-2 group C0 was *not* excluded (solver
  cancelled after 5000 s each).

### 1.3 SOURCE DEFECT: Braun 2021 never states the (39,4) rigidity in its body
The abstract says putative (44,5)-, (90,9)-arcs in PG(2,11) "and (39,4)-arcs in PG(2,13)" are rigid. The body says
verbatim: "We now apply this corollary to the parameters (q,n,r) = (11,44,5), (q,n,r) = (11,90,9), and
(q,n,r) = (13,50,5)" and "Theorem 2. In case of their existence the automorphism groups of (44,5)-arcs, (90,9)-arcs
in PG(2,11), and (50,5)-arcs in PG(2,13) would be trivial of order 1", then "For the remaining parameters
r in {5,6,10,11,12} for q = 13 ..." and Theorem 3 again lists (50,5)-arcs (as "trivial or C0"). So Theorem 2 as
printed names (13,50,5) where (13,39,4) is evidently meant (the abstract and the "remaining r" sentence exclude r = 4
otherwise). Consequence: the rigidity of putative (39,4)-arcs is **asserted, not documented**, and all three
rigidity claims rest on uncertified Gurobi runs. For our purposes: a symmetric (39,4)-arc search is *not* provably
redundant, and re-doing the prescribed-automorphism exclusion with certified tools would itself be a (small)
contribution. Label: PRIOR_ART_FOUND (the claims exist) + NOVELTY_REQUIRES_EXPERT_REVIEW (for any re-verification).

### 1.4 SOURCE DEFECT (scout record): m_10(2,11)
The scout record lists m_10(2,11) in {100,101,102} (Ball's table). Braun 2021 writes "In [6] it was shown that for
the gap 100 <= m_10(2,11) <= 101 a putative (101,10)-arc in PG(2,11) admits ... only the trivial automorphism group",
with [6] = M. Braun, "A note on putative (101,10)-arcs in PG(2,11)", to appear in J. Combin. Math. Combin. Comput.
So by 2021 the specialist community used the upper bound 101, not 102 (source of 101 not traced; the note itself was
not found online). Not a Q-cell, but any future write-up must not quote {100,101,102}.

### 1.5 UNRESOLVED: Daskalov & Jimenez Contreras 2004 on (40;4)-arcs in PG(2,13)
R. N. Daskalov, M. E. Jimenez Contreras, "New (k;r)-arcs in the projective plane of order thirteen", J. Geom. 80
(2004), https://doi.org/10.1007/s00022-004-1779-2. Search-engine abstract snippet: "The last section concerns the
nonexistence of (40; 4)-arcs in PG(2, 13)." Full text **not accessible** (Springer returns a JavaScript client
challenge; academia.edu 403; abstract elided in Crossref / Semantic Scholar / OpenAlex). Ball 2019, Braun 2018/2021
and the later Daskalov-Wassermann note all still list m_4(2,13) <= 40, so the 2004 section is presumably partial
(conditional) or was not accepted. It does not affect Q3: if (40,4)-arcs were excluded, Q3 alone would decide
m_4(2,13); if not, Q3 is still the next step. Must be read before any publication on Q3.

### 1.6 Other checks (nothing resolving the cells)
* Hirschfeld & Thas, "Arcs, caps and generalisations in a finite projective space", arXiv:2503.06243 (v1 8 Mar 2025)
  = Mathematics 13(9) 1489 (the survey the scout could not open): full arXiv HTML text grepped — it treats k-arcs,
  caps, generalised ovals/ovoids; **no** occurrence of (n,r)-arcs of degree r, Braun, Daskalov, or q = 11/13 tables.
* G. R. Cook, "Arcs in a finite projective plane", PhD thesis, Univ. of Sussex (figshare record 23317004, deposited
  2023-06-07; metadata via api.figshare.com): m_4(2,11) = 32 via classification of all (n,3)-arcs of PG(2,11) and
  exhaustive extension; "PG(2,11) ... is the smallest projective plane of prime power order such that the size of the
  largest (n,r)-arc is not known for all r". Nothing on (44,5).
* Csajbok, Kepes, Robin, Sogor, Wang, Williams, "Small 3-fold blocking sets in PG(2,p^n)", arXiv:2512.24689
  (31 Dec 2025): explicitly "We do not deal with the case when n = 1, i.e. projective planes over a field of prime
  order". Relevant reformulation (my derivation, EXPERIMENTAL-free, elementary): the complement of a (90,9)-arc in
  PG(2,11) is a 43-point set meeting every line in >= 3 points, i.e. **Q2 <=> a 3-fold blocking set of size
  4q-1 = 43 in PG(2,11)**; four lines in general position plus two points give a 3-fold blocking set of size 4q = 44
  (their Fig. 1 discussion), i.e. the known (89,9)-arcs. Q2 is thus the t = 3 analogue of the double-blocking-set
  question "size 3p-1 in PG(2,p)" (known for p = 13,19,31,37,43 by Csajbok-Heger, not for p = 11). Ball's 1996
  bound for t-fold blocking sets in PG(2,p) gives only >= tp+t+(p+1)/2 = 42 here.
* T. L. Alderson, arXiv:2511.06193 (Nov 2025), unique extension of arcs: needs (s+2) | q, inapplicable for prime q.
* AI / distributed activity: AlphaEvolve 67-problem paper (Georgiev, Gomez-Serrano, Tao, Wagner, arXiv:2511.02864,
  full HTML grepped): no (n,r)-arcs, no projective-plane problem (only finite-field Kakeya/Nikodym). Searches for
  FunSearch / PatternBoost / LLM-evolution + arcs / blocking sets: nothing. MathOverflow, GitHub: nothing found.
* Exact-parameter searches "(44,5)-arc", "(90,9)-arc", "(39,4)-arc", "m_5(2,11)", "m_4(2,13)", "m_9(2,11)": only
  Braun 2021 hits. Daskalov's latest found paper (Daskalov-Manev 2025, a (37,3)-arc in PG(2,23)) is elsewhere.

### 1.7 Part 1 verdict
still_open = **LIKELY_OPEN** (no resolving source found; newest dated sources listing the cells as open are 2019 /
2021; Ball's table has not been updated since 2019 and its provenance links are dead). Competition risk: low-moderate
(small specialist community: Braun, Daskalov, Wassermann, Kurz, Csajbok-Heger; they have had these cells since
2005-2021 without closing them, but any of them could publish an exhaustive search without warning).

## Part 2 — feasibility pilot

TODO

## Verdict

TODO
