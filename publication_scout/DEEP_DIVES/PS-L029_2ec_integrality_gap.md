# PS-L029 — Exact integrality gap of the 2-edge-connected subgraph LP (2EC) for n = 11, 12 (+ half-integral to n = 18), with companion PS-L030 (1,2-TSP 10/9 re-verification)

**Deep dive written:** 2026-09-27 by a deep-dive auditor subagent (publication_scout program). **Status of this file:** in progress (written incrementally).
**Lead records:** `raw_leads.json` PS-L029 (scout S3-02) and PS-L030 (scout S3-03); scout notes `LITERATURE/scout_reliability_combopt.md`.
**Pilot code:** `DEEP_DIVES/pilots/PS-L029/` (see §3).

---

## 1. Frozen statement

**Objects.** `K_n = (V, E)`, `|V| = n`. For a cost vector `c ∈ R^E_{>=0}, c ≠ 0`:

* **2EC** (Alexander–Boyd–Elliott-Magwood (ABEM) 2006, eq. (1)–(4)): `opt(2EC_n, c) = min { c·x : x(δ(S)) >= 2 for all ∅ ≠ S ⊊ V, x ∈ Z^E_{>=0} }`
  (multi-subgraphs allowed; `x_e` = number of copies of edge `e`).
* **2ECLP**: the same without integrality.
* **SEP_n** (subtour polytope, what Cook–Hougardy–Petrich (CHP) call `S^n`): `{x ∈ R^E_{>=0} : x(δ(v)) = 2 ∀v, x(δ(S)) >= 2 ∀S}`.
* **Integrality gap** `α^{2EC}_n = max_{c >= 0, c ≠ 0} opt(2EC_n, c) / opt(2ECLP_n, c)`.

**Reduction that makes the question finite (verified in ABEM full text, §2, 2026-09-27).** For every `n >= 3`:
(i) `c` may be replaced by its metric completion (multi-edges allowed), so `α^{2EC}_n = α^{2EC,metric}_n`;
(ii) for metric `c`, `opt(2ECLP) = opt(SEP)` (parsimonious property, Goemans–Bertsimas; Williamson 1990 thesis);
(iii) Lemma 3–4 of ABEM: for metric `c` some optimal 2EC solution is a *simple*, edge-minimal, 2-vertex-connected subgraph.
Hence, with `{x^1, …, x^k}` the vertices of `SEP_n` (one per isomorphism class suffices, the gap being invariant under relabelling):

`1/α^{2EC}_n = min_i V_i`, where `V_i := min { c·x^i : c >= 0, c_ik <= c_ij + c_jk ∀ i,j,k, c(H) >= 1 for every 2-edge-connected spanning subgraph H of K_n }`.

(The ABEM LP (11) additionally imposes "x^i is SEP-optimal for c"; dropping it changes individual `V_i` but not `min_i V_i` — same argument
as CHP's `gap+` LP for the TSP, where tours replace 2EC subgraphs. This is our own two-line argument, to be written into the paper.)

**Questions frozen for this candidate.**

| id | question | what counts as a result |
|---|---|---|
| Q1 (main) | exact `α^{2EC}_11` and `α^{2EC}_12` over **all** vertices of `SEP_n` (complete CHP lists: 4,973 and 68,342 isomorphism classes) | the exact rational value, the attaining vertex/vertices with an explicit metric `c` (lower-bound certificate), and a rational dual certificate for **every** vertex (upper-bound certificate) |
| Q2 | exact `α^{2EC}_13` over all 1,050,837 vertex classes | same; compute-risky (see §3) |
| Q3 | half-integral restriction: `α^{2EC,1/2}_n` for n = 13, 14 (re-check of ABEM Table 2, whose n = 13, 14 lists missed 5 + 18 vertices per CHP) and new values for n = 15–18 (CHP half-integral lists: 1.11M, 6.78M, 42.1M, 266M classes) | exact values with the same certificates; n = 17, 18 compute-risky |
| Q4 (companion, PS-L030) | 1,2-TSP: `max {opt(TSP,c)/opt(SEP,c) : c ∈ {1,2}^E}` for n = 11, 12 with complete lists (Qian–Schalekamp–Williamson–van Zuylen verified `<= 10/9` for n <= 12, before the lists were known to be incomplete), then n = 13 (+) | a certified per-vertex bound `<= 10/9` (or a counterexample), plus the list of attaining vertices |

**Partial results that count.** (a) Exact `α^{2EC}_11` alone (the one-vertex correction of n = 11 is not enough by itself, but the general n = 11 value was never computed — ABEM did n = 11 only over half-integral vertices). (b) A corrected/confirmed ABEM Table 2 for n = 13, 14. (c) Half-integral values for n = 15, 16 (the ABEM family already gives `13/11 > 7/6` at n = 16, so the half-integral n = 16 value is at least `13/11`).
**Not a result:** re-deriving the TSP values (CHP did that to n = 16).

## 2. Prior-art audit (all accesses 2026-09-27)

Inspection levels: `full_text` = PDF/HTML opened and the relevant sections read (text extracted locally with PyMuPDF; SHA-256 of the
file given); `abstract`; `metadata` (bibliographic record / API only); `snippet` (search-result text only).
`UNVERIFIED_FROM_MEMORY` marks recollections not confirmed in this session.

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | A. Alexander, S. Boyd, P. Elliott-Magwood, *On the Integrality Gap of the 2-Edge Connected Subgraph Problem*, tech. report / manuscript, Univ. Ottawa, 2006, <https://www.site.uottawa.ca/~sylvia/publications/AlexanderBoydElliottmagwood2EC.pdf> (`full_text`, 12 pp., sha256 `d10ea02f…d2f5`). Carr–Ravi IPCO 1998 and Monma–Munson–Pulleyblank 1990 known only through ABEM's citations. | Table 1: exact `α^{2EC}_n` = 10/9, 9/8, 8/7, 7/6, 7/6 for n = 6..10 (equal to the TSP value for n <= 9; at n = 10 TSP is 20/17 and "there were two extreme points that gave this gap of 7/6"). Table 2 (half-integer vertices only): 7/6 for n = 11, 12, 13, 14. Family of Fig. 1: ratio (6k+1)/(5k+1); "for k = 2 … n = 16, and opt(2EC)/opt(SEP) has value 13/11 > 7/6". Conjecture 6: `α^{2EC} = 6/5`. §2 gives the reduction used in §1 (metric completion, parsimonious property, Lemmas 3–4, Thm 5 of Monma–Munson–Pulleyblank). ABEM's vertex lists came from Benoit–Boyd (n <= 10 complete; half-integer lists n = 11..14 — per CHP, the n = 13, 14 half-integral lists missed 5 and 18 vertices). |
| strongest current work | yes | W. Cook, S. Hougardy, M. Petrich, *Extending Exact Integrality Gap Computations for the Metric TSP*, arXiv:2603.12995 **v5 (8 Sep 2026)**, <https://arxiv.org/pdf/2603.12995> (`full_text`, 7 pp., sha256 `4571c237…e05c`). | TSP only. Complete vertex lists of `SEP_n` for n <= 16 (half-integral n <= 18); Table 4 TSP gaps 10/9, 9/8, 8/7, 7/6, 20/17, 19/16, 6/5, 35/29, 17/14, 11/9, 27/22 (n = 6..16), half-integral 53/43 (17), 26/21 (18). Boyd's published lists miss 1 vertex (n = 11) and 22 (n = 12); "In the half-integral setting, 23 extreme points are missing in [3] for n = 13, 14" (5 + 18). **No mention of 2EC, 2ECM or 1,2-TSP.** Their LP `gap+(x)` (no SEP-optimality constraint) is the one used in our pilot with 2EC subgraphs in place of tours. Reference [17] is an unpublished 2026 Bonn MSc thesis by M. Petrich, *Structural and computational results on the integrality gap of the subtour polytope* — **not found online; its content is unknown (possible collision, see competition note).** |
| papers citing the strongest work | partial | OpenAlex `works/doi:10.48550/arXiv.2603.12995` → `W7136512520`, `cited_by_count = 0` (`metadata`). For the 2EC line: Boyd–Legault SIDMA 2017 (doi:10.1137/16m1057486; OpenAlex `W2600683609`, `cited_by_count = 11`); citing list obtained from OpenCitations (6 DOIs), titles from Crossref (`metadata`): Boyd–Cheriyan–Cummings–Grout–Ibrahimpur–Szigeti–Wang, *A 4/3-approximation algorithm for the minimum 2-edge connected multisubgraph problem in the half-integral case* (SIDMA 2022; APPROX 2020 version doi:10.4230/LIPIcs.APPROX/RANDOM.2020.61); Haddadan–Newman, *Towards improving Christofides algorithm on fundamental classes by gluing convex combinations of tours* (Math. Prog. 2022); Carr–Haddadan–Phillips, *Fractional Decomposition Tree Algorithm* (Discrete Optim. 2023); Haddadan–Newman, *Efficient constructions of convex combinations for 2-edge-connected subgraphs on fundamental classes* (Discrete Optim. 2021); Haddadan–Newman–Ravi, *Shorter tours and longer detours: uniform covers and a bit beyond* (Math. Prog. 2019). **OpenAlex list queries (`filter=cites:`) and the Semantic Scholar API were rate-limited (HTTP 429 / "budget exhausted") on 2026-09-27, so 5 of the 11 OpenAlex citers of Boyd–Legault were not listed.** | None of the 6 checked citers computes exact small-n 2EC gaps. The closest is Carr–Haddadan–Phillips (below). |
| closest computational prior art | yes | R. Carr, A. Haddadan, C. A. Phillips, *Fractional Decomposition Tree Algorithm: A tool for studying the integrality gap of Integer Programs*, arXiv:2006.06957 (v. 12 Aug 2020) / Discrete Optim. 2023 doi:10.1016/j.disopt.2022.100746 (`full_text` of §1, sha256 `048fdecc…8c05f`). | "We show that the integrality gap is at most 6/5 for Carr-Vempala points with at most 12 vertices on the cycle formed by the fractional edges" (FDT-based convex-combination certificates); cites ABEM for "an upper bound of 7/6 for g(2EC) on graphs with at most 10 vertices". Carr–Vempala points are a special class (fractional edges form one cycle joined by 1-paths); their n is unbounded, so this does **not** give `α^{2EC}_n` for fixed n = 11, 12 and gives only an upper bound 6/5, not exact values. |
| exact equations / distinctive numbers searched | yes | WebSearch (2026-09-27): `"2-edge-connected" OR "2-edge connected" "integrality gap" exact small instances extreme points subtour polytope 2025 2026 arXiv`; `Carr Haddadan Phillips "Fractional decomposition tree" 2-edge-connected …`; `Legault thesis University of Ottawa 2-edge connected spanning subgraph integrality gap 6/5 computational`; the ABEM numbers 7/6 (n = 9..14) and 13/11 appear only in ABEM and FDT (`snippet`/`full_text`). | No exact 2EC value for n >= 11 over all vertices found anywhere. |
| equivalent formulations / older terminology | yes | "2-edge-connected spanning multigraph (2ECM / 2-ECM)", "minimum 2-edge connected spanning subgraph, metric costs", "subtour elimination relaxation for 2EC", "Carr–Vempala / fundamental extreme points", "biconnectivity augmentation" (ABEM refs). | The half-integral line (Carr–Ravi 1998 `α <= 4/3` for half-integral; Boyd–Legault 2017 6/5 for family J; Boyd et al. 2020/22 4/3-approx.; Haddadan–Newman 9/7 for half-integral square points, `snippet`) is structural and asymptotic; none computes small-n exact values. |
| recent preprints (arXiv 2024–2026) | partial | arXiv API query (`export.arxiv.org`) returned HTTP 406 through the proxy (not usable); covered instead by the WebSearches above and by the scout's 2026 searches (Encz–Mastrolilli–Vercesi arXiv:2609.19967, Sept 2026, *Integrality gap preserving reductions*, `abstract` via scout: vertex cover, knapsack, scheduling; Barta–Mastrolilli–Vercesi–Villa, *An Asymptotic Framework for the Integrality Gap of the TSP*, Optimization Online 2026/08 (`abstract`, WebFetch): TSP only, no 2EC). | No 2024–2026 preprint on exact small-n 2EC gaps found. The IDSIA group (Mastrolilli, Vercesi, Villa, Barta) is active on small-n TSP gaps (n + 6 nonzeros paper, arXiv:2507.07003, cited by CHP). |
| theses / dissertations | partial | P. Legault, *Towards New Bounds for the 2-Edge Connected Spanning Subgraph Problem* (MSc, Univ. Ottawa, ~2017) — Semantic Scholar listing only (`metadata`/`snippet`); A. Haddadan, *New Bounds on Integrality Gaps by Constructing Convex Combinations* (PhD, CMU, 2020) — CMU PDF link seen in search results (`snippet`, not opened); M. Petrich MSc (Bonn 2026) — cited by CHP, **not accessible**. | Legault's and Haddadan's theses are the sources of the Boyd–Legault and Haddadan–Newman results (structural); whether either contains exact small-n 2EC tables is `OPENNESS_UNCONFIRMED` (not opened). |
| code and data repositories | yes | bonndata Dataverse API `datasets/:persistentId/?persistentId=doi:10.60507/FK2/JK95PC` (`metadata`, JSON) and `README.txt` (`full_text`). | **Data obtained.** Title "Vertices of the Subtour Polytope", authors Cook/Hougardy/Petrich, **licence CC BY 4.0**, dataset version 3.0 released 2026-09-08 (first published 2026-03-12), 32 files, 145.8 GB in total. Format: Boyd's format (one vertex per line, `x_e` as `p/q` in edge order 1-2, 1-3, …, (n-1)-n) for `vertices6..15` and `half_integral_vertices6..16`; a compact ASCII format for `vertices16`, `half_integral_vertices17/18`. Sizes: `vertices11.txt` 1.09 MB (4,973 lines), `vertices12.txt` 18.0 MB (68,342), `vertices13.7z` 21.5 MB, `vertices14.7z` 438 MB, `vertices15.7z` 8.4 GB, `vertices16.7z.001–.007` 133 GB; half-integral `11.txt` 225 kB … `14.txt` 67.6 MB, `15.7z` 16.6 MB, `16.7z` 114 MB, `17.7z` 404 MB, `18.7z` 2.9 GB. Downloaded `vertices6..12.txt` and `half_integral_vertices6..12.txt`; **all MD5 sums match the Dataverse metadata; line counts equal the README table (n = 11: 4,973; n = 12: 68,342), i.e. the n = 11, 12 lists are the complete CHP lists** (completeness itself rests on CHP's enumeration, which they cross-checked with lrslib to n = 14 and Normaliz to n = 15). No code is published with the data. |
| author pages / errata | partial | Boyd's list page <https://www.site.uottawa.ca/~sylvia/subtourvertices/index.htm> is cited by CHP as the incomplete source; not re-opened. ABEM tech report has no journal version found (Crossref/OpenAlex title search rate-limited; FDT and Boyd–Legault cite it as a 2006 manuscript). | The only known erratum is CHP's (missing vertices at n = 11, 12 and half-integral 13, 14) — it directly affects ABEM Table 2 (n = 13, 14) and Qian et al. (n = 11, 12). |
| negative results that could rule out the idea | yes | FDT (above); Carr–Vempala reduction (as quoted by FDT: "g(2EC) is achieved for instances where the optimal solution … is a Carr-Vempala point"); ABEM family. | Nothing rules the computation out; the main "negative" is expected-value: the answer for n = 11, 12 is plausibly 7/6 again (ABEM half-integral values), which is a confirmatory table rather than a surprise. |

**Openness label:** `OPEN_CONFIRMED_AS_OF_2026-09-27` for "exact `α^{2EC}_n` for n = 11, 12 over all vertices" and "half-integral `α^{2EC}_n`
for n = 15..18" (no source found computing them; the data enabling them have been public only since 2026-03-12 / 2026-09-08),
**with one unresolved collision risk:** Petrich's 2026 MSc thesis (Bonn) is unread.

### Companion PS-L030 (1,2-TSP) — prior art

| step | done? | source (inspection, date) | finding |
|---|---|---|---|
| strongest current work | yes | J. Qian, F. Schalekamp, D. P. Williamson, A. van Zuylen, *On the integrality gap of the subtour LP for the 1,2-TSP*, arXiv:1107.1630 (`full_text`, sha256 `b2fe5cc3…9e5`); Math. Prog. 2015, doi:10.1007/s10107-014-0835-4 (`metadata`). | §5 Table 1: 1,2-TSP gap 8/7.5, 8/7.5, 9/8.5, 10/9, 11/10, 12/11, 13/12 for n = 6..12; n <= 10 by enumerating all biconnected graphs (9,743,542 at n = 10); **n = 11, 12 by a per-vertex IP over "a list of non-isomorphic vertices of the subtour LP … at Sylvia Boyd's website"** (i.e. the lists CHP later found incomplete). The per-vertex IP: `max{z − α_n Σ c(e)x(e) : Σ_{e∈T} c(e) >= z ∀ tours T; c ∈ {1,2}^E}`, with `α_n = (n+1)/n`. |
| later work | partial | M. Mnich, T. Mömke, EJOR 2018 (arXiv:1312.2502) — scout `snippet`; WebSearch `"1,2-TSP" subtour LP integrality gap "10/9" conjecture new results 2023 2024 2025 2026` (`snippet`). | No resolution of the 10/9 conjecture and no new computation found; the 2023–2026 hits are general-metric TSP papers (KKO, Jin–Klein–Williamson 2025, Villa et al. 2025, CHP 2026). |
| data dependence | yes | Qian et al. §5 (quoted above). | The n = 11, 12 values rest on the incomplete lists (1 and 22 missing vertices). Re-verification with the CHP lists is open; since the conjectured value 10/9 is attained at n = 9 and the per-n maxima found were (n+1)/n < 10/9 for n >= 10, a re-verification is expected to be confirmatory. |

## 3. Feasibility pilot (exploratory — not a result)

Code, data and logs: `DEEP_DIVES/pilots/PS-L029/` (`README.md` there has the exact commands). Single-threaded HiGHS
(highspy 1.15.1) + python-flint 0.9.0; no randomness (no seed needed). Total pilot CPU about 9 minutes.

**Method.** Per vertex `x` of `SEP_n` (CHP lists): cutting-plane LP `V(x) = min{x·c : c >= 0 metric, c(H) >= 1}` with H =
tours (exact Held–Karp separation) and, only where needed, H = 2-edge-connected spanning subgraphs (HiGHS MIP with
degrees 2..3 — valid by ABEM Thm 5 / Monma–Munson–Pulleyblank — and lazily added cut constraints). Since tours are 2EC
subgraphs, `V_2EC(x) >= V_TSP(x)`; a TSP dual certificate therefore also bounds the 2EC gap, so 2EC LPs are solved only
for vertices whose (exactly certified) TSP gap exceeds the best 2EC gap found. The final LP basis is re-solved in exact
rationals (python-flint): exact dual `y` (sign and reduced-cost checks — an upper-bound certificate `gap(x) <= 1/Σy_H`)
and exact primal `c` (checked against every tour by integer Held–Karp; against every 2EC subgraph by an integer-cost MIP).
Pruning at n = 11 used `α^{2EC}_{11} >= α^{2EC}_{10} = 7/6`, by our own monotonicity argument (add a twin of a vertex at
cost 0: the LP value cannot increase and, by contraction, the 2EC optimum cannot decrease) — to be written out in the paper.

**What it showed.**
* **Reproduced** from the public data, with exact certificates: ABEM Table 1 (2EC gap 10/9, 9/8, 8/7, 7/6, 7/6 for
  n = 6..10), including ABEM's remark that **two** vertices attain 7/6 at n = 10 (our idx 276 and 293; optimal costs take
  values {0, 1/14, 1/7} on the support, as in ABEM Fig. 3); CHP Table 4 TSP gaps for n = 6..10 (… 7/6, 20/17); Qian et al.
  Table 1 1,2-TSP gaps 16/15, 16/15, 18/17, 10/9, 11/10 for n = 6..10.
* **n = 11 sample** (first 388 of 4,973 vertices, 151 s): 387 vertices exactly certified to have TSP gap (hence 2EC gap)
  `<= 7/6`; one vertex has TSP gap 20/17 and 2EC gap exactly 7/6. No vertex above 7/6 in the sample (sample only).
* **Throughput:** 0.32 s/vertex at n = 10 (full convergence), 0.39 s/vertex at n = 11 (pruning mode). Extrapolation:
  n = 11 complete ≈ 35 CPU-min; n = 12 ≈ 20–40 CPU-h in this Python prototype (5–10 h on 4 cores); n = 13 (1.05M
  vertices) and half-integral n = 15, 16 (1.1M, 6.8M) need a compiled implementation (CHP needed 20 s on 96 cores for
  TSP `gap+` at n = 13 with CPLEX); n = 14 (17.7M) and half-integral n = 17, 18 (42M, 266M) are beyond a 4-CPU budget
  unless 2EC-specific pruning is found.
* 1,2-TSP companion: pruning by the metric gap is weak (380 of 462 vertices needed the IP at n = 10, 51 s); n = 11, 12
  feasible in Python (minutes / hours), n >= 13 needs compiled code.

**Risks seen in the pilot.** (i) The exact 2EC primal check uses a floating-point MIP on integer data; a publication needs
an exact MIP (e.g. SCIP-exact / a second solver) or a combinatorial check for the attaining vertices only (few).
(ii) Completeness of the vertex lists is taken from CHP (not re-enumerated here).

## 4. Scores (0–5)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | ABEM computed the general case only to n = 10 and n = 11..14 only over half-integral vertices (ABEM Tables 1–2, full text); CHP (v5, 8 Sep 2026) treat only TSP; FDT covers only Carr–Vempala points with an upper bound — but the likely answer (7/6 at n = 11, 12, pilot sample) is confirmatory and Petrich's 2026 thesis is unread. |
| Publication significance | 2 | Exact small-n values support/test ABEM's 6/5 conjecture, a question the Boyd / Carr–Haddadan–Newman line cares about (Boyd–Legault 2017, FDT 2023), but ABEM's own n <= 10 table remained an unpublished tech report. |
| LLM/coding-agent tractability | 5 | The pilot reproduced every published small-n value (ABEM, CHP, Qian et al.) from the public data within 9 CPU-minutes using standard LP duality. |
| Verification strength | 4 | Per-vertex exact rational dual certificates and an exact primal cost vector were produced and checked in the pilot; the remaining trusted inputs are CHP's vertex-list completeness and a MIP check of the 2EC optimum for the few attaining vertices. |
| Compute feasibility | 4 | Measured 0.39 s/vertex at n = 11 → ≈ 35 CPU-min for n = 11 and ≈ 20–40 CPU-h for n = 12 in Python; n = 13 and half-integral n = 15, 16 need compiled code (CHP: 32 core-min for TSP at n = 13). |
| Data accessibility | 5 | bonndata doi:10.60507/FK2/JK95PC is CC BY 4.0; n <= 12 files downloaded and MD5-verified (pilot `fetch_data.sh`). |
| Time to first falsifiable result | 5 | Exact `α^{2EC}_{11}` is ≈ 35 CPU-min away with the existing pilot code (pilot throughput measurement). |
| Path to minimum publishable unit | 3 | A table "exact 2EC gaps n = 11, 12 (13) + half-integral n <= 16 + 1,2-TSP re-verification" is a narrow but self-contained note; if all values equal 7/6 it becomes a data note (ABEM's precedent was never journal-published). |
| Prior-art saturation risk (5 = low risk) | 3 | Only ABEM and FDT touch small-n 2EC gaps (audit table), but the data owners (Bonn) and the IDSIA group publish small-n gap computations in 2025–2026 and the Petrich thesis is unaudited. |
| Venue fit | 3 | Operations Research Letters, Discrete Optimization or Mathematical Programming Computation (code + certificates) are realistic for a short computational note; top venues are not. |
| Reproducibility | 5 | The pilot reproduces the n <= 10 tables from a clean checkout in about 4 minutes, and dual certificates are checkable with exact linear algebra in seconds per vertex. |
| Human-expert dependency (5 = low) | 4 | The reduction (ABEM §2, Lemmas 3–4, Thm 5) and LP duality are standard and were verified from the full text; an expert should only confirm the monotonicity/pruning argument and the certificate format. |

**Competition (2024–2026), recorded separately.** Medium–high. CHP (Cook, Hougardy, Petrich) own the data and a CPLEX
`gap+` pipeline; adding 2EC separation is a small step for them, and Petrich's 2026 MSc thesis (*Structural and
computational results on the integrality gap of the subtour polytope*) is unread. The IDSIA group (Barta, Mastrolilli,
Vercesi, Villa; Encz) published small-n / structural TSP gap work in 2025–2026 (arXiv:2507.07003; Optimization Online
2026/08; arXiv:2609.19967). The data v3 (n = 16) appeared only on 2026-09-08, so the window is open now but may be short.

## 5. Decision

**PROMOTE — as a bounded, secondary quick-win project** (not a flagship): first milestone = exact `α^{2EC}_{11}` with a
complete certificate set (≈ 1 CPU-hour), then n = 12 (≈ 1 day on 4 cores), half-integral n <= 14 (re-check of ABEM
Table 2) and n = 15, 16 once a compiled separation exists, with the PS-L030 1,2-TSP re-verification (n = 11, 12) bundled.

**Kill / stop criteria.**
1. Any source (Petrich's thesis, a CHP follow-up, an IDSIA preprint) already reporting exact 2EC gaps for n >= 11 →
   `PRIOR_ART_COLLISION`; stop (ask the data owners before investing more than 1 day — a human e-mail to S. Hougardy is
   the cheapest check).
2. If `α^{2EC}_{11} = α^{2EC}_{12} = 7/6` and half-integral n <= 16 shows nothing beyond the ABEM family (13/11 at n = 16),
   downgrade to a data note/arXiv appendix and do not spend more than 3 agent-days in total.
3. If the n = 12 run cannot finish within 48 CPU-hours after one optimisation round (separation heuristics, warm pools),
   stop at n = 11 + half-integral values.
4. Any failure of the exact certificate checks that cannot be traced to numerics → stop and audit before continuing.

**PS-L030 (1,2-TSP) sub-decision: KEEP as a bundled section only** (not a standalone project): the published maxima for
n >= 10 are (n+1)/n < 10/9, so a re-verification of n = 11, 12 with complete lists is almost certainly confirmatory; the
pilot already reproduces n <= 10 (≈ 1 CPU-min).
