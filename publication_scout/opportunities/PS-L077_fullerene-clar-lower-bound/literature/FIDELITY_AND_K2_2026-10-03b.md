# PS-L077: statement fidelity (K1) and prior-refutation audit (K2), 2026-10-03 (run b)

Auditor: novelty/fidelity agent (literature only; 0.5 CPU). All accesses dated 2026-10-03. HTTP codes are those seen
through this container's proxy. Inspection levels follow NOTES.md (FULL / ABSTRACT / METADATA / SNIPPET /
UNVERIFIED_FROM_MEMORY). One model family produced both the discovery and this audit, so the audit is correlated
evidence, not independent confirmation.

## Verdicts

* **K1 (statement fidelity): OWNER_BLOCKED for the verbatim conjecture text. The kill criterion is NOT triggered.**
  * The CWY abstract was obtained verbatim (via an Internet Archive snapshot of the ScienceDirect landing page). Its
    definitions of fullerene graph, resonant set and Clar number are exactly the ones F01 uses.
  * The paper body, with the conjecture's own wording and number, was not obtained. Every full-text route is blocked
    by a Cloudflare 403, needs an Elsevier API key, or holds no copy.
  * Three secondary sources from two independent groups state the conjecture with no restriction on v and no
    floor/ceiling: GH 2022 verbatim, GH 2025, and Slobodin 2025 ("for all fullerenes").
  * K1 needs two things at once: a restriction in the original **and** the swept range already in print. The second
    part fails whatever the wording says. All isomers with 86 ≤ v ≤ 112 have no published Clar minima. Witek–Podeszwa
    2025 computed ZZ polynomials for all isomers of C80, C90 and C100 but did not publish Clar numbers or minima.
  * C80 Ih (C = 4 < 6) violates the bound under any rounding, so a floor reading cannot rescue the conjecture.
  * Owner action stays: read the body of Discrete Optim. 13 (2014) 49–54. It is **free to read** in Elsevier's open
    archive (Elsevier API metadata: `openArchiveArticle=true`, `openaccessType=Full`, user licence since 2018-08-01).
    ScienceDirect only blocks automated clients, so a human with a browser can open it at no cost, in about 2 minutes.
* **K2 (earlier refutation): no earlier refutation found.** No source states that the conjecture fails. However, the
  earliest printed contradicting data are now pushed back to **December 2017**. Alrowaili's PhD dissertation (MTSU,
  committee chair **Dong Ye**, a CWY author) has Table 4 (p. 82), which gives the minimum Clar number of C44 as **2**,
  below (44−20)/10 = 2.4. It cites CWY only as a computational reference and does not connect the minimum to the
  conjecture.
  * Sources published after Fowler et al. (online Aug 2025) still treat the conjecture as open or ignore it:
    Graver–Hartung, Discrete Math. Chem. 1 (2025) #P1.05, published 14 Oct 2025, which restates it and proves it for
    leapfrogs; Fenton–Graver–Hartung, ADAM 9 (2026) #P1.10, published 12 Jan 2026, no mention; Witek–Podeszwa,
    C 11 (2025) 89, no mention.

Novelty class is unchanged: **literature identification + certified verification**. The F01 "Novelty" paragraph
should now cite Alrowaili 2017/2018 as the first printed minimum C(C44) = 2 (from the conjecturer's own group), ahead
of Fowler et al. 2026.

## Task 1: K1 routes tried for the original CWY text (doi:10.1016/j.disopt.2014.05.002, PII S1572528614000206)

Note: an earlier NOTES entry guessed the PII as S1572528614000231. The correct PII, from the doi.org redirect and the
Elsevier API, is **S1572528614000206**.

| # | route | HTTP / result |
|---|---|---|
| 1 | https://doi.org/10.1016/j.disopt.2014.05.002 | 302 → linkinghub.elsevier.com/retrieve/pii/S1572528614000206 |
| 2 | linkinghub (wrong PII …0231, from earlier guess) | 200, JS redirect page only |
| 3 | https://www.sciencedirect.com/science/article/pii/S1572528614000206 (curl) | 403 (Cloudflare "There was a problem") |
| 4 | same, via WebFetch | 403 |
| 5 | …/pii/S1572528614000206/pdfft?isDTMRedir=true&download=true | 403 |
| 6 | …/pii/S1572528614000206/pdf | 403 |
| 7 | https://reader.elsevier.com/reader/sd/pii/S1572528614000206 | TLS handshake failure |
| 8 | https://api.elsevier.com/content/article/doi/10.1016/j.disopt.2014.05.002 (no key) | 200, **metadata only**: `openaccess=1`, `openArchiveArticle=true`, `openaccessType=Full`, licence elsevier.com/open-access/userlicense/1.0 |
| 9 | Crossref TDM link …/PII:S1572528614000206?httpAccept=text/xml | 200, same metadata-only response (no body without key) |
| 10 | Crossref TDM link …?httpAccept=text/plain | 400 "View parameter specified in request is not valid" |
| 11 | api.elsevier.com …?view=FULL | 401 "Invalid API Key" (no key used; we did not borrow anyone's key) |
| 12 | Crossref metadata api.crossref.org/works/{doi} | 200: licence tdm from 2014-08-01, **vor open-archive from 2018-08-01**; links = the two TDM URLs above |
| 13 | OpenAlex works/doi:… | 200: W2023510183, is_oa=true (bronze), oa_url = doi landing page, pdf_url null, any_repository_has_fulltext=false, cited_by_count 14 |
| 14 | OpenAlex `cites:W2023510183` list | 429 (daily budget exhausted on shared IP), twice |
| 15 | Semantic Scholar paper API | 200: openAccessPdf = doi landing page (BRONZE), abstract elided by publisher, citationCount 11 |
| 16 | Semantic Scholar web page | 403; S2 search API 429 |
| 17 | Unpaywall API | 422 (requires the caller's own e-mail; not supplied, to avoid sending the user's address to a third party) |
| 18 | arXiv API: ti:"resonant hexagons"; au:"Ye Dong" AND fullerene; au:"Carr J" AND fullerene; abs:"Clar number" AND fullerene | 200; **no arXiv version of CWY** (Ye's arXiv fullerene papers are 0801.1483 and 0801.1788 only) |
| 19 | Dong Ye publications page people.mtsu.edu/dongye/publications/ | curl 403 (Cloudflare); WebFetch 200: entry "[18] Packing Resonant Hexagons in Fullerenes (with J. Carr and X. Wang), Discrete Optimization, 13 (2014) 49–54" links only to dx.doi.org; **no preprint** |
| 20 | capone.mtsu.edu/dongye/ ; www.mtsu.edu/faculty/dong-ye | 404 ; 403 |
| 21 | Wayback availability API for the ScienceDirect page | 200: snapshots 2021-04-26 and 2024-04-20 |
| 22 | **Wayback snapshot 20210426200448 of the ScienceDirect page** | 200, 99 KB: **full abstract, keywords, "Under an Elsevier user license, open archive"**; no body text |
| 23 | Wayback snapshot 20240420152709 | 200, 174 KB: JS shell, no body |
| 24 | Wayback CDX for pdf.sciencedirectassets / pii prefix | connection reset / timeout |
| 25 | CORE web search; CORE API v3 | 403 ; 429 |
| 26 | BASE API | "Access denied for IP address" |
| 27 | Google Scholar query "Packing resonant hexagons in fullerenes" | 200; only link is the ScienceDirect page (no [PDF] mirror) |
| 28 | Bing / DuckDuckGo "…" pdf | 200; no PDF mirror found |
| 29 | ResearchGate search | 403 |
| 30 | zbMATH Open API | 200: Zbl 1308.05087, MSC 05C70 05C69 90C10 92E10 90C90; review text "unavailable due to conflicting licenses" |
| 31 | zbMATH web; MathSciNet | 403 ; 200 (geo/consent page, no review) |
| 32 | dblp record journals/disopt/CarrWY14 | 200 (bot-check page) |
| 33 | WebSearch: '"Packing resonant hexagons in fullerenes" conjecture "(n-20)/10"'; 'Carr Wang Ye conjecture … "cyclic 5-edge-cut"' | only ScienceDirect, arXiv 1410.7030, GH 2022, Ye's homepage; no verbatim quote of the conjecture beyond GH 2022 |
| 34 | Works quoting the conjecture (see below) | GH 2022 (verbatim, FULL), GH 2025 (FULL), Slobodin 2025 (FULL), Gao–Li–Zhang 2016 (FULL; quotes only ⌈(n−380)/61⌉) |

Full author names (Wayback page): **Jessica Ann Carr**, Xiaofeng Wang, Dong Ye. Discrete Optimization 13 (Aug 2014)
49–54. Zbl 1308.05087.

### CWY abstract (verbatim from the Wayback copy of ScienceDirect, 2021-04-26 snapshot)

> "A fullerene graph G is a plane cubic graph such that every face is bounded by either a hexagon or a pentagon. A set
> H of disjoint hexagons of G is a resonant set (or sextet pattern) if G − V(H) has a perfect matching. A resonant set
> is a forcing set if G − V(H) has a unique perfect matching. The size of a maximum resonant set is called the Clar
> number of G. In this paper, we show the Clar number of fullerene graphs with a non-trivial cyclic 5-edge-cut is
> (n − 20)/10. Combining a previous result obtained in Kardoš et al. (2009), it is proved in this paper that a
> fullerene has the Clar number at least (n − 380)/61. For leapfrog fullerenes, we show that the Clar number is at
> least n/6 − √(n/5). Further, it is shown that the minimum forcing resonant set has at least two hexagons and the
> bound is tight."

(The HTML-to-text conversion dropped the square root sign in "n/6 − √(n/5)". The reading √(n/5) is confirmed by
Slobodin 2025 §1.1.1: "C0(G) ≥ n/6 − √(n/5) for a leapfrog fullerene".) The abstract does not state the conjecture.

### Secondary quotations of the conjecture (all read in full)

1. Graver & Hartung, MATCH 87 (2022) p. 641: "In [4], Carr, Wang, and Ye proved that the Clar number of a fullerene on
   v vertices is bounded below by (v−380)/61. They further conjectured the following: Conjecture 2.6 [4]: Let G be a
   fullerene graph with v vertices. Then C(G) ≥ (v−20)/10 and equality holds if and only if G contains a non-trivial
   cyclic 5-edge-cut." Abstract: "further conjectured that the sharp lower bound is (v−20)/10".
2. Graver & Hartung, Discrete Math. Chem. 1 (2025) #P1.05, §3 (received 7 Nov 2023, published 14 Oct 2025): "A lower
   bound of (v−380)/61 for the Clar number of a fullerene on v vertices was shown in [2]. The same paper conjectures a
   sharp lower bound of (v−20)/10. This bound was shown to hold for sufficiently long nanotubes in [14]." Then
   "Corollary 3.1. Leapfrog fullerenes easily meet the conjectured lower bound of (v−20)/10 for the Clar number."
3. Slobodin, PhD thesis, U. Victoria 2025, §1.1.1: "Carr, Wang, and Ye [10] … conjectured that C0(G) ≥ (n − 20)/10
   for all fullerenes G on n vertices."

The numbering "Conjecture 2.6" comes from GH 2022's own section numbering (their §2 lists background results 2.1–2.6),
so it is probably GH's label, not CWY's. The original numbering is unknown. **UNVERIFIED: whether CWY numbered the
conjecture, and whether it carries the "iff" equality clause in the original.** Slobodin and GH 2025 quote only the
inequality.

### Partial bound in CWY

From the abstract: C(G) ≥ (n−380)/61 for every fullerene (combining Kardoš–Král'–Miškuf–Sereni 2009, which covers
fullerenes without a non-trivial cyclic 5-edge-cut). Gao–Li–Zhang 2016 quote it as ⌈(n−380)/61⌉. Slobodin attributes
(n−380)/61 for cyclically 6-edge-connected fullerenes to KKMS. Also C = (n−20)/10 **exactly** whenever there is a
non-trivial cyclic 5-edge-cut, and C ≥ n/6 − √(n/5) for leapfrogs.

### Statement-fidelity check: does F01 refute the conjecture as stated?

| element | CWY (abstract) / secondary wording | F01 | match |
|---|---|---|---|
| fullerene | "plane cubic graph such that every face is bounded by either a hexagon or a pentagon" | 3-regular plane graph, faces pentagons and hexagons (buckygen output, 3-connected) | yes. buckygen produces all (5,6)-fullerenes, and every fullerene graph is 3-connected, so nothing is lost |
| resonant set | "set H of disjoint hexagons … G − V(H) has a perfect matching" | same (pairwise vertex-disjoint hexagonal faces; remainder has a perfect matching) | yes. Hexagons are faces in both; F01 checked that 44:38 has no non-facial 6-cycles |
| Clar number | "size of a maximum resonant set" | max \|H\| over resonant sets | yes |
| quantifier | "Let G be a fullerene graph with v vertices" (GH 2022); "for all fullerenes" (Slobodin) | 8 explicit fullerenes | a single fullerene with C < (v−20)/10 refutes it |
| v range | none stated in any secondary source; CWY's own theorem gives equality for cyclic-5-cut fullerenes at every admissible v | 44 ≤ v ≤ 80 | no restriction known; original text unread |
| rounding | no floor/ceiling in any secondary quote | C80 Ih: 4 < 6 = (80−20)/10 = ⌊…⌋ = ⌈…⌉ | **C80 Ih refutes every rounding variant**; the six graphs with v ≢ 0 (mod 10) survive only the weaker floor reading C ≥ ⌊(v−20)/10⌋ (a ceiling reading is stronger and fails at all 8) |
| bound direction | C(G) ≥ (v−20)/10 | C(G) < (v−20)/10, checked as an exact integer comparison 10C < v−20 | yes |

Conclusion: under the wording available from three sources, F01 refutes the conjecture as stated. The only way left to
escape is a restriction in the unread original, for example v ≥ some constant or IPR-only. Even an IPR restriction is
refuted by C80 Ih (80:31924), which is IPR.

## Task 2: K2 and §12 steps 3, 9, 11 (citing works and terminology searches)

### Citers of CWY (union of Semantic Scholar 11, OpenCitations v2 8, plus works found by search; OpenAlex count 14, list call rate-limited)

| citer | level | mentions the (v−20)/10 conjecture? | refutation? |
|---|---|---|---|
| Gao, Li, Zhang, DAM 202 (2016), arXiv 1410.7030 | FULL | no; quotes ⌈(n−380)/61⌉, "seems like this bound can not be attained" | no |
| Ahmadi et al., MATCH 75 (2016) | FULL (prior run) | no; uses (n−380)/61 | no (its minima are wrong) |
| **Alrowaili, PhD dissertation, MTSU, Dec 2017 (deposited 2018-01-30), chair D. Ye** | FULL (PDF text grep + tables) | no; cites CWY only as an ILP Clar reference | no, but **Table 4 prints min Clar(C44) = 2**, which contradicts the conjecture |
| Zhai, Alrowaili, Ye, Appl. Math. Comput. (2018) "Clar structures vs Fries structures in hexagonal systems" | METADATA (no abstract in Crossref; Elsevier) | title is about benzenoids | — |
| Shi, Zhang, Appl. Math. Comput. (2019) "Counting Clar structures of (4,6)-fullerenes" | METADATA | (4,6)-fullerenes, not relevant | — |
| Witek, Kang, Symmetry (2020) | FULL (prior run) | reference list only | no |
| Witek, Molecules 26 (2021) 2524; He, Langner, Witek, JCCS (2021); Langner, Witek arXiv 2103.07271 | ABSTRACT (first two); FULL grep (third: CWY only in reference list [10]) | no | no |
| Shi, "The fullerene graphs with a perfect star packing", Ars Math. Contemp. (2022), arXiv 2103.11304 | FULL grep | reference list only | no |
| Graver, Hartung, MATCH 87 (2022) | FULL (prior run) | yes, open; proved for long nanotubes | no |
| Witek, Podeszwa, Molecules 29 (2024) | FULL (prior run) | no | no |
| Slobodin, PhD thesis U. Victoria (2025) | FULL (prior run) | yes, open | no |
| **Graver, Hartung, Discrete Math. Chem. 1 (2025) #P1.05** (new) | FULL | yes, "conjectures a sharp lower bound", proved for leapfrogs (Cor. 3.1) | no; treats it as open (published 14 Oct 2025) |

Also checked (not CWY citers, or citation not indexed):

| work | level | finding |
|---|---|---|
| Witek, Podeszwa, C 11 (2025) 89 | FULL | ZZ polynomials (hence Clar numbers) for **all** isomers of C80, C90, C100. Only (log K, log C) scatter plots are published (C = Clar count), with no Clar-number minima, no CWY citation, no conjecture. "Data available on request." |
| Fenton, Graver, Hartung, ADAM 9 (2026) #P1.10 "The Clar–Fries mystery" | FULL grep | no mention of CWY or the lower bound; mentions Fowler–Myrvold's Clar program |
| Fowler et al. ADAM 9 (2026) #P1.02 | FULL (prior run) | minima n ≤ 84; Table 4 gives **max** Clar per n ≤ 100; no CWY |
| Hartung PhD thesis, Syracuse 2012 | ABSTRACT (PDF 403) | predates CWY; "a method to calculate the Clar number directly for many infinite families of fullerenes" |
| Kimbrell PhD thesis, Syracuse 2025 | ABSTRACT (PDF 403) | Clar deficit, encircling chains; nothing on the lower bound in the abstract |
| Graver, EJC 28 (2007) "Kekulé structures and the face independence number of a fullerene" | FULL (pp. 1–2 only) | lower bound on Clar numbers of icosahedral leapfrogs (per Ye–Zhang 0801.1788); not read in detail |
| Hartung CV 2023 | FULL grep | "Fullerene Project": "computing the Clar and Fries numbers for infinite classes of fullerenes"; nothing on the lower bound |

Terminology searches run (WebSearch, 2026-10-03), each with no source saying the conjecture fails:
* '"Packing resonant hexagons in fullerenes" conjecture "(n-20)/10"'
* 'Carr Wang Ye conjecture Clar number fullerene "cyclic 5-edge-cut" lower bound conjecture'
* '"Clar number" fullerene "lower bound" conjecture "(n-20)/10" false OR counterexample OR disproved'
* '"Clar number" fullerene conjecture Carr Wang Ye 2025 OR 2026 arXiv minimum Clar number'
* '"Clar number" "C80" icosahedral "Clar number of 4"'
* 'Clar number icosahedral fullerenes Goldberg-Coxeter C80 Ih Clar structure Hartung'
* '"Clar number" "icosahedral fullerenes" formula Goldberg (i,j) Graver'
* 'Graver 2025 Clar numbers leapfrog fullerenes long nanotubes conjecture'
* '"Clar numbers of leapfrog fullerenes" Graver Hartung'
* 'Hartung PhD thesis Syracuse "Clar structure" fullerenes …'
* 'Jessica Carr thesis MTSU …'
* 'Kimbrell "Encircling chains" …'

arXiv API searches: as in route 18.

### Side observation (not ours to verify)

Alrowaili Table 4 (Clar min–max, C20–C60) agrees with Fowler et al. Table 1 for every n from 24 to 60. Her Table 5
(Fries) differs from Fowler et al. at C54: she has 8–12, Fowler et al. have 7–14. One of the two is wrong for Fries at
C54. This does not affect PS-L077.

## Published Clar values and theorems for structured families (controls for the infinite-family agent)

| family | published value / theorem | source (level) |
|---|---|---|
| fullerenes with a non-trivial cyclic 5-edge-cut ((5,0)-nanotube type) | C = (n−20)/10 exactly | CWY 2014 abstract (ABSTRACT) |
| all fullerenes | C ≥ (n−380)/61 | CWY 2014 abstract (ABSTRACT) |
| leapfrog fullerenes L(G), v = 3n | C(L(G)) = α(G), the vertex independence number of G (Thm 2.8); v/8 ≤ C(L(G)) ≤ v/6 − 2, both sharp, from 3n/8 ≤ α ≤ n/2 − 2 (Heckman–Thomas; Fajtlowicz–Larson); **so no leapfrog is a counterexample** (Cor. 3.1) | Graver–Hartung 2025 DMC (FULL) |
| leapfrog fullerenes (weaker) | C ≥ n/6 − √(n/5) | CWY 2014 abstract (ABSTRACT); Slobodin 2025 (FULL) |
| icosahedral leapfrogs | a lower bound on C exists | Graver 2007 EJC (SNIPPET via Ye–Zhang 0801.1788 intro) |
| capped (n,m) nanotubes of length ≥ L(n,m) | C ≥ (v−20)/10 (Table 1 of GH 2022 gives L(n,m)) | Graver–Hartung 2022 (FULL, prior run) |
| upper bound | C ≤ ⌊(n−12)/6⌋ = ⌊n/6⌋ − 2, attained by C60 Ih, C70 D5h and infinitely many; n ≡ 2 (mod 6): ⌊n/6⌋ − 3 | Ye–Zhang 2009 (arXiv 0801.1788, FULL grep); Gao–Li–Zhang 2016 (FULL) |
| C60 Ih (= L(C20) = GC(1,1)) | C = 8 | Fowler et al. 2026 (FULL); Ye–Zhang (FULL); consistent with α(C20) = 8 |
| C70 D5h | C = 9 | Gao–Li–Zhang (FULL) |
| C80, all isomers | Clar range 4–10 | Fowler et al. Table 1 (FULL). The paper does **not** name the C = 4 isomer; that it is Ih 80:31924 is our own finding (F01) |
| max Clar per n ≤ 100 | e.g. 80:4 → 10, 90:99888 → 13, 100:5 → 14 | Fowler et al. Table 4 (FULL) |
| min Clar C20–C60 | 0,2,1,1,1,2,2,2,2,2,3,**2**,3,3,3,4,4,4,4,4 for n = 20,24,…,60 | Alrowaili 2017 Table 4 (FULL) |
| C180 Ih = L(C60) | C = α(C60) by GH 2025 Thm 2.8; α(C60) = 24 is UNVERIFIED_FROM_MEMORY | inference; compute α to confirm |
| C240 Ih = L(C80 Ih) | C = α(C80 Ih) (no published value found) | inference from GH 2025 |

Not found: any published Clar number for non-leapfrog icosahedral fullerenes GC(k,l) with k ≢ l (mod 3) beyond C80
(e.g. C140 I = GC(2,1), C320 = GC(4,0), C380 = GC(3,2)). UNVERIFIED_FROM_MEMORY: an icosahedral GC(k,l) is a leapfrog
iff k ≡ l (mod 3). If true, the leapfrog theorem settles every leapfrog icosahedral case, and the only icosahedral
candidates for more counterexamples are k ≢ l (mod 3). Not found: any closed-form Clar values for Goldberg–Coxeter
transforms of general fullerenes.

## What remains open

1. Owner: read the CWY body (free under the open archive; ScienceDirect blocks automation only). Confirm the
   conjecture's number, the equality clause and any restriction on v.
2. Optional: request the C80/C90/C100 Clar data from Witek–Podeszwa (owner decision; brief §3.4, no contact by
   agents). Their data would replicate F03 independently at v = 90 and 100.
3. Update F01 Novelty and STATUS "Strongest prior art" to add Alrowaili 2017 (first printed min C(C44) = 2, from
   Ye's own group) and Graver–Hartung 2025 (latest "open" restatement plus the leapfrog theorem).
