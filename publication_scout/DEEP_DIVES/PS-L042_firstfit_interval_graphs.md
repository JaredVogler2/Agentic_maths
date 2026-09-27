# PS-L042 — First-Fit on interval graphs: exact small-ω values FF(ω) (and the ratio R ∈ [5, 8])

**Deep dive written:** 2026-09-27 by a deep-dive auditor subagent (publication_scout program).
**Lead record:** `raw_leads.json` PS-L042 (scout S4-06, `LITERATURE/scout_tierB_adjacent.md`).
**Pilot code:** `DEEP_DIVES/pilots/PS-L042/` (see §3).

---

## 1. Frozen statement

**Definitions (Kierstead–Smith–Trotter (KST), EJC 51 (2016), §1–2, full text read 2026-09-27; Li–Wu 2012 slides).**
For a graph G, `χ_FF(G)` = the maximum, over all vertex orders, of the number of colours First-Fit uses = the Grundy
number of G = the largest k such that G has a colouring in which every vertex of colour c has neighbours of all colours
1..c−1 (a "wall" with the "support" condition). For interval graphs:

`FF(ω) := max { χ_FF(G) : G interval graph, ω(G) <= ω }`,  `R := sup_G χ_FF(G)/ω(G)` (so `FF(ω) <= R·ω`).

**Known before this audit (sources in §2).** `5 <= R <= 8` (KST 2016; upper bound Pemmaraju–Raman–Varadarajan /
Brightwell–Kierstead–Trotter / Narayanaswamy–Subhash Babu `8ω`, refined to `8ω − 3`, `8ω − 4` (Howard, per Trotter's
problem page) and `8ω − 9` for ω >= 2 (Li–Wu 2012 slides)). Small values: `FF(1) = 1`, `FF(2) = 4`, `FF(3) = 7`,
`FF(4) >= 11`, `FF(5) >= 15`, `FF(6) >= 19`, `FF(ω) >= 4ω − 5` (Li–Wu 2012 slides, "Halifax, June 20, 2012");
Chrobak–Ślusarek (1990, per Trotter): `FF(ω) >= 4ω − 9` for ω >= 4; KST walls `T_i` give 1, 4, 7, 10, … (ratio → 3).
Unit-interval graphs: First-Fit uses at most `2ω − 1` colours, tight (Chrobak–Ślusarek 1988, per Curbelo's full text).

**Frozen questions.**

| id | question | what counts |
|---|---|---|
| Q1 (main) | exact `FF(4)` (known: `11 <= FF(4) <= 23`) | an exact value with (a) an explicit interval family + First-Fit order reaching it (lower bound; trivially checkable) and (b) an exhaustive, independently re-implemented or certificate-producing proof that one more colour is impossible |
| Q2 | improved lower bounds `FF(5) > 15`, `FF(6) > 19` (and small ω in general) | explicit walls, checkable in milliseconds |
| Q3 (long shot) | any structural consequence for R (e.g. a small wall with ratio > 5 would improve `R >= 5`) | not expected: small-ω ratios are ≈ 2–3 (`FF(4)/4 ≈ 2.75`) |

**Partial results that count:** exact `FF(4)` alone (a finite, fully certified value for a problem on Trotter's research
problem list); new lower bounds for `FF(5)`, `FF(6)`. **Not a result:** re-deriving `FF(2) = 4`, `FF(3) = 7` or
`2ω − 1` for unit intervals (already known).

## 2. Prior-art audit (all accesses 2026-09-27)

Inspection levels: `full_text`, `abstract`, `metadata`, `snippet` (as in the template); `UNVERIFIED_FROM_MEMORY` marks
recollections not confirmed in this session.

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partial | D. R. Woodall (1974, British Combinatorial Conf.) and H. S. Witsenhausen, *On Woodall's interval problem*, JCTA 21 (1976) 222–229; M. Chrobak, M. Ślusarek, *On some packing problem related to dynamic storage allocation*, RAIRO 22(4) (1988) 487–499; A. Gyárfás, J. Lehel, *On-line and first fit colorings of graphs*, JGT 1988 — all `metadata` (reference lists of KST and Curbelo; search results). | Per KST (`full_text`): Witsenhausen and Chrobak–Ślusarek gave `R >= 4`, Ślusarek (1993) `R >= 4.45`; per Curbelo (`full_text`): Chrobak–Ślusarek proved First-Fit uses at most `2ω − 1` colours on unit-interval graphs, tight. None of these was opened. |
| strongest current work | yes | H. A. Kierstead, D. A. Smith, W. T. Trotter, *First-fit coloring on interval graphs has performance ratio at least 5*, arXiv:1506.00192v1 (31 May 2015; EJC 51 (2016) 236–254) (`full_text`, 22 pp., sha256 `33dcbb36…1fc`). | `5 <= R <= 8`; walls/caps; Fig. 3: First-Fit uses 4 colours on a clique-2 interval graph; walls `T_i` give "R ≥ 1/1, 4/2, 7/3, · · · → 3" (Fig. 5: 7 colours at clique 3). No table of exact `FF(ω)` values and no computer search. §5 shows their approach cannot beat 5. |
| closest prior art on small values | yes | P. Li, Y. Wu, *First-Fit chromatic number of interval graphs*, talk slides, Halifax, June 20, 2012, <https://math.sjtu.edu.cn/faculty/ykwu/data/Talk/20120620.pdf> (`full_text` of slides 1–19, sha256 `5040f460…971f`). | **"FF(1) = 1", "FF(2) = 4", "FF(3) = 12 − 5 = 7", "FF(4) ≥ 16 − 5 = 11", "FF(5) ≥ 20 − 5 = 15", "FF(6) ≥ 24 − 5 = 19", "Theorem 1 FF(k) ≥ 4k − 5", "Theorem 2 FF(k) ≤ 8k − 9 for k ≥ 2", Theorem 3 (asymptotic `8k − (2 − e) log_3 k`).** So `FF(3) = 7` is already claimed; `FF(4)` is open in `[11, 23]`. No journal version found (WebSearch `Peng Li Yaokun Wu "first-fit" interval graphs "FF(k)" 4k-5 8k-9 paper`; dblp lists other Li–Wu papers). |
| papers citing the strongest work (list checked) | yes (19 of 24; 16 with titles) | KST: OpenAlex `W1538696493`, `cited_by_count = 24`; OpenCitations (22 entries, 19 with DOIs) with Crossref titles for 16 (`metadata`): Curbelo–Malko, *On the on-line coloring of unit interval graphs with proper interval representation* (DMTCS 2025; arXiv:2401.05648); Chybowska-Sokół et al., *Online coloring of short intervals* (EJC 2024); Bieganowski, *On-line interval graphs coloring — modification of the First-Fit algorithm and its performance ratio* (DMAA 2021); Krekelberg–Liu, *On the FirstFit algorithm for online unit-interval coloring* (LNCS 2025); Milans–Wigal, *A dichotomy theorem for First-Fit chain partitions* (SIDMA 2020); Bosek–Krawczyk, *On-line partitioning of width w posets …* (EJC 2021); Belmonte–Kim–Lampis–Mitsou–Otachi, *Grundy distinguishes treewidth from pathwidth* (SIDMA 2022); Costa Ferreira da Silva–Havet, *On b-greedy colourings and z-colourings* (DAM 2024); Boyar et al., *Batch coloring of graphs* (2017, two versions); Araki–Kobayashi, *A tight analysis of Kierstead–Trotter algorithm for online unit interval coloring* (2016); Junosza-Szaniawski–Chybowska-Sokół, *Online coloring of disk graphs* (SSRN 2023); Askes–Downey (2022); four applied papers (network reservation, dynamic graph colouring, cloud allocation); three LIPIcs DOIs (ESA 2020.14, ESA 2020.38, APPROX 2020.52) without titles in Crossref. | None reports exact `FF(ω)` for general interval graphs or a computer search for it. The "R(3) = 5, R(4) = 7" values surfacing in search summaries belong to the **online game on unit-interval graphs with representation** (Biró–Curbelo 2023; Curbelo–Malko), a different problem (`snippet`). |
| exact equations / distinctive numbers searched | yes | WebSearch `first-fit coloring interval graphs clique size 3 "7 colors" …`; `"first-fit" interval graphs "clique size 4" OR "FF(4)" …`; `"R(4)=7" …`; Trotter's research-problem page <https://trotter.math.gatech.edu/rprob.html> (WebFetch; `abstract`-level summary). | Trotter's page lists only the asymptotic history (Woodall `O(k log k)` … Howard `8k − 4`; lower bounds `4k − 9`, `4.99k − C`, `(5 − e)k`) and no small values. No source with an exact `FF(4)` found. |
| equivalent formulations / older terminology | yes | "Grundy number of interval graphs", "first-fit chromatic number", "walls/caps", "Woodall's interval problem", "dynamic storage allocation", "on-line chain partitioning of interval orders" (First-Fit on interval orders = First-Fit colouring of the incomparability graph). | Same literature; the poset side (Bosek–Krawczyk–Matecki, Milans–Wigal, Dujmović–Joret–Wood) studies First-Fit chain partitions asymptotically, not small widths. |
| recent preprints (arXiv 2024–2026) | partial | Curbelo arXiv:2412.17193 v2 (30 Apr 2026, `full_text`, sha256 `1e7f4a1b…6ce6`): σ-interval and 2-count interval graphs (First-Fit `<= 4ω − 3` on 2-count); *FirstFit online coloring in the random order model*, arXiv:2608.29603 (Aug 2026) — scout `snippet`, not opened. | Active 2024–2026 interest in First-Fit/online interval colouring variants (Curbelo; Chybowska-Sokół et al.; Krekelberg–Liu; random-order paper) but none on exact `FF(ω)`. |
| theses / dissertations | yes | D. A. Smith, *The First-Fit Algorithm Uses Many Colors on Some Interval Graphs*, PhD, Arizona State Univ., 2010, <https://keep.lib.asu.edu/items/149332> (abstract via WebFetch) and PDF <https://d1rbsgppyrdqq4.cloudfront.net/s3fs-public/c7/29218/Smith_asu_0010E_10043.pdf> (68 pp., sha256 `c402feb1…fe68`; text extracted and **keyword-searched**, not read cover to cover: "clique size 2/3/4", "ω = 3/4", "seven", "eleven", "exact value", "computer", "FF(" — `full_text` search). | Asymptotic walls/caps and `R >= 5` only; no small-ω table, no exact `FF(ω)`, no computer search ("computer" occurs only in the abstract and in a remark on computer-assisted cap searches near r = 5). |
| code and data repositories | yes (negative) | none referenced by KST, Li–Wu or the citers checked. | Pilot code is the only implementation known to us. |
| author pages / errata | partial | Trotter's problem page (above); Wu's talk page (slides). | No erratum found. |
| negative results that could rule out the idea | yes | KST §5 ("this lower bound is the best that our approach allows"); Li–Wu upper bound `8k − 9`. | Small-ω exact values cannot move R (ratios ≈ 2–3 at ω <= 5); they are finite data points only. |

Additional check: OEIS JSON search (2026-09-27) for `first-fit interval` and `grundy number interval` returned no entry;
`1,4,7,11 interval graph` returned only A247157 (interval edge-colourings of K_2n, unrelated).

**Openness label:** `OPEN_CONFIRMED_AS_OF_2026-09-27` for exact `FF(4)` and `FF(5)` in the sources checked (KST full text,
Li–Wu slides, Smith's dissertation keyword search, Trotter's problem page, 16 titled citers of KST, OEIS), with residual
risk from unpublished work of Li–Wu (their slides show small values were computed by hand in 2012) and from the unopened
Chrobak–Ślusarek / Ślusarek papers. `PRIOR_ART_COLLISION` for `FF(2) = 4` and `FF(3) = 7` (Li–Wu 2012).

## 3. Feasibility pilot (exploratory — not a result)

Code, walls and logs: `DEEP_DIVES/pilots/PS-L042/` (`README.md` there). About 8 CPU-minutes in total.

**Method.** `χ_FF(G) >= k` for some interval graph with `ω(G) <= w` iff there is a KST wall with k colours, iff a finite
"sweep automaton" (state = open intervals as (colour, colours already met); moves OPEN/CLOSE) has a path from the empty
state back to the empty state that opens colour k. Capping colours at K = k is exact (a wall for colour k needs only
colours <= k). Implementation 1 (Python) and implementation 3 (C) enumerate all reachable states and compute
completability by a reverse BFS; implementation 2 (Python) uses dominance antichains (maximal reachable / minimal
completable states). Explicit walls are extracted and checked by a separate checker that only sees the intervals.

**What it showed.**
* **Reproduced known values:** `FF(1) = 1`, `FF(2) = 4`, `FF(3) = 7` (Li–Wu 2012), `FF(4) >= 11` (Li–Wu), and the
  unit-interval values `2ω − 1` for ω <= 4 (Chrobak–Ślusarek). Explicit walls: 8 intervals (ω = 2), 20 (ω = 3),
  **66 intervals / 11 colours (ω = 4)**, all confirmed by the independent checker.
* **New signal: `FF(4) = 11`.** With cap K = 12 (and 13) colour 12 is unreachable: Python 193 s / 3.7 GB, C 2.9 s; both
  enumerate exactly 4,833,667 states and 10,251,252 transitions at K = 12, and the completable set (163,395 states) stops
  growing at K = 11. Together with the explicit 11-colour wall this gives `FF(4) = 11 = 4·4 − 5`, matching Li–Wu's lower
  bound (so `FF(ω) = 4ω − 5` for ω = 3, 4, while `FF(2) = 4 = 4·2 − 4`).
* A bug was caught by cross-checking: the first dominance implementation returned 8 at ω = 3 (it propagated
  completability downwards); it disagreed with implementations 1 and 3 and was fixed — exactly the kind of error the
  multi-implementation protocol exists for.
* **Scaling for FF(5):** exact BFS at ω = 5 has 662,126 (K = 9) and 4,094,609 (K = 10) states (×6.2 per colour);
  deciding `FF(5) >= 16` needs K = 16, i.e. ~10^11 states — infeasible without pruning. Dominance reduced the state
  count ×67 at (ω, K) = (4, 9); whether a C implementation with dominance and symmetry reaches K = 16 at ω = 5 is the
  open feasibility question.

## 4. Scores (0–5)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | Exact `FF(4)` appears in none of the sources checked (KST, Li–Wu slides "FF(4) ≥ 11", Smith 2010 keyword search, Trotter's page, 16 titled citers, OEIS), and the pilot decided it (11) — but `FF(2)`, `FF(3)` are already known and the result is a single finite value. |
| Publication significance | 2 | Small-ω values cannot move the famous ratio `R ∈ [5, 8]` (`FF(4)/4 = 2.75`); they interest the small online-colouring / Grundy-number community (Trotter's problem list, Li–Wu 2012 talk). |
| LLM/coding-agent tractability | 5 | The pilot built the model, reproduced every known small value and decided `FF(4)` within a few CPU-minutes (C: 2.9 s). |
| Verification strength | 4 | Lower bounds are explicit walls checked in milliseconds; the upper bound `FF(4) <= 11` rests on exhaustive search reproduced by two independent implementations with identical state counts, but there is no compact certificate yet. |
| Compute feasibility | 3 | `FF(4)` takes seconds, but the natural next value `FF(5)` needs ~10^11 raw states (measured growth ×6.2 per colour) and depends on unproven pruning gains. |
| Data accessibility | 5 | Purely mathematical; no data needed (pilot). |
| Time to first falsifiable result | 5 | A decisive computation for `FF(4)` ran in 3 seconds (pilot). |
| Path to minimum publishable unit | 2 | `FF(4) = 11` alone is a thin note; a publishable unit likely needs `FF(5)` (or `FF(5) >= 16`, beating Li–Wu's `4ω − 5` pattern) plus the certified method. |
| Prior-art saturation risk (5 = low risk) | 3 | No exact `FF(4)` found, but Li–Wu evidently computed small cases by hand in 2012 and the Chrobak–Ślusarek (1988/1990) and Ślusarek (1993) papers were not opened. |
| Venue fit | 3 | Order, Discrete Mathematics (note), DMTCS, Australasian J. Combinatorics, or an arXiv note + OEIS entry are realistic. |
| Reproducibility | 5 | `gcc -O2 ff_bfs.c && ./ff_bfs 4 12` reproduces the decisive count in 3 seconds from a clean checkout (pilot README). |
| Human-expert dependency (5 = low) | 4 | The walls ↔ sweep-automaton equivalence is short and standard, but an expert (e.g. Kierstead, Trotter, Wu) should confirm that `FF(4)` is not already known. |

**Competition (2024–2026), recorded separately.** Low for exact `FF(ω)`: recent activity (Curbelo 2024/2026;
Chybowska-Sokół et al. 2024; Curbelo–Malko 2025; Krekelberg–Liu 2025; random-order First-Fit 2026) concerns unit or
σ-interval variants and online lower bounds, not exact small values for general interval graphs. The same groups could
compute them quickly if they tried.

## 5. Decision

**KEEP_SCOUTING — with one cheap gate, then PROMOTE as a small side project or PARK.** The pilot already produced a
plausible new exact value (`FF(4) = 11`, two independent exhaustive implementations), which is too thin to publish
alone; its value depends on whether `FF(5)` (or at least `FF(5) >= 16`) is reachable.

**Gate (<= 1 agent-day):** (a) e-mail/expert check (Y. Wu, H. Kierstead or W. Trotter) and a look at the Chrobak–Ślusarek
and Ślusarek papers for small-value tables; (b) a C implementation of the dominance method (maximal forward / minimal
backward antichains, plus colour-permutation-free symmetry reductions if any) measured at ω = 5 for K = 11..13.
If (a) finds no prior statement and (b) projects `K = 16` at ω = 5 within about 2 days on 4 CPUs → PROMOTE
(target: exact `FF(5)` or a certified wall with 16 colours, plus `FF(4) = 11` with a proof certificate).

**Kill / stop criteria.**
1. `FF(4)` (or the whole small-value table) found in prior work → `PRIOR_ART_COLLISION`; stop unless `FF(5)` is new and feasible.
2. Dominance/symmetry pruning cannot bring ω = 5, K = 16 below ~10^9 states → PARK (record `FF(4) = 11` as a finite
   note/OEIS contribution only, with an expert's agreement).
3. Any disagreement between implementations on a decisive run → stop and audit (as happened once in the pilot).
