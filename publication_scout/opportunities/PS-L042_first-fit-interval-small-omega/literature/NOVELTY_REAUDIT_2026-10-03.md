# PS-L042 novelty re-audit (ladder level 8 gate; brief §12 steps 1-9, 11-12; Part C, C9)

Date: 2026-10-03. Auditor: re-audit agent (fresh session; did not write the search code or Lemma C).
Verdict: **PRIOR_ART_COLLISION** (for the *value* FF(4) = 11, and for FF(2) = 4 and FF(3) = 7). No definition mismatch.

## 0. Headline finding

A. Gyárfás and J. Lehel, "On-line and first fit colorings of graphs", J. Graph Theory 12 (1988) 217-227,
DOI 10.1002/jgt.3190120212. Full text read (author-hosted scan,
https://users.renyi.hu/~gyarfas/Cikkek/33_GyarfasLehel_OnLineAndFirstFitColoringsOfGraphs.pdf, 11 pages,
sha256 00d140d173622a4d1f0454875e0875808916efcbed6e91000faf3028d93f7505, accessed 2026-10-03). The quote below was checked
against a rendered image of printed page 223, not only the text extraction.

In Section 3 ("First fit coloring on interval graphs"), p. 222, for a finite family of closed intervals (repeats allowed):

> f(k) = max{χ_FF(𝔉) : ω(𝔉) = k}

where (p. 217) χ_A(G) is "the maximum number of colors used among these colorings", taken over all orderings of the
vertices. On p. 223:

> **Lemma 3.2.** Let 1 ≤ t < k, m = ⌈(t + 1)/2⌉. Then f(k) ≤ f(t) + f(k − m) + 2(k − m).
>
> For small values of k, Lemma 3.2 gives f(2) ≤ 4, f(3) ≤ 7, f(4) ≤ 12, f(5) ≤ 17, etc. These upper bounds are tight
> only for k = 2 and k = 3 **(f(4) = 11)**. [...] We do not prove Lemma 3.2 since the following lemma of W. Just gives
> a better upper bound of f(k).

On p. 222 they also report, as a personal communication from M. Chrobak, the bound χ_FF ≤ w² − 2w + 4 due to
A. Krawczyk. This gives 4, 7, 12 for w = 2, 3, 4.

So the exact values FF(2) = 4, FF(3) = 7 and **FF(4) = 11** were already *stated* in a peer-reviewed 1988 paper, under
the same definition. The paper gives **no proof** of f(4) = 11, i.e. of f(4) ≤ 11 or of the lower bound 11, and gives no
attribution or reference for it. Lemma 3.2, the source of f(2) ≤ 4 and f(3) ≤ 7, is also stated without proof.
The project's ledger had listed this paper (S8) at metadata level only. Kill criterion K1 ("a source already
proving FF(4) = 11") is met for the statement but only partly for a proof. See §5.

## 1. Frozen statement (§12 step 1)

Project definition (deep_dive.md §1): FF(w) = the maximum, over all interval graphs G with ω(G) ≤ w and all
presentation orders, of the number of colours First-Fit uses. Claims under audit:
* FF(2) = 4 (F01 + F02),
* FF(3) = 7, with FF(3) ≤ 7 certified (F02),
* FF(4) ≤ 11 (F03), hence FF(4) = 11 together with the lower bound 11 (F01).

Source wordings:
* Li-Wu 2012 slides 3 and 14-16: "Let FF(k) denote the largest first-fit chromatic number of an interval graph whose
  maximum clique size is k"; "FF(2) = 4 > 3 = 8 − 5", "FF(3) = 12 − 5 = 7", "FF(4) ≥ 16 − 5 = 11".
* Gyárfás-Lehel 1988: f(k) = max{χ_FF(𝔉) : ω(𝔉) = k} over finite families of closed intervals; "(f(4) = 11)".

## 2. Definition reconciliation (the FF(2) = 5 question)

**No source found states FF(2) = 5.** What the sources actually say, by clique size:

| k | value in literature | source (inspection) | interval convention / order |
|---|---|---|---|
| 1 | f(1) = 1 | GL 1988 p. 222 (full text); Li-Wu slide 13 (full text) | closed intervals; worst order |
| 2 | f(2) ≤ 4, tight, so = 4 | GL 1988 p. 223 (full text); Li-Wu slide 14 "FF(2) = 4"; KST 2016 Fig. 3 (4 colours, clique 2) | same |
| 3 | f(3) ≤ 7, tight, so = 7 | GL 1988 p. 223; Li-Wu slide 15 "FF(3) = 12 − 5 = 7"; KST 2016 Fig. 5 (lower bound) | same |
| 4 | f(4) = 11 (no proof given) | GL 1988 p. 223; Li-Wu slide 16 gives only "FF(4) ≥ 11" | same |
| 5 | f(5) ≤ 17 (GL Lemma 3.2), ≥ 15 (Li-Wu slide 17) | full text | same |
| general | ≥ 4k − 9 (Chrobak-Ślusarek, as cited by GL p. 222, Smith 2010 p. 10, Li-Wu slide 4); ≥ 4k − 5 (Li-Wu Thm 1); ≤ 8k − 9 for k ≥ 2 (Li-Wu Thm 2, slides only); ≤ 8k − 3 (Narayanaswamy-Babu); 5 ≤ lim FF(k)/k ≤ 8 (KST 2016) | as listed | same |

Plausible origins of the figure "5 for clique size 2". None of them is a statement about general interval graphs.
* Gyárfás-Lehel define a different parameter g(k) (maximum χ_FF over families whose "depth" ρ is k) and note
  g(1) = 3 ≠ f(1).
* For unit intervals, Chrobak-Ślusarek proved First-Fit uses at most 2ω − 1 colours, tight (GL p. 222; Curbelo
  arXiv:2412.17193 Thm 1.2; Epstein-Levy). That is 3 for ω = 2.
* Kierstead's width-2 poset example forces 3, 4, 5, ... chains under First-Fit (Bosek et al. survey, Fig. 15). Those
  posets are general width-2 posets, not interval orders.
* The bound "4k − 9" is vacuous at k = 2.

Convention check. Every finite interval graph has both a closed-interval and an open-interval representation, so the
graph class, and hence FF(k), does not depend on the open/closed convention. Gyárfás-Lehel allow repeated intervals;
these are twin vertices, which are still interval graphs. "ω = k" (GL, Li-Wu) and "ω ≤ w" (project) give the same
maximum: adding a disjoint k-clique does not change First-Fit's colours on the rest under an order that presents it
last. All three sources maximise over presentation orders, which is equivalent to the Grundy number. **The definitions
match. Verdict on this question: no DEFINITION_MISMATCH.** The project's certified FF(2) ≤ 4 agrees with GL and Li-Wu.

## 3. Search log (all 2026-10-03)

| # | database / tool | query (substance) | result |
|---|---|---|---|
| 1 | WebSearch | First-Fit chain partition interval orders width 2, at most 4 chains | DMW, Joret-Milans, Bosek et al.; no small exact values |
| 2 | WebSearch | Chrobak Ślusarek 1988 first-fit interval clique 2 | CS: R ≥ 4; unit-interval 2ω − 1; no FF(2) = 5 |
| 3 | WebSearch | Grundy number interval graphs bounded clique number exact small values | only general bounds |
| 4 | direct download | Li-Wu slides, Smith 2010 thesis, KST arXiv 1506.00192 (pdftotext + grep for FF(, Chrobak, clique size, exact) | see source table |
| 5 | WebSearch (extended) | "first-fit" interval "clique size 2"/"ω = 2" at most four colours | Epstein-Levy survey (read): no small values |
| 6 | Semantic Scholar API | forward citations of KST 2016 (20), Narayanaswamy-Babu 2008 (53), Kierstead-Qin 1995 (79) | titles screened; candidates read below |
| 7 | OpenAlex API | cites: KST (W1538696493, 24 citations), N-B (W2013393952, 48) | daily budget exhausted, so lists not retrieved (counts only) |
| 8 | Crossref API | first-fit chromatic number interval graphs, author Wu | no Li-Wu first-fit paper |
| 9 | Yaokun Wu homepage (Papers.php, Talks.php) | full publication and talk lists, grep first-fit / Grundy / interval | only the 2012 talk; **no first-fit paper by Li-Wu** |
| 10 | WebSearch | Peng Li / Yaokun Wu first-fit 8k − 9; Peng Li thesis (English + Chinese terms) | nothing |
| 11 | dblp API | Yaokun Wu | blocked by bot protection (Anubis) |
| 12 | arXiv API | abs:"first-fit" AND interval (17); "first fit" AND interval (17); grundy AND interval (2); "first-fit" AND chain (12); "first-fit" AND poset (6); "online coloring" AND interval (5); "greedy coloring" AND interval (0); "grundy number" AND clique (2); "first-fit" AND wall (0) | relevant: 2412.17193, 2608.29603, 1802.09503, 2111.04790, 1810.03807, 1006.5704, 1111.2370, 1506.00192, 1211.0297; none gives small exact values for general interval graphs |
| 13 | WebSearch (extended) | first-fit interval clique number 4 at most 11 colours, computer-assisted, Grundy | led to the Gyárfás-Lehel scan, **read in full: collision** |
| 14 | WebSearch | interval orders first-fit width 3 "7 chains" / width 4 "11 chains" | nothing |
| 15 | WebSearch | Gyárfás-Lehel f(4) 11, Krawczyk w² − 2w + 4 | no secondary source repeating f(4) = 11 found |
| 16 | direct download | Bosek-Felsner-Kloch-Krawczyk-Matecki-Micek survey (TU Berlin copy) | §7 First-Fit: no small values; Problem 4 states only 4.99w..8w |
| 17 | direct download | Kierstead-Qin 1995 (ScienceDirect, CORE) | HTTP 403: not inspected |
| 18 | direct download | Trotter 135-First-fit.pdf, 127.pdf (math.gatech.edu) | 404 |

## 4. Source table (accessed 2026-10-03)

| id | authors, year | title | venue | DOI / URL | inspection level | relevance |
|---|---|---|---|---|---|---|
| GL | A. Gyárfás, J. Lehel, 1988 | On-line and first fit colorings of graphs | J. Graph Theory 12(2) 217-227 (peer reviewed) | 10.1002/jgt.3190120212; scan at users.renyi.hu (sha256 00d140d1...) | **full text** (Sections 1 and 3 read, p. 223 checked as an image) | **states f(2) ≤ 4, f(3) ≤ 7 tight, and f(4) = 11; no proof** |
| LW | P. Li, Y. Wu, 2012 | First-Fit chromatic number of interval graphs (talk slides, 20 June 2012) | talk, not peer reviewed | https://math.sjtu.edu.cn/faculty/ykwu/data/Talk/20120620.pdf (sha256 5040f460...) | full text | FF(2) = 4, FF(3) = 7, FF(4) ≥ 11; does not cite GL's f(4) = 11 |
| KST | H. A. Kierstead, D. A. Smith, W. T. Trotter, 2016 | First-fit coloring on interval graphs has performance ratio at least 5 | European J. Combin. 51, 236-254 | 10.1016/j.ejc.2015.05.015; arXiv:1506.00192 (sha256 33dcbb36...) | full text (grep of whole text; §§1-2 read) | Fig. 3: 4 colours at clique 2; Fig. 5: 7 colours at clique 3; no exact values claimed |
| SM | D. A. Smith, 2010 | The first-fit algorithm uses many colors on some interval graphs | PhD thesis, Arizona State Univ. | CloudFront PDF (sha256 c402feb1..., same file as the Codex review) | full-text grep + pp. 10-11 read | CS ≥ 4k − 9; no small exact values |
| BS | B. Bosek, S. Felsner, K. Kloch, T. Krawczyk, G. Matecki, P. Micek, 2012 | On-line chain partitions of orders: a survey | Order 29, 49-73 | 10.1007/s11083-011-9197-1; https://page.math.tu-berlin.de/~felsner/Paper/ol-survey.pdf (sha256 b7cc677c...) | full text of §7 + grep | no small exact values for interval orders |
| EL | L. Epstein, M. Levy, 2005 | Online interval coloring and variants | ICALP 2005, LNCS (peer reviewed) | 10.1007/11523468_49; https://math.haifa.ac.il/lea/cibbsr.pdf | full-text grep | FF on unit intervals 2ω − 1 |
| CU | I. R. Curbelo, 2024 (v3 2026) | Online coloring of short interval graphs and two-count interval graphs | arXiv:2412.17193v3 | arXiv | full-text grep + §1.1 read | CS unit-interval 2ω − 1; no small values |
| YE | X. Ye, Y. Xu, Z. Wang, J. Zheng, Y. Li, 2026 | FirstFit online coloring in the random order model | arXiv:2608.29603v1 | arXiv | full-text grep | unit intervals only |
| BKLMO | R. Belmonte, E. J. Kim, M. Lampis, V. Mitsou, Y. Otachi, 2020 | Grundy distinguishes treewidth from pathwidth | ESA 2020 / arXiv:2008.07425 | 10.4230/LIPIcs.ESA.2020.38 | grep only | cites KST and N-B; no small values |
| AS | (authors not re-read in this session), 2018 | Online coloring of short intervals | arXiv:1802.09503v4 | arXiv | grep only | no small values (authorship UNVERIFIED) |
| CS | M. Chrobak, M. Ślusarek, 1988 | On some packing problems related to dynamic storage allocation | RAIRO Inform. Théor. Appl. 22, 487-499 | not retrieved | metadata via GL, KST, SM | R ≥ 4 (4k − 9); FF ≤ 2ω − 1 on unit intervals |
| NB | N. S. Narayanaswamy, R. Subhash Babu, 2008 | A note on first-fit coloring of interval graphs | Order 25, 49-53 | 10.1007/s11083-008-9076-6 | metadata | ≤ 8k − 3 |
| KQ | H. A. Kierstead, J. Qin, 1995 | Coloring interval graphs with First-Fit | Discrete Math. 144, 47-57 | 10.1016/0012-365X(94)00285-Q | metadata (PDF 403) | ≤ 25.72k; small values NOT CHECKED |
| K88 | H. A. Kierstead, 1988 | The linearity of first-fit coloring of interval graphs | SIAM J. Discrete Math. 1, 526-530 (zbMATH 0664.68067) | 10.1137/0401048 | metadata (MaRDI portal) | ≤ 40k; small values NOT CHECKED |
| SL93 | M. Ślusarek, 1993 | lower bound 4.45 for First-Fit on intervals | Zeszyty Nauk. UJ Prace Inform. (UNVERIFIED_FROM_MEMORY) | - | not located | possible place for small values: human gate |

Note on AS: the authorship of arXiv:1802.09503 was not re-read in this session. It is not material.

## 5. Claim-by-claim novelty matrix

| claim | prior statement | prior proof located? | novelty class (§10) |
|---|---|---|---|
| FF(2) = 4 | GL 1988 (f(2) ≤ 4, tight); Li-Wu 2012 | GL: upper bound follows from Lemma 3.2, which GL state without proof; also from Krawczyk's w² − 2w + 4 (unpublished, reported by GL). Lower bound: KST Fig. 3 and folklore | known result; project = independent certified re-proof (rediscovery) |
| FF(3) = 7 | GL 1988 (f(3) ≤ 7, tight); Li-Wu 2012 | same as above: the upper bound is derived from an unproved lemma or an unpublished bound | known result; certified proof is at most a "new proof of a known result" |
| FF(4) ≤ 11 (upper bound) | GL 1988, implicit in "(f(4) = 11)" | **no proof in GL**, no attribution; nothing found elsewhere | stated result; the certified proof is apparently the first written proof, but "apparently new; specialist bibliographic confirmation required" applies only to the *proof*, not the statement |
| FF(4) = 11 | **GL 1988 p. 223** | lower bound 11 constructed in Li-Wu 2012 slides (M4); upper bound unproved in the literature located | **PRIOR_ART_COLLISION** as a value; not a new result |

Consequences for the project's documents. The following statements are now false and must be corrected:
* README "sources inspected before this result stated only FF(4) >= 11";
* F03 "Novelty class: new result (provisional)";
* STATUS "High-value signal ... FF(4) = 11, apparently not in the literature";
* deep_dive §6 "the latter appears not to be stated anywhere".

F03 should be relabelled: "certified proof of the value f(4) = 11 stated without proof by Gyárfás-Lehel (1988)". The
honest residual contribution is a complete, machine-checked proof (Lemma C + inductive invariant) of three values
stated in the literature without accessible proofs, plus the decision procedure. Its publishability is now doubtful:
at most a short note or arXiv record, and a human must judge it.

## 6. Conclusion

* **Value FF(4) = 11: PRIOR_ART_COLLISION** (Gyárfás-Lehel 1988, J. Graph Theory, p. 223, same definition).
  FF(2) = 4 and FF(3) = 7 are also known from the same source and from Li-Wu 2012.
* **Certified proof of FF(4) ≤ 11 (and FF(3) ≤ 7):** apparently new as a *written proof*; specialist bibliographic
  confirmation required. GL give no proof and no reference, so the claim may come from an unpublished computation or a
  personal communication (Chrobak, Krawczyk or Ślusarek), which a specialist may know.
* **Definition mismatch: none.** No source says FF(2) = 5. The project's definition coincides with GL's f(k) and
  Li-Wu's FF(k).

Recommended label for F03: rediscovery of a stated value, with a new certified proof. Recommended level: stays at 7.
The level-8 gate fails as a "new result" and passes only for a reframed "first written proof" claim. Per K1:
PRIOR_ART_COLLISION, then PARK or RETIRE_OR_REFRAME. This is the owner's decision.

## 7. Remaining human gates

1. MathSciNet / zbMATH. Check the reviews of GL 1988 (zbMATH 0661.05032? UNVERIFIED_FROM_MEMORY) and all items citing
   it for a proof of f(4) = 11 or f(4) ≤ 11. Also look up Ślusarek's 1993 4.45 paper, Chrobak-Ślusarek 1988 (RAIRO),
   the CS 1984 manuscript, and any Krawczyk note on w² − 2w + 4.
2. Kierstead-Qin 1995 and Kierstead 1988: full text not inspected (403). Check for small exact values.
3. OpenAlex citation lists were not retrieved (rate limit). Semantic Scholar lists were screened by title only.
4. Expert question for an interval-colouring specialist (e.g. via the owner, no contact by agents): "Is a proof of
   Gyárfás-Lehel's f(4) = 11 known?" Only the owner may decide on any contact.
5. Correct the project documents listed in §5 before any external use.

## Skeptic pass

Skeptic agent, 2026-10-03 (accessed date for every source below). The working assumption was that FF(4) = 11, or the
bound FF(4) <= 11, is already known, and the job was to find where. The search covered the Grundy-number literature,
First-Fit chain partitioning of interval orders (the equivalent poset formulation), the dynamic-storage-allocation
(DSA) literature, surveys and problem lists, theses, and Chinese-language sources. Nothing was computed. Agents contacted no
one.

### S.1 Re-verification of the auditor's key source

* **GL 1988 p. 223 (re-checked).** I re-extracted the text from the same file (gl.pdf, sha256 00d140d1...7505,
  author-hosted scan) and confirmed it reads: "For small values of k, Lemma 3.2 gives f(2) <= 4, f(3) <= 7,
  f(4) <= 12, f(5) <= 17, etc. These upper bounds are tight only for k = 2 and k = 3 (f(4) = 11). ... We do not prove
  Lemma 3.2". The OCR renders "<=" as "~". The surrounding text p. 222 also checks out:
  * f(k) = max{chi_FF(F) : omega(F) = k} over finite families of closed intervals, multiplicities allowed;
  * the Krawczyk bound w^2 - 2w + 4 is attributed to "M. Chrobak, personal communication";
  * CS's 4w - 9 bound is cited to the 1984 manuscript [5].
  Inspection level: full text (OCR) of §3. **Confirmed.**
* **Skeptical reading of the parenthetical.** "(f(4) = 11)" has no proof and no attribution. A reading as a slip for
  "f(4) >= 11" is conceivable. The sentence structure ("tight only for k = 2 and k = 3") is still a clear assertion
  that f(4) < 12, so under the literal reading the exact value is stated. Either way, a prior *statement* of the value
  11 exists, so K1 is met for the statement.

### S.2 Additional searches and results

| # | Search / source | Inspection level | Result |
|---|---|---|---|
| 1 | WebSearch "first-fit chain partition interval orders width 2 3 4 exact value" | snippet | Only asymptotic bounds (40w, 26w, 10w, 8w; 5w lower). No small-width values. |
| 2 | WebSearch "Grundy number interval graphs clique number 4 '11' first-fit" | snippet | Generic Grundy papers (Havet-Sampaio, Bonnet et al., Zaker). No interval small values. |
| 3 | WebSearch `"first-fit" interval graphs "f(4) = 11" OR "FF(4)=11" OR "11 colors"` | snippet | No hit containing the value. |
| 4 | WebSearch (Chinese) 区间图 首次适应 着色 团数 4 11种颜色 | snippet | No Chinese-language source with small values. |
| 5 | WebSearch for Kierstead "Coloring graphs on-line" (LNCS 1442, 1998) and "Combinatorics of intervals, preliminary version" (2003) | snippet | No PDF located for either. Both cite GL 1988 per Semantic Scholar. **Not inspected (human gate).** |
| 6 | Semantic Scholar: all 222 citing records of GL 1988 (DOI 10.1002/jgt.3190120212), retrieved in 2 pages | metadata (titles) | Screened by title. No title suggests small exact values or a proof of f(4) <= 11. Candidates to inspect (not retrieved): Kierstead 1998 survey chapters (LNCS 1442; Handbook of Recursive Mathematics ch. 18); "Combinatorics of intervals" 2003 notes; Jensen-Toft "Graph Coloring Problems" (1994); "Open problems on graph coloring for special graph classes" (2015). |
| 7 | Dujmović-Joret-Wood, arXiv:1111.2370v3 (Order 2012) | full-text grep | Interval orders only via 8w (PRV / BKT / N-B). Width-2 construction is Kierstead's general-poset one. No small interval-order values. |
| 8 | Joret-Milans, arXiv:1006.5704v3; Milans-Wigal, arXiv:1810.03807v1 | full-text grep | Width-2 results concern FF(w, Q) for forbidden Q, not interval orders. No small values. |
| 9 | Bosek et al. survey (Order 29, 2012), file olsurvey.pdf, re-grepped | full-text grep | History "O(w^2) by Woodall, 40w, 26w, 10w, 8w"; CS 4.4w; KT 4.99w. **No small exact values for interval orders of width 2, 3 or 4.** |
| 10 | Chrobak-Ślusarek 1988, "On some packing problem related to dynamic storage allocation", RAIRO ITA 22(4) 487-499, DOI 10.1051/ita/1988220404871, Numdam ITA_1988__22_4_487_0 (sha256 a602a4ab...b1ac) | **full text (new; the auditor had metadata only)** | Model: half-open integer blocks [f, l). FF = lowest free address, density D = clique number, so the model is identical to the project's. Lemma 2: FF(V_n) >= 3n - 2 for n = 1..7, giving 4, 7, **10** at n = 2, 3, 4, and >= 4n - 9 for n >= 8. §5 notes "a complicated extension" gives a ratio >= 4.4. **No upper bounds for small n and no exact values.** The paper does not contain FF(4) = 11 or FF(4) >= 11. |
| 11 | Trotter, "Some of my favorite combinatorial problems for posets", Order & Geometry 2016 slides (orderandgeometry2016.tcs.uj.edu.pl, sha256 de2f0b97...) | full text | Problem (1) "Woodall '76: FF(k)". Known bounds stated only as (5 - o(1))k <= FF(k) <= 8k - 4 (upper-bound credit includes Howard). **No small values.** |
| 12 | Trotter research-problems page, people.math.gatech.edu/~trotter/rprob.html (live copy, sha256 f4528af0...) | full text | History: Woodall 1976 O(k log k); Kierstead 40k; KQ 25.8k; CS 4k - 9 (k >= 4) and 4.4k - C; PRV 10k; BKT 8k; N-B 8k - 3; Howard 8k - 4; KT 4.99k; KST 5k. **No small exact values. GL's f(4) = 11 is not mentioned.** Li-Wu 2012 cite this page as their source. |
| 13 | Li-Wu 2012 slides (re-read §1) | full text | Slide 15 "FF(3) = 12 - 5 = 7"; slide 16 "**FF(4) >= 16 - 5 = 11**", a lower bound only. Specialists working on exactly this function in 2012 did not claim FF(4) = 11 and did not cite GL's statement. |
| 14 | Smith 2010 thesis §1.6 and §2.1 (re-read) | full text pp. 8-10 | States the interval-graph ↔ interval-order equivalence explicitly: a colour class is a chain, a clique is an antichain, and the width equals omega. Credits the problem to Woodall 1973 (BCC Problem 4) and to McIlroy's 1968 memo via Coffman 1983. **No small values.** |
| 15 | Witsenhausen, "On Woodall's interval problem", JCTA 21 (1976) 222-229, DOI 10.1016/0097-3165(76)90066-2 | metadata only (ScienceDirect returned a bot wall / HTTP 403; abstract elided in S2 and OpenAlex) | Gives R >= 4 (per KST and Smith). **Not inspected. It may contain small-k values (human gate).** |
| 16 | Woodall, "The Bay Restaurant - a linear storage problem", Amer. Math. Monthly 81 (1974) 240-246, DOI 10.1080/00029890.1974.11993538; Woodall, BCC 1973 Problem 4 (LMS LN 13, p. 202) | metadata | Origin of the problem; O(k log k) per Trotter. **Not inspected (closed access). Human gate.** |
| 17 | Grep of arXiv:2401.05648v6 (on-line colouring of unit interval graphs, DMTCS; authors not re-read) and of Kierstead et al. 1995, SIAM J. Discrete Math. 8, 485-498, "On-line and first-fit coloring of graphs that do not induce P5" (trotter.math.gatech.edu/papers/99.pdf; author list UNVERIFIED beyond first author H. A. Kierstead) | full-text grep | Background on FF and interval graphs only. No small values. |
| 18 | arXiv API: abs:grundy AND abs:interval (2 hits); first fit interval clique (1); first fit chain partition (10); first fit interval orders (93, mostly noise) | abstract / title | No paper reports small exact FF values or a computer search for them. |

### S.3 Definition check (skeptic)

* **Open versus closed, real versus integer endpoints.** GL use closed real intervals with multiplicities; CS 1988
  use half-open integer blocks [f, l); the project uses its own convention. For finite families the intersection
  graphs realisable are the same (perturb endpoints), so f(k) is unchanged.
* **Order of presentation.** GL define chi_FF through "a partition produced by FF", meaning some presentation order
  produces it. That is the worst case over orders, which is the Grundy number, and it is the project's FF(k).
* **Poset formulation.** FF chain partitioning of interval orders of width w is the same quantity as FF(w)
  (Smith 2010 §2.1). The poset literature (items 1, 7, 8, 9) reports no small-width values.
* **omega = k versus omega <= k.** These agree, since f is monotone (add a disjoint k-clique).
* **Conclusion: no DEFINITION_MISMATCH.** GL's f(k) is the project's FF(k).

### S.4 Skeptic findings

1. **The collision stands.** GL 1988 p. 223 states f(4) = 11 for the same quantity. I found no source that
   contradicts it.
2. **No proof found anywhere.** No proof of f(4) <= 11 (or of f(3) <= 7 other than via GL's unproved Lemma 3.2 or
   Krawczyk's unpublished w^2 - 2w + 4) was found in the new sources: CS 1988 full text, the Trotter problem
   page and slides, the DJW, JM and MW poset papers, the survey, or 222 citing titles.
3. **The later literature did not absorb GL's statement.** CS 1988 (revised May 1988) has only >= 10 for n = 4.
   Li-Wu 2012 give only FF(4) >= 11. Trotter's 2016 slides and problem page list no small values. GL's parenthetical
   seems to have gone unnoticed by later authors. This slightly strengthens the residual claim that the project's
   certified proof is the first written proof of FF(4) <= 11, though that still needs specialist confirmation. It
   does not remove the prior statement.
4. **The auditor's summary phrase "FF(4) = 11 [is a] known value" needs a qualifier.** The value is *stated* (GL 1988),
   with no located proof. The lower bound 11 is in Li-Wu 2012 (slides, not refereed), and possibly implicitly in GL.
5. **New human gates.**
   * Witsenhausen 1976 (JCTA, open archive but blocked here).
   * Woodall 1974 AMM and BCC 1973 Problem 4.
   * Kierstead 1998 survey chapters.
   * "Combinatorics of intervals" 2003 notes.
   * Coffman 1983 SIAM Review.

   Any of these could hold small-k values or the origin of GL's f(4) = 11.

### S.5 Effect on project documents

I agree with the auditor's §5 list of statements to correct. Add: "Chrobak-Ślusarek 1988 (full text, Numdam) gives
only FF(n) >= 3n - 2 for n <= 7, so FF(4) >= 10. Upper bounds for small n are absent." SOURCES.md should upgrade CS
from metadata to full text. (This pass does not edit those files.)

**Skeptic verdict: PRIOR_ART_COLLISION.** The value FF(4) = 11 is stated, for the identical definition, in
Gyárfás-Lehel 1988, J. Graph Theory 12, p. 223. No prior proof of FF(4) <= 11 was found. The project's certified proof
is at most "first written proof of a stated value", which needs specialist confirmation.
