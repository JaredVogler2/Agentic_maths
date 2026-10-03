# PS-L025 novelty re-audit by substance (brief §12 steps 1-12, C9), 2026-10-03

Run `claude/jolly-faraday-ajtslt`, task PS-L025 level-8 re-audit. All accesses on 2026-10-03 (UTC). Raw API
responses and downloaded PDFs were kept in the session scratchpad only (not committed; SHA-256 prefixes given).
Nothing was posted and no one was contacted. **All search, reading and judgement here is by one model family
(Claude); it is correlated with the earlier audits (SOURCES.md, FORWARD_CITATIONS_2026-10-03.md, red team) and is
not independent bibliographic confirmation.**

This audit extends, and does not repeat, `SOURCES.md` (S1-S11) and `FORWARD_CITATIONS_2026-10-03.md` (Q1-Q9, C1-C10).

## 0. Frozen claims (§12 step 1)

Model: ADLM 2026 [S1] Sec. 1.2.2: line [0,1], uniform work, n workers with constant speeds, no overtaking (blocking),
instantaneous walk-back, reset when worker n reaches 1. Reset map x'_{i+1} = min_{j>=i}(x_j + (v_j/v_n)(1 - x_n)).

| id | claim (from manuscript/THEOREM_A_WRITEUP.md and findings) |
|---|---|
| **Theorem A** (F03+F06) | n = 4, v1 > v2 > v3 > v4 > 0: every orbit, after finitely many resets, lies *exactly* on one of five periodic orbits: the standard 4-cycle, the balanced fixed point (only if started there), a 4-cycle with one zero gap, a 4-cycle with two adjacent zero gaps, a 2-cycle with two opposite zero gaps. No other asymptotic behaviour. |
| **F06** | All four exceptional orbits exist for every strictly decreasing speed vector ("exactly four"). |
| **A′** (F07) | Same conclusion for v1 > v2 ≥ v3 ≥ v4, v2 > v4 (four exceptional orbits if v3 > v4, three if v3 = v4); fails at v2 = v3 = v4. |
| **F05** | At ties v2 = v3 = v4 (e.g. v = (2,1,1,1)) a continuum of neutral period-4 orbits exists and captures orbits. |
| **F02** | n = 4: exactly certified attracting cycles of periods 2, 5, 6, 8, 9, 14, 23, 39, 65, 184 at explicit speed vectors; coexisting 8- and 9-cycles; the speed order does not determine the attractor. |

## 1. Search strategy and queries (new in this audit)

Substance-first: the object searched for is "any result describing the long-run behaviour of the Bartholdi-Eisenstein
reset map (or an equivalent self-balancing / TSS / work-sharing line) for >= 3 workers in a non-slowest-to-fastest
order", plus any generic theorem that would imply Theorem A.

| # | channel | query / endpoint | result |
|---|---|---|---|
| A1 | Semantic Scholar API | `paper/DOI:10.1287/opre.47.3.488/citations?fields=title,year,abstract,externalIds,venue,authors` (2 pages) and `paper/DOI:10.1287/opre.44.1.21/citations?...abstract...` (4 pages) | 118 + 351 rows, **371 unique citing works**. Earlier audit screened titles only; this time abstracts were pulled. Keyword filter (dynamic, converg, cycle, cyclic, chao, periodic, fixed point, orbit, three, four, n workers, attract, stabil, asymptot, balance point, self-balanc, piecewise) on title+abstract: **96 hits, 54 with an abstract**. All 96 listed in §2.2; every abstract read. |
| A2 | Semantic Scholar batch | 9 no-abstract dynamics-type citers (TLDR / openAccessPdf) | No open PDFs; TLDRs in §2.2. |
| A3 | Semantic Scholar search | `paper/search?query=bucket brigade ...` | 429 (rate limit) after 6 retries: not used. |
| A4 | OpenAlex | `works?filter=cites:W2099795393` (BBE99), `works?search=...` | **blocked**: "Insufficient budget" (shared IP budget; resets midnight UTC). Same as in the earlier audit. |
| A5 | zbMATH Open API (`api.zbmath.org/v1/document/_search`) | "bucket brigade" (28 docs), "bucket brigades" (9), "self-balancing production line" (5), "work sharing workers line" (1), "worksharing" (57, all off-topic), "Hirotani" (0 relevant); summaries of 1014.90027, 1242.90072, 1419.90052; `rf:` (cited-by) query | All 28+9+5 bucket-brigade/self-balancing documents screened (list in §2.3). zbMATH **cited-by** (`rf:`) not supported by the API (404); the web interface is behind a Cloudflare check: **blocked**. |
| A6 | Crossref API | `query.bibliographic=bucket brigade workers` (200 rows), `=self-balancing production line` (100 rows); single-DOI lookups | Screened by title; found Zavadlav-McClain-Thomas 1996 Management Science (N2) and several order-picking papers. Confirms BBE99 is Operations Research **47(3)**:488-491 and that BE96 is Operations Research 44(1). |
| A7 | HAL API | `q="bucket brigades"` with abstracts | 7 records (Bratcu, Dolgui, Mînzu); no full texts deposited for the IJPR/JIM papers; one French abstract read (N9). |
| A8 | arXiv API | `all:"bucket brigade"` (38, newest first), `abs:workers AND abs:"fixed point" AND abs:"production line"`, `abs:"self-organizing" AND abs:workers AND abs:line AND abs:periodic`, `abs:"hand-off" AND abs:workers`, `abs:"work sharing" AND abs:periodic`; `id_list=2604.17127` | No new production-line paper since 2026-08-27 (S7). S1 still **v1 only** (updated 2026-04-18). |
| A9 | Bartholdi author directory | `www2.isye.gatech.edu/~jjb/bucket-brigades/papers/` (full listing, 21 files) and `resources.html` | Read/grepped the 6 files not read before (N3, N4 and four others, §2.1). |
| A10 | Theses | Georgia Tech repository (Lim 2005, full PDF obtained), TAMU (Hong 2010, Cloudflare-blocked), SMU etd_coll/761 (503), ASU KEEP (no record found), ProQuest (search snippets only), Hiroshima repository | N1 read; others recorded as blocked (§5). |
| A11 | WebSearch (US index), 17 queries | "Bartholdi Eisenstein 1996 Management Science 42(12) bucket brigade"; "bucket brigade workers ordered fastest to slowest dynamics periodic orbit theorem" (ext.); "\"bucket brigade\" \"faster workers\" blocked \"slowest worker\" cycle convergence proof n workers" (ext.); "bucket brigade order picking hand-off dynamics Hong Johnson Peters walk back"; "Armbruster Gel Murakami bucket brigades non-constant velocities dynamics"; "Armbruster \"Dynamical systems and production systems\" ..."; "Peters \"Hybrid systems modeling manufacturing and front dynamics\" ..."; "dissertation thesis \"bucket brigade\" ... Lim Yun Fong 2006"; "\"bucket brigades\" thesis OR dissertation ... site:repository.gatech.edu OR site:keep.lib.asu.edu OR site:proquest.com" (ext.); "Ostolaza McClain Thomas dynamic line balancing worksharing ..."; "\"bucket brigade\" OR \"self-balancing line\" three or more workers \"non-convergence\" OR \"limit cycle\" ... piecewise linear" (ext.); Japanese: "J-STAGE 自己バランス 生産ライン バケツリレー 作業者 収束 周期"; "Hirotani Daisuke doctoral thesis ..."; "\"bucket brigade\" \"Toyota Sewn Products\" TSS ..."; "\"Some Results On The Modelling Of TSS Manufacturing Lines\" Bratcu"; "piecewise affine map finitely many periodic orbits ... eventually periodic ..."; "\"bucket brigade\" Bunimovich ... \"n workers\" follow-up"; "proquest dissertation \"bucket brigade\" ..."; "\"bucket brigade\" \"four workers\" OR \"4 workers\" fastest slowest ... \"2-cycle\" ..." (ext.); "Arizona State University thesis bucket brigades ..." | New relevant hits: Lim 2005 thesis (N1), Childress 2005 course notes (N5-N7), Zavadlav et al. 1996 (N2), Mînzu-Bratcu 2000 (N8, blocked), Hirotani et al. 2010 JIMA (N10), piecewise-contraction literature (N12). Nothing proves an n >= 4 classification. |
| A12 | Google Scholar, BASE, CORE | direct requests | Scholar 302 (consent/bot wall), BASE bot check, CORE 403: **blocked**. |

Citation discrepancies in the task text (recorded, not guessed around): (i) "Bartholdi & Eisenstein 1996, Management
Science 42(12)": no such paper was found in Bartholdi's own primary-reference list, Crossref, zbMATH or web search; the
1996 Bartholdi-Eisenstein paper is Operations Research 44(1):21-34 (DOI 10.1287/opre.44.1.21), and the only 1996
Management Science self-balancing-line paper found is Zavadlav-McClain-Thomas, MS 42(8) (N2). (ii) BBE99 is Operations
Research 47(**3**):488-491 (Crossref, zbMATH 1014.90027), not 47(4). Forward citations were therefore run on the two
verified DOIs.

## 2. Sources

### 2.1 New material sources (not in SOURCES.md or FORWARD_CITATIONS)

| # | authors, year, title | venue | DOI / URL | peer rev. | inspection | relevance |
|---|---|---|---|---|---|---|
| N1 | Y.F. Lim (2005), "Some Generalizations of Bucket Brigade Assembly Lines" | PhD thesis, Georgia Institute of Technology (advisers Bartholdi, Eisenstein), 145 pp. | https://repository.gatech.edu/entities/publication/dc20f191-3b1a-4771-b6e1-05783339aa8b (pdf sha256 f0154ec6...b989a) | thesis | **full text** (pdftotext; Ch. 1 survey §§1.1-1.5 read; whole text keyword-searched) | The thesis written by the BB group's student. §1.3 restates BBE99 (n = 2: fixed point or 2-cycle; n = 3: fixed point or k-cycles). §1.5.2 (orders other than slowest-to-fastest) surveys only Armbruster-Gel (2 workers). Chs. 2-5: in-trees, finite walk-back chaos (2 workers), order picking. **No n >= 4 result in a non-sorted order**; no occurrence of "fastest to slowest", "four workers" or "more than three". |
| N2 | E. Zavadlav, J.O. McClain, L.J. Thomas (1996), "Self-buffering, self-balancing, self-flushing production lines" | Management Science 42(8):1151-1164 | 10.1287/mnsc.42.8.1151; zbMATH 0880.90064 | yes | abstract (Crossref) | Older terminology (worksharing, U-lines, more workers than machines); Markovian and simulation models, discrete stations. Different model; no deterministic reset-map classification. |
| N3 | J.J. Bartholdi III, D.D. Eisenstein, Y.F. Lim (2006 working paper, v9), "Chaos and convergence in bucket brigades with finite walk-back velocities" | author-hosted preprint (became S6, NRL 2009) | https://www2.isye.gatech.edu/~jjb/bucket-brigades/papers/Bartholdi_Eisenstein_Lim_2005_v9.pdf (sha256 d2c3af20...) | no (preprint) | abstract + theorem statements (grep of full text) | Thm 1 (fixed point exists), Thm 2 (local convergence, n workers, most-slowed to least-slowed), Thm 3-4 (2 workers: passing transient; chaos). Different model (finite walk-back); nothing on fastest-to-slowest n >= 4. |
| N4 | J.J. Bartholdi III, D.D. Eisenstein (1996), "Bucket brigades: a self-balancing order-picking system for a warehouse" | author-hosted report (bbwh.pdf), dated 1 Aug 1996 | https://www2.isye.gatech.edu/~jjb/bucket-brigades/papers/bbwh.pdf (sha256 6551fd9a...) | no | keyword search of full text; passage near "faster-to-slower" read | 2-picker stochastic simulation: under faster-to-slower "the faster worker tends to stay close on the heels" of the slower one; production rate falls. Informal 2-worker analogue of the generic outcome; not n = 4. |
| N5 | S. Childress (2005), "Notes on the bucket-brigade production line" | course handout, NYU Mathematical Modeling, spring 2005 (pdf CreationDate 2005-02-27) | https://math.nyu.edu/~childres/bb.pdf (sha256 eb4f8c26...c4bf) | no | **full text** (4 pp.) | Writes the 3-worker reset map as a "chain of minima" and says it extends to n workers (an informal precursor of the general-n closed form, F01/Prop. 2.1). 2-worker reversed order: x' = min[(v1/v2)(1-x), 1] and the 1,0,1,0 two-cycle. States "For n >= 4 the line's dynamics can be chaotic", with a numerical plot at v = (3, 3.5, 2, 4) (not a decreasing order; no proof). **No statement about decreasing speeds for n >= 3.** |
| N6 | S. Childress (2005), "Case Study 1: The bucket brigade production line" | course handout, NYU | https://www.math.nyu.edu/faculty/childres/case1.pdf | no | full text (1 p.) | Problem statement only. |
| N7 | S. Childress (2005), Week 7 problem set | course handout, NYU | https://www.math.nyu.edu/faculty/childres/week7.pdf | no | full text | Problems 1-5: 2-worker reversed order gives rate 2v2; 3-worker example v = (2,1,3) converges to (1/3,1/2). Not fastest-to-slowest n >= 3. |
| N8 | V. Mînzu, A. Bratcu (2000), "Some results on the modelling of TSS manufacturing lines" | Annals of "Dunarea de Jos" Univ. Galati, Fasc. III | https://gup.ugal.ro/ugaljournals/index.php/eeaci/article/view/790 (DOAJ fe23c750...) | yes (university annals) | **snippet only**; PDF blocked (TLS chain error on curl, then HTTP 503) | Hybrid-dynamic-system modelling and stability of TSS lines. Probably the "Bratcu-Minzu" work C1 cites for other converging orders (inference, UNVERIFIED). |
| N9 | A. Bratcu et al. (2003), "Une relaxation du modèle normatif des lignes de production auto-équilibrées" | conference (HAL emse-00710115) | HAL emse-00710115 | yes (conf.) | abstract (HAL) | Finite walk-back relaxation; sufficient condition for self-balancing. Different model. |
| N10 | D. Hirotani, K. Morikawa, K. Takahashi (2010), "Analysis of self-balancing production line with bottleneck" | J. Japan Industrial Management Association 61(1):1-10 | https://hiroshima.repo.nii.ac.jp/records/2011103 | yes | abstract (repository page via WebFetch summary) | Conditions for convergence to a single point with bottleneck sections. Not a classification of non-convergent behaviour. |
| N11 | Y.F. Lim, Y. Wu (2014), "Cellular bucket brigades on U-lines with discrete work stations" | Production and Operations Management 23(7) | 10.1111/poms.12091 | yes | abstract (S2) | Different model (U-line, stations). Notable analogue: "the system always converges to a fixed point or a period-2 orbit". Not the no-station n = 4 line. |
| N12 | Piecewise-contraction literature (e.g. Nogueira, Pires, Gaivão; "Piecewise contractions", ETDS 2024 [Cambridge core S0143385724000786]; "Dynamics of piecewise increasing contractions", HAL hal-02901394) | various | as given | yes | search snippets only | Generic theorems: for almost every parameter a piecewise contraction is asymptotically periodic with finitely many periodic orbits. **Does not imply Theorem A**: the BB reset map is a continuous min of affine maps whose rotating-face return maps are expanding (not contracting), and Theorem A holds for every strictly decreasing speed vector, not generically. Methodological analogue only. |
| N13 | J.J. Bartholdi III, D.D. Eisenstein (1996), "The agility of bucket brigade production lines" | FAIM 1996 proceedings, pp. 295-299 | 10.1615/faim1996.320; author pdf faim.pdf (sha256 a3b8fd52...) | yes (proc.) | full text grepped (1,192 words) | Slowest-to-fastest self-balancing only. |
| N14 | Bartholdi et al. (1995), "Design of bucket brigade production lines" (tss.pdf); Bartholdi-Eisenstein (2005), tug.pdf; BEL (2006) EJOR in-trees | author-hosted | www2.isye.gatech.edu/~jjb/bucket-brigades/papers/ | mixed | grepped | Nothing on non-sorted orders for n >= 3. |

### 2.2 Forward citations of BBE99 and BE96 with dynamics keywords (Semantic Scholar, 371 unique citers)

Every one of the 96 keyword hits was screened; abstracts (54) were read, the rest by title/TLDR. Grouped:

- **Already the subject of this project:** ADLM 2026 (S1); Wallner et al. 2026 robots (S7: chaos in a collision-reversal
  robot model; "undamped non-convergence"; different model).
- **Same deterministic BB line, but n = 2 or n = 3 only:** BBE99 itself; Gurumoorthy-Banerjee-Paul 2009 (S4, 2 workers,
  "complete characterization"); Armbruster-Gel 2006 (2 workers, crossing speeds); Bartholdi preprint versions of BBE99
  (1996).
- **Different model (finite walk-back, stations, U-lines, trees, cells, stochastic):** BEL 2006/2007/2009 chaos papers
  (N3, S6); Bratcu-Mînzu 2001 (2 papers, hybrid dynamical systems; no abstract); Bratcu 2002 IFAC (C1, already read);
  Bratcu-Dolgui 2003, 2005 survey, 2009 IJPR; Hirotani et al. 2005, 2006, 2007, 2011, 2014, 2016; Lim 2011 cellular;
  Lim-Wu 2014 (N11, fixed point or period-2 orbit); Xu-Xu-Shi 2014 tree-shaped picking (2 trucks); Song-Zhang-Guan 2011
  return velocities; Nakade 2017 U-line chase mode; Bukchin-Hanany-Khmelnitsky 2018 stochastic pace (notes
  fastest-to-slowest may be optimal under high variance); Wang-Pan-Yan-Lim 2021 stochastic discrete stations; Hong et
  al. 2015-2019 order picking (2 pickers); Bukchin et al. 2024 order sequencing; seru papers 2023-2026; Peters 2004
  "Hybrid systems modeling manufacturing and front dynamics" (TLDR only: general hybrid-system complexity); Armbruster
  2004 chapter "Dynamical systems and production systems" (title only; not found online).
- **Off-topic keyword matches:** supply-chain physics (Helbing 2003-2004), Wiendahl funnel chaos (2000), termite
  foraging, scheduling/queueing with flexible servers, workforce planning, drones, video surveillance, behavioural OM.

**None of the 371 citers states or proves a classification of the asymptotic behaviour for n >= 4 (or for n = 3
outside ADLM) in a non-slowest-to-fastest order.**

### 2.3 zbMATH Open (field database)

All bucket-brigade production documents in zbMATH Open (13 relevant of 28 "bucket brigade" hits; the rest are
classifier systems, quantum RAM, biology): BE96 (0847.90063), BBE99 (1014.90027; summary: "all possible asymptotic
behavior ... with two or three workers"), BEF 2001, BEL 2006 in-trees, BEL 2009 chaos, Armbruster-Gel 2006,
Armbruster-Gel-Murakami 2007, Koo 2009 zone picking, Gurumoorthy et al. 2009, Lim 2011, Xu et al. 2014, Hong 2014/2018,
Gai et al. 2023 seru, Bratcu-Dolgui 2009 (1231.90157, contents hidden by licence; identified via DOI), ADLM 2026. None
is an n >= 4 classification. zbMATH's cited-by view could not be queried (see §5). MathSciNet: not accessible (human gate).

## 3. Closest prior art and how Theorem A differs

1. **ADLM 2026 [S1], Theorem 1.3** (n = 3, v3 <= v2 < v1): the same type of statement for three workers (fixed point,
   standard 3-cycle, one θ-cycle; nothing else). Theorem A is its n = 4 analogue, which ADLM explicitly leave open
   (p. 9, Sec. 3.3). Difference: n = 4 has a 3-dimensional state space, five orbit types (three exceptional cycles plus
   the fixed point), and the proof uses a monotone glue count and expansion of the rotating-face return maps
   (Enestrom-Kakeya/positivity certificates), not ADLM's n = 3 case analysis.
2. **BBE99 [S2]** (n = 2, 3, all orders, partly informal/computational) and its Sec. 7 remark that for n > 3 "examples
   to the contrary are easily found". Theorem A is not in BBE99.
3. **Bartholdi-Eisenstein 1998 teaching note [S11]** and **bbwh 1996 (N4)**: informal folklore that under
   faster-to-slower ordering the faster workers end up blocked by the slowest (2-worker simulation in N4). This is the
   *generic* outcome of Theorem A (landing on the standard cycle) stated without proof, without the exceptional orbits
   and without the finite-time landing.
4. **Childress 2005 course notes (N5)**: the reset map as a chain of minima for n workers (informal), the n = 2
   reversed-order 2-cycle, and a numerical claim that n >= 4 can be chaotic at the non-monotone v = (3, 3.5, 2, 4). This
   is **new to the project's bibliography**. It is prior informal material for F01 (closed form) and qualitative
   context for F02; it says nothing about decreasing speeds.
5. **Lim 2005 thesis (N1)**: the most likely place for an unpublished n >= 4 result by the originating group; read
   (Ch. 1 in full, rest by search). It contains none.
6. **Generic piecewise-contraction theory (N12)**: gives asymptotic periodicity for almost every parameter of
   contracting maps; does not apply (expanding faces, every parameter).

## 4. Claim-by-claim novelty matrix

| claim | closest prior art | overlap | verdict |
|---|---|---|---|
| **Theorem A** (n = 4 strict decreasing: standard cycle or exactly one of four exceptional orbits, landed on in finite time; no other behaviour) | ADLM Thm 1.3 (n = 3); folklore S11/N4 (generic outcome, informal, n unspecified/2); BBE99 (n <= 3) | Statement type and generic outcome anticipated informally; the n = 4 classification itself is not found in any of 371 citers, zbMATH, arXiv, Lim's thesis, Bartholdi's directory or Childress's notes | **APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW** — apparently new; specialist bibliographic confirmation required. Cite S11/N4 as folklore for the generic outcome. |
| **F06** (all four exceptional orbits exist for every strictly decreasing v; "exactly four") | ADLM Thm 1.3 n = 3 existence conditions (their θ-cycle exists only in part of the region) | Analogue only | **APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW** — apparently new; specialist bibliographic confirmation required. |
| **A′** (v1 > v2 >= v3 >= v4, v2 > v4; three orbits at v3 = v4; failure at v2 = v3 = v4) | ADLM Thm 1.3 allows ties v3 <= v2 for n = 3 | Analogue only | **APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW** — apparently new; specialist bibliographic confirmation required. |
| **F05** (neutral period-4 families at v2 = v3 = v4) | none found; non-isolated orbits at equal speeds are the kind of degenerate behaviour BBE99/ADLM exclude by hypothesis | none | **APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW** (minor boundary example) — apparently new; specialist bibliographic confirmation required. |
| **F02** (certified attracting cycles of periods 2-184 at n = 4; coexistence; order does not determine attractor) | BBE99 (n = 3 cycles of many lengths, region-dependence on initial positions; "examples to the contrary are easily found" for n > 3); Childress N5 (numerical "chaotic" n = 4 example); ADLM Sec. 3.1 (n = 3 cycle of length 63,667) | The qualitative message (rich, order-insensitive, initial-condition-dependent behaviour for n >= 4) is anticipated; the specific exact certificates are not found | **PARTIAL_PRIOR_ART** — qualitative phenomenon known informally; the specific certified cycles are apparently new; specialist bibliographic confirmation required. Present F02 as certified examples, not as a discovery of complexity. |
| (F01 closed form, baseline; for completeness) | ADLM Lemma 2.1 (n = 3); Childress N5 (chain of minima, n workers, informal) | substantial | **PARTIAL_PRIOR_ART** (not claimed as new; manuscript Prop. 2.1 should cite N5 alongside S1). |

No claim reached PRIOR_ART_COLLISION. Kill criterion 1 is not triggered.

## 5. Blocked / paywalled sources for the owner (each about 10 min or less)

1. **OpenAlex cited-by lists** of W2164129489 (BE96) and W2099795393 (BBE99): `https://api.openalex.org/works?filter=cites:W2099795393&per-page=200` — budget exhausted all day; rerun after 00:00 UTC or with a key. Compare against the 371 S2 citers.
2. **Google Scholar "Cited by"** for BBE99 and for ADLM arXiv:2604.17127 (bot wall). Scholar indexes Japanese/Chinese venues and theses that S2 misses.
3. **zbMATH cited-by** of 1014.90027 (BBE99): `https://zbmath.org/?q=rf:1014.90027` (Cloudflare). **MathSciNet** citations of MR entry for BBE99 (subscription).
4. **Mînzu & Bratcu 2000** (N8), Galati Annals: https://gup.ugal.ro/ugaljournals/index.php/eeaci/article/download/790/734 (server TLS/503 today). Check whether it treats orders other than slowest-to-fastest for n >= 3.
5. **Bratcu & Dolgui 2009, IJPR 47(2):369-388** (10.1080/00207540802426128) and **Bratcu & Dolgui 2005 survey, JIM 16(2)** (10.1007/s10845-004-5885-7): paywalled; check the sections on non-sorted orders.
6. **Bratcu, Mînzu 2001** (IFAC 10.1016/S1474-6670(17)40791-9) and **Bratcu, Henrioud, Mînzu 2001** (ISATP, 10.1109/ISATP.2001.929059): hybrid-dynamics analyses; check for multi-worker non-sorted results.
7. **Armbruster 2004, "Dynamical systems and production systems"** (book chapter; S2 CorpusId 14239527; no DOI found) and **K. Peters 2004, "Hybrid systems modeling manufacturing and front dynamics"** (S2 CorpusId 107458788, probably an ASU thesis; UNVERIFIED): not found online.
8. **Hirotani et al. 2006, C&IE** (10.1016/j.cie.2005.06.008) and **Hirotani 2011** "Analysis of self-balancing production line with stations, non preemption and constant working velocity" (S2 CorpusId 116297114): paywalled/no venue.
9. **S. Hong 2010 PhD dissertation, Texas A&M** (oaktrust ETD-TAMU-2010-08-8374; Cloudflare) and **SMU etd_coll/761** (HTTP 503): probably order-picking/stochastic (low prior).
10. **Armbruster-Gel-Murakami 2007, EJOR** (10.1016/j.ejor.2005.06.052; zbMATH text hidden): check whether any n >= 3 dynamics beyond learning appear.
11. Optional: e-mail check with the ADLM authors (Meunier) whether n = 4 is in preparation — a public action needing owner authorisation.

## 6. §12 checklist status after this audit

| step | status |
|---|---|
| 1 freeze statement | done (§0) |
| 2 earliest / strongest work | done earlier (BE96, BBE99, ADLM); extended with Lim 2005 thesis, Childress 2005 |
| 3 papers citing strongest work | ADLM: 0 citers (earlier); BE96/BBE99: 371 S2 citers with abstracts screened; OpenAlex lists and Scholar **blocked** |
| 4 distinctive equations/values | chain-of-minima formulation found (N5); exceptional-orbit closed forms not searchable on the web |
| 5 equivalent formulations / older terminology | TSS, self-balancing, worksharing, dynamic line balancing, hybrid dynamical systems, zone picking, hand-off, walk-back, Japanese terms: done |
| 6 preprints, theses, code | arXiv rechecked; Lim thesis read; 3 theses blocked |
| 7 author pages / errata | Bartholdi directory fully listed and read; S1 v1 only |
| 8 negative results | BBE99 Sec. 7, Childress chaos claim (non-monotone order): none touches decreasing speeds |
| 9 discovery-derived terminology | "glue", "zero gap", "standard cycle", "rotating face", "fastest-to-slowest" searched: nothing |
| 10 patents | track P: not applicable |
| 11 assume known; read 2-3 likeliest sources in full | S1, S2 (earlier), Lim 2005 thesis (now), Childress notes (now); Bratcu-Dolgui survey still paywalled |
| 12 symmetries / invariants | generic piecewise-contraction results checked: not applicable |

**Overall: no prior art found for Theorem A, F06, A′ or F05; F02 and F01 have partial (informal) prior art. Apparently
new; specialist bibliographic confirmation required.** Not finding something does not prove novelty; MathSciNet,
Google Scholar, OpenAlex lists and the paywalled Bratcu-Dolgui papers remain a human gate.
