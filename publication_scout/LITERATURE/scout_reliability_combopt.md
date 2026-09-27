# Scout S3 — Reliability Engineering and Combinatorial-Optimization Structure (Tier A, IE/OR)

Scout run date: 2026-09-27. Scope: (a) reliability/maintenance structure, (b) IP/combinatorial-optimization structure with exact certificates, (c) OR benchmark libraries with open instances, (d) algorithmic game theory tied to OR network design.

Excluded by instruction: all-terminal uniformly-most-reliable graph existence (Boesch/Gross–Saccoman), cutting-stock MIRUP, online bin stretching, and repo topics (covering systems, graph labelling, Diophantine tuples, Gog–Magog, Earth–Moon, BPSW, Hadwiger–Nelson).

Inspection levels: `full_text` (opened and read the relevant part), `abstract` (opened abstract page), `metadata` (bibliographic page only), `snippet` (search-result snippet only). `UNVERIFIED_FROM_MEMORY` marks recollections not confirmed by a source opened in this run; those are never counted as sources.

Machine-readable companion: `scout_reliability_combopt.jsonl` (one JSON object per lead). Both files are regenerated from the scout's canonical per-lead records on every write, so a concurrent overwrite is repaired at the next write.

---

## Leads

### S3-01 — Steiner tree bidirected cut relaxation (BCR): beat the 6/5 integrality-gap lower bound or certify Bernardelli et al.'s small-n conjecture

- **Field / subfield:** Integer programming / combinatorial optimization structure / Integrality gaps of LP relaxations (Steiner tree, BCR) (tier A)
- **Status:** `LEAD`; confidence open: **high**; promise: **3/5**
- **Question / gap:** Is the integrality gap of BCR for (metric) Steiner tree strictly larger than 6/5? Equivalently, is Conjecture 1 of Bernardelli–Vercesi–Gualandi–Mastrolilli–Gambardella ('alpha_{n,t} = 6/5 for all n >= 6 and 2 < t < n') false for some small n, or can it be certified exactly for n = 6 (and 7)?
- **Strongest known result:** Lower bound 6/5 (Vicari 2020, asymptotic; also attained by small instances found heuristically by Bernardelli et al. for n = 6..9). Upper bound 1.898 in general and 12/7 for MST-optimal instances (Paschmanns–Traub, Feb 2026). Quasi-bipartite: worst known example 8/7 (search snippet).
- **Why maybe unresolved:** The lower-bound side has moved only from 36/31 (2013) to 6/5 (2020); the 2024–2026 computational attempt used heuristics (no exhaustive certification for n >= 6), so both 'no gap above 6/5 for n = 6' and 'a gap above 6/5 exists at some n <= 12' are open.
- **Minimal publishable improvement:** (i) Any explicit instance with exact rational BCR value and exact Steiner optimum whose ratio exceeds 6/5 (new best lower bound; strong venue such as IPCO/Math Prog). (ii) Weaker unit: an exact, certified determination of alpha_{6,t} (proving or refuting Conjecture 1 at n = 6) via a symmetry-reduced MILP/bilevel formulation of the 'gap problem', with exact rational re-verification.
- **Public data / benchmarks:** No data needed; instances are generated. Bernardelli et al. describe their CM model and heuristics (OTC, PHI); SteinLib not required.
- **Independent verification:** Yes: a candidate instance is a small metric; verification = exact rational LP solve of BCR (dual certificate) + brute-force Steiner optimum over all Steiner-vertex subsets.
- **Tools:** Python, exact LP (SoPlex exact / QSopt_ex or rational re-solve with sympy/python-flint), HiGHS/SCIP for search, nauty for symmetry; **compute:** Hours for n <= 8 checks; days for systematic search at n = 9..12; exhaustive certification at n = 6 is the risky part (the competitor calls it intractable by plain vertex enumeration).
- **Saturation:** Moderate: few papers on the lower-bound side; upper-bound side is hot.; **2024–2026 competition:** Medium-high: IDSIA group (Bernardelli, Vercesi, Gualandi, Mastrolilli) updated the arXiv paper through 2026; Traub group active on upper bounds.
- **Likely publication type:** Journal note (ORL / Discrete Optimization / Math Prog Computation) or IPCO if the 6/5 barrier falls.
- **Reasons to reject quickly:** If 6/5 is the true small-n optimum the likely outcome is a null computational confirmation; the competing group already ran the obvious heuristics to n = 10.
- **Sources:**
  - A. M. Bernardelli, E. Vercesi, S. Gualandi, M. Mastrolilli, L. M. Gambardella (2024). *Lower bounds for the integrality gap of the bi-directed cut formulation of the Steiner Tree Problem*. arXiv math.OC (v1 May 2024; latest version reported by the arXiv HTML page as v4, 2026). https://arxiv.org/abs/2405.13773 [arXiv:2405.13773] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Direct competitor on the lower-bound side; heuristic vertex search for n <= 10 finds 6/5 as the best gap; states two conjectures; says exhaustive enumeration is intractable for n >= 6.
  - R. Vicari (2020). *Simplex based Steiner tree instances yield large integrality gaps for the bidirected cut relaxation*. arXiv cs.DS. https://arxiv.org/abs/2002.07912 [arXiv:2002.07912] — accessed 2026-09-27, inspection `abstract`, peer reviewed: unknown. Relevance: Source of the asymptotic 6/5 lower bound (gap between BCR and BCR+ / hypergraphic).
  - P. Paschmanns, V. Traub (2026). *The Bidirected Cut Relaxation for Steiner Tree: Better Integrality Gap Bounds and the Limits of Moat Growing*. arXiv (Feb 2026). https://arxiv.org/abs/2602.19879 [arXiv:2602.19879] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Current upper bound 1.898 (12/7 for MST-optimal instances); states the best known lower bound is 6/5 (Vicari).
  - J. Byrka, F. Grandoni, V. Traub (2024). *The Bidirected Cut Relaxation for Steiner Tree Has Integrality Gap Smaller than 2*. FOCS 2024; SIAM J. Computing. https://doi.org/10.1137/24M1717725 [10.1137/24M1717725] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: First upper bound below 2 (1.9988).
- **Verbatim quotes:**
  - Bernardelli et al. (arXiv:2405.13773, HTML): Conjecture 1: "α_{n,t} = 6/5 for all n ≥ 6 and 2 < t < n"; Conjecture 2: "α^{CM}_{n,t} = 6/5 for all n ≥ 6 and 2 < t < n"
  - Bernardelli et al. abstract: "several vertices for graphs with a number of nodes <=10, which realize the best-known lower bounds on the integrality gap for the CM and the BCR formulations"
  - Paschmanns–Traub (arXiv:2602.19879): "the best known lower bound on the integrality gap of BCR is 6/5"
  - Paschmanns–Traub abstract: "We prove that the integrality gap of BCR is at most 1.898, improving significantly on the previous bound of 1.9988. For the important special case where a terminal minimum spanning tree is an optimal Steiner tree, we show that the integrality gap is at most 12/7"
  - Vicari abstract (as returned by WebFetch): "the integrality gaps tend at least to 6/5 = 1.2"
- **Notes:** The WebFetch summary of Bernardelli et al. says n = 4, 5 were enumerated completely and n = 6..9 were searched heuristically with best gap 6/5; this per-n table is a tool paraphrase, not a verbatim quote, and must be re-read before use. The same group earlier did the analogous 'gap problem' for TSP (see S3-02).

---

### S3-02 — Exact integrality gap of the 2-edge-connected subgraph LP (2EC) for n = 11..13+ using the 2026 public subtour extreme-point lists

- **Field / subfield:** Integer programming / combinatorial optimization structure / Integrality gaps (network design LPs: 2ECSS, subtour polytope) (tier A)
- **Status:** `LEAD`; confidence open: **medium**; promise: **4/5**
- **Question / gap:** Determine alpha^{2EC}_n = max ratio opt(2EC)/opt(2EC-LP) over metric costs on K_n exactly for n = 11, 12, 13 (and the half-integral restriction for n up to 16-18). Alexander–Boyd–Elliott-Magwood (ABEM) found it exactly only for n <= 10 (value 7/6 at n = 9, 10) and for 11 <= n <= 14 only over half-integer extreme points, using extreme-point lists now known to be incomplete for n = 11, 12. Conjecture 6 of ABEM: alpha^{2EC} = 6/5.
- **Strongest known result:** 6/5 <= alpha^{2EC} <= 3/2 (asymptotic families reach 6/5: Carr–Ravi; ABEM family (6k+1)/(5k+1)). Exact alpha^{2EC}_n known for n <= 10 only (max 7/6 at n = 9, 10); half-integer-restricted values 7/6 for n = 11..14; ABEM note the ratio exceeds 7/6 at n = 16 (13/11 from their family).
- **Why maybe unresolved:** Exact computation for n >= 11 was blocked by the lack of complete extreme-point lists of the subtour polytope; those lists (4,973 / 68,342 / 1,050,837 points for n = 11 / 12 / 13 per the WebFetch reading of Table 4) became public only in 2026, and Cook–Hougardy–Petrich treat only TSP.
- **Minimal publishable improvement:** Exact alpha^{2EC}_n for n = 11, 12 (and 13 if compute allows) with per-instance rational certificates, plus half-integral values to n = 16-18; a check whether the ABEM half-integer table (n = 11..14) changes with the completed lists. Short journal note (ORL / Discrete Optimization / Math Prog Computation).
- **Public data / benchmarks:** bonndata extreme-point lists (doi:10.60507/FK2/JK95PC); ABEM tables for n <= 14 as a reproduction baseline.
- **Independent verification:** Yes: for each gap-attaining extreme point x*, publish the rational cost vector c (with c.x* = 1) and certify opt(2EC, c) by an exact ILP (small n) or combinatorial enumeration; the maximization over all x* is re-runnable from the public lists.
- **Tools:** Python, HiGHS/SCIP (exact mode for final certificates), networkx, python-flint/fractions for rational checks; **compute:** n = 11, 12: hours (5k and 68k LPs with cutting planes whose separation is a small min-cost 2EC ILP); n = 13: days on 4 CPUs (about 1.05M LPs); n >= 14 general: likely infeasible (17.7M points) unless symmetry/pruning works.
- **Saturation:** Low for 2EC small-n gaps (ABEM 2006, Boyd–Legault 2017); TSP side is saturated.; **2024–2026 competition:** Medium: the Bonn group (Cook, Hougardy, Petrich) owns the data and could extend to 2EC; the IDSIA group (Mastrolilli, Vercesi) works on small-n gaps for other problems.
- **Likely publication type:** Short computational note (ORL, Discrete Optimization, INFORMS J. Computing short paper) with public certificates.
- **Reasons to reject quickly:** Result may simply confirm 7/6 or 6/5 patterns (still publishable as exact values, but modest). Need to confirm that ABEM's reformulation (max over SEP extreme points) is valid for 2EC with metric costs (parsimonious property) before building on it.
- **Sources:**
  - A. Alexander, S. Boyd, P. Elliott-Magwood (2006). *On the Integrality Gap of the 2-Edge Connected Subgraph Problem*. Technical report / manuscript, University of Ottawa (PDF on S. Boyd's web page). https://www.site.uottawa.ca/~sylvia/publications/AlexanderBoydElliottmagwood2EC.pdf [none (web PDF)] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Baseline: exact alpha^{2EC}_n for n <= 10; half-integer-only values 7/6 for n = 11..14; states Conjecture 6 (6/5).
  - W. Cook, S. Hougardy, M. Petrich (2026). *Extending Exact Integrality Gap Computations for the Metric TSP*. arXiv (submitted 13 Mar 2026, revised 8 Sep 2026). https://arxiv.org/abs/2603.12995 [arXiv:2603.12995; data doi:10.60507/FK2/JK95PC] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Complete lists of subtour-polytope extreme points for n <= 16 (half-integral n <= 18) on bonndata; finds the Boyd–Elliott-Magwood lists incomplete for n = 11, 12; treats only TSP.
  - S. Boyd, P. Legault (2017). *Toward a 6/5 Bound for the Minimum Cost 2-Edge Connected Spanning Subgraph*. SIAM J. Discrete Math. (arXiv:1512.08070). https://arxiv.org/abs/1512.08070 [arXiv:1512.08070] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Search snippet: conjecture alpha_2EC = 6/5, known 6/5 <= alpha_2EC <= 3/2; proves 6/5 for a half-integer family J.
- **Verbatim quotes:**
  - ABEM abstract: "we were able to overcome such difficulties and obtain the exact integrality gap for all values of n up to 10, and a tight lower bound for this gap for 11 ≤ n ≤ 14."
  - ABEM: "Currently no example for which the integrality gap ratio is larger than 6/5 is known."
  - ABEM: "Conjecture 6 The integrality gap α2EC for 2ECLP is 6/5."
  - ABEM Table 2 (half-integer extreme points): n = 11, 12, 13, 14 all give α2EC_n = 7/6; "we know it grows higher than 7/6 for n = 16, since for k = 2 for the family of cost functions shown in Figure 1, we have n = 16, and opt(2EC)/opt(SEP) has value 13/11 > 7/6."
  - Cook–Hougardy–Petrich: "for n=11 and n=12, the published lists of extreme points of the subtour polytope are incomplete: one extreme point is missing for n=11 and twenty-two extreme points are missing for n=12."
  - Cook–Hougardy–Petrich: "We extend the enumeration of the extreme points of the subtour polytope to instances with up to n=16 vertices in the general case. Restricted to half-integral extreme points, we extend the enumeration to n=18."
- **Notes:** Extreme-point counts per n (4,973 for n=11; 68,342 for n=12; 1,050,837 for n=13; 17,672,908 for n=14) are from the WebFetch rendering of Cook–Hougardy–Petrich Table 4 and should be re-read from the PDF before planning compute. The ABEM text was extracted locally from the PDF (pymupdf).

---

### S3-03 — 1,2-TSP subtour-LP 10/9 conjecture: re-verify n <= 12 with complete extreme-point lists and extend to n = 13..16

- **Field / subfield:** Integer programming / combinatorial optimization structure / Integrality gaps (TSP special cases) (tier A)
- **Status:** `LEAD`; confidence open: **medium**; promise: **3/5**
- **Question / gap:** Qian–Schalekamp–Williamson–van Zuylen conjecture that the subtour-LP integrality gap for TSP with all costs in {1,2} is 10/9, and verified it computationally for n <= 12. Is the verification complete given that the then-available extreme-point lists were incomplete at n = 11, 12 (Cook–Hougardy–Petrich 2026), and does the 10/9 bound hold for n = 13..16?
- **Strongest known result:** Gap <= 10/9 verified computationally for n <= 12 (Qian et al.); general upper bound 5/4 (Qian et al.), with further structured bounds by Mnich–Mömke; conjecture 10/9 open as far as the 2025–2026 searches show.
- **Why maybe unresolved:** The conjecture needs a structural proof; the only computational evidence stops at n = 12 and was obtained before complete n = 11, 12 extreme-point lists existed.
- **Minimal publishable improvement:** Certified verification that the 1,2-TSP gap is <= 10/9 for all n <= 14 (or 16), with the list of extreme points attaining 10/9, plus a note on whether the missing n = 11, 12 extreme points change anything; alternatively a counterexample (would be a major result).
- **Public data / benchmarks:** bonndata extreme-point lists (doi:10.60507/FK2/JK95PC).
- **Independent verification:** Yes: per extreme point x*, the worst 1,2-cost function is a finite combinatorial object; certificates are (x*, set of 1-edges, optimal tour cost) checkable by exact TSP on <= 16 nodes.
- **Tools:** Python, OR-Tools CP-SAT or SCIP for the per-point worst-cost MIP, Concorde-free exact TSP DP for n <= 16; **compute:** n = 13: about 1.05M extreme points x one small MIP each (days on 4 CPUs); n = 14: 17.7M points (weeks, needs pruning, e.g. only points whose support structure could beat 10/9).
- **Saturation:** Low-moderate (a handful of papers 2011–2018).; **2024–2026 competition:** Low-medium: nobody visible working on 1,2-TSP small-n since 2018, but the Bonn data owners could do it quickly.
- **Likely publication type:** Short note (ORL / Discrete Applied Math) bundled with S3-02 as 'further consequences of complete subtour extreme-point lists'.
- **Reasons to reject quickly:** If the per-point worst-case MIP is expensive, n = 14 is out of reach; likely outcome is confirmation (moderate value).
- **Sources:**
  - J. Qian, F. Schalekamp, D. P. Williamson, A. van Zuylen (2015). *On the integrality gap of the subtour LP for the 1,2-TSP*. Mathematical Programming (arXiv 2011, revised 2014; LATIN 2012). https://arxiv.org/abs/1107.1630 [arXiv:1107.1630; doi:10.1007/s10107-014-0835-4] — accessed 2026-09-27, inspection `abstract`, peer reviewed: True. Relevance: States the 10/9 conjecture and the computational verification for at most 12 cities.
  - M. Mnich, T. Mömke (2018). *Improved integrality gap upper bounds for traveling salesperson problems with distances one and two*. European J. Operational Research (arXiv:1312.2502). https://arxiv.org/abs/1312.2502 [arXiv:1312.2502] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Later upper bounds (snippet: 5/4 with one additional cutting plane, 7/6 half-integral, 10/9 subcubic support).
  - W. Cook, S. Hougardy, M. Petrich (2026). *Extending Exact Integrality Gap Computations for the Metric TSP*. arXiv. https://arxiv.org/abs/2603.12995 [arXiv:2603.12995; data doi:10.60507/FK2/JK95PC] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Complete extreme-point lists (n <= 16) that make the extension possible; reports the older lists missed 1 point (n = 11) and 22 points (n = 12).
- **Verbatim quotes:**
  - Qian et al. abstract: "We conjecture that when all edge costs $c_{ij}\in \{1,2\}$, the integrality gap is $10/9$."
  - Qian et al. abstract: "When we do not make any assumptions on the structure of the optimal subtour LP solution, we can show that integrality gap is at most $5/4$"
  - Qian et al. abstract: "We show computationally that the integrality gap is at most $10/9$ for all instances with at most 12 cities."
  - Cook–Hougardy–Petrich: "for n=11 and n=12, the published lists of extreme points of the subtour polytope are incomplete: one extreme point is missing for n=11 and twenty-two extreme points are missing for n=12."
- **Notes:** Whether Qian et al. used the Boyd lists (and therefore inherit the n = 11, 12 gap) is not yet confirmed; the full text must be read. Natural bundle with S3-02.

---

### S3-04 — Price of stability of undirected Shapley (fair cost-sharing) network design games with k = 3 (and k = 4) players: close [1.571, 1.634] by exact computer search

- **Field / subfield:** Algorithmic game theory / network design / Price of stability, Shapley cost-sharing network design games (tier A)
- **Status:** `LEAD`; confidence open: **medium**; promise: **4/5**
- **Question / gap:** What is the worst-case price of stability of 3-player undirected Shapley network design games? Known: at least 1.571 (Disser–Feldmann–Klimm–Mihalák example) and at most 286/175 ≈ 1.634 (Bilò–Bove), where the upper bound is tight only for the potential-optimal (restricted) PoS. Can an exact search over small graphs with rational weights find a 3-player game whose every Nash equilibrium costs more than 1.571·OPT? Analogous small-k questions (k = 4) and the general lower bound 348/155 ≈ 2.245 are also open.
- **Strongest known result:** k = 3: 1.571 <= PoS <= 286/175 ≈ 1.634 (upper bound Bilò–Bove 2011; restricted PoS exactly 1.634 by Disser et al.). All k: worst known 348/155 ≈ 2.245; upper bounds H_{n/2}+eps (general), O(log n / log log n) single sink, constant for broadcast (Bilò–Flammini–Moscardelli).
- **Why maybe unresolved:** No newer k = 3 bounds were found in 2014–2026 searches; the lower-bound examples were hand-built, and exhaustive/MILP search over small weighted graphs (with exact enumeration of all pure profiles to certify that every equilibrium is expensive) apparently has not been tried.
- **Minimal publishable improvement:** A single explicit 3-player instance (graph + rational weights) with exact PoS > 1.571, certified by enumerating all pure strategy profiles; or an exact k = 3 value if the lower bound reaches 286/175 (then Bilò–Bove is tight). Secondary: improved lower bounds for k = 4 or for broadcast/multicast small instances.
- **Public data / benchmarks:** None needed; instances are small graphs.
- **Independent verification:** Yes, very cheap: enumerate all s_i–t_i simple paths for 3 players, all profiles, check Nash conditions and costs in exact rationals.
- **Tools:** Python (fractions / python-flint), networkx, nauty/geng for topologies, MILP (HiGHS/SCIP/CP-SAT) for the weight-optimization inner problem; **compute:** Hours to days: graphs with <= 9-10 vertices; per topology a disjunctive MILP over profiles.
- **Saturation:** Moderate (active 2008–2016, quiet since).; **2024–2026 competition:** Low (no 2024–2026 papers found on small-k PoS).
- **Likely publication type:** Short paper (Operations Research Letters, Information Processing Letters, SAGT/WINE short paper) — a new lower bound for k = 3 with a machine-checkable instance.
- **Reasons to reject quickly:** The bilevel structure (maximize the cost of the BEST equilibrium) makes search harder than PoA search; the true k = 3 value might be the known 1.571 with no small-graph improvement. Needs confirmation that Bilò–Bove's 1.634 still stands (journal: J. Interconnection Networks 12, 2011, not opened).
- **Sources:**
  - Y. Disser, A. E. Feldmann, M. Klimm, M. Mihalák (2013). *Improving the H_k-Bound on the Price of Stability in Undirected Shapley Network Design Games*. CIAC 2013 (LNCS) / arXiv:1211.2090; journal version in Theoretical Computer Science. https://arxiv.org/abs/1211.2090 [arXiv:1211.2090] — accessed 2026-09-27, inspection `full_text`, peer reviewed: True. Relevance: States the k = 3 gap: restricted PoS 1.634 tight, unrestricted lower bound 1.571; general lower bound 348/155 from a 'complicated construction'.
  - A. Mamageishvili, M. Mihalák, S. Montemezzani (2014). *An H_{n/2} Upper Bound on the Price of Stability of Undirected Network Design Games*. arXiv:1406.3597 (MFCS 2014). https://arxiv.org/abs/1406.3597 [arXiv:1406.3597] — accessed 2026-09-27, inspection `abstract`, peer reviewed: True. Relevance: Confirms tight bounds unknown; worst known example around 2.25.
  - V. Bilò, I. Caragiannis, A. Fanelli, G. Monaco (2013). *Improved Lower Bounds on the Price of Stability of Undirected Network Design Games*. Theory of Computing Systems (SAGT 2010). https://link.springer.com/article/10.1007/s00224-012-9411-6 [doi:10.1007/s00224-012-9411-6] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: General lower bounds (snippet: 348/155 ≈ 2.245 network design, 1.862 multicast, 1.818 broadcast).
  - R. Freeman, S. Haney, D. Panigrahi (2016). *On the Price of Stability of Undirected Multicast Games*. WINE 2016 / arXiv:1610.06515. https://arxiv.org/abs/1610.06515 [arXiv:1610.06515] — accessed 2026-09-27, inspection `abstract`, peer reviewed: True. Relevance: Calls the multicast PoS 'the main open problem in this field'.
- **Verbatim quotes:**
  - Disser et al.: "Bilò and Bove [8] analyzed the case of k = 3 players and showed that the price of stability of any such game is at most 1.634 < H3 = 1.833. For this case, however, a considerable gap remains, as the worst example known has a price of stability of 74/48 ≈1.542 [7]. Thus, already for k = 3 players, the exact worst-case price of stability is unknown."
  - Disser et al. abstract: "We also present a game with k = 3 players in which such a restricted price of stability is 1.634. This shows that the analysis of Bilò and Bove (Journal of Interconnection Networks, Volume 12, 2011) is tight. In addition, we give an example for three players that improves the lower bound on the (unrestricted) price of stability to 1.571."
  - Disser et al.: "the largest known price of stability (asymptotically) is a constant, more precisely 348/155 ≈2.245 (see Bilò et al. [5]). This leaves the question of the worst-possible price of stability in undirected Shapley network design games with k players wide open."
  - Mamageishvili et al. abstract: "For undirected graphs, the situation is dramatically different, and tight bounds are not known. ... while the worst-case known example has price of stability around 2.25."
  - Freeman–Haney–Panigrahi abstract: "the main open problem in this field has been the price of stability (PoS) of multicast games."
- **Notes:** Disser et al. text was extracted locally from the arXiv PDF (pymupdf). The 1.571 example is in their paper and should be the reproduction baseline.

---

### S3-05 — Birnbaum-importance pattern conjectures (2.32)–(2.39) for linear consecutive-k-out-of-n systems: exact certified verification or counterexamples

- **Field / subfield:** Reliability engineering / Importance measures; consecutive-k-out-of-n systems (tier A)
- **Status:** `LEAD`; confidence open: **medium**; promise: **4/5**
- **Question / gap:** For Lin/Con/k/n (F or G) systems with i.i.d. components, are the open Birnbaum-importance (BI) orderings true: combinatorial (at p = 1/2) (2.32) 2k−1 ≻c 2k+1 for k ≥ 4; (2.33) i+1 ≻c i for 2k < i < 3k−1; (2.34) i ≻c tk+1 for i > tk+1, t ≥ 2; and uniform (for all 0 < p < 1) (2.35) i ≻u 2k+1 for i > 2k+1; (2.36) i ≻u k+1 for i > k+1; (2.37) 2k+2 ≻u 2k+1; (2.38) 2k+1 ≻u k+1; (2.39) 3k+2 ≻u 3k+1? (numbering from Q. Yao's 2011 dissertation; (2.32)–(2.36), (2.38) from Chang et al. 2002, (2.37), (2.39) from Zhu–Yao–Kuo).
- **Strongest known result:** Proved uniform patterns (Lemma 1 of Yao 2011) include i+1 ≻u i for i < k, k+2 ≻u k+1 for n >= 2k+3, 2k ≻u 2k+1 for n >= 4k+1; half-line versions of (2.36), (2.37) are proved; several earlier conjectured patterns were disproved by counterexample (Chang et al. 2002; Zhu–Yao–Kuo).
- **Why maybe unresolved:** The dissertation says 'We neither prove nor find counterexamples to disprove them' and lists proving them as future research; the 2011 tests were floating/symbolic on a p-grid (0.01 steps) and n <= 10k+1, so uniform claims were never certified for all p in (0,1). No later resolution was found in a 2002–2025 search.
- **Minimal publishable improvement:** Either (a) an explicit counterexample (k, n, and an exact algebraic p or integer count) to any of (2.32)–(2.39), certified by exact integer arithmetic / Sturm sequences, or (b) exact certified verification for large ranges (e.g. k <= 30, n <= 2000) plus a proof of the special cases (2.37)/(2.38) via the standard recursions. Target: IEEE Trans. Reliability, Naval Research Logistics, Statistics & Probability Letters, or Operations Research Letters.
- **Public data / benchmarks:** None needed; BI polynomials follow from the standard recursion for Lin/Con/k/n reliability.
- **Independent verification:** Yes: BI of component i equals R(n with i perfect) − R(n with i failed); for i.i.d. p these are integer-coefficient polynomials; orderings at p = 1/2 are integer comparisons; 'for all p in (0,1)' is checked by exact real-root isolation of the difference polynomial.
- **Tools:** Python + python-flint (fmpz_poly, arb root isolation) or sympy; no solver needed; **compute:** Minutes to hours on 1–4 CPUs for k <= 30, n <= 1000 (degree <= 1000 polynomials).
- **Saturation:** Moderate (1990s–2012 flurry; little since).; **2024–2026 competition:** Low (the 2016–2023 citing papers are metaheuristics for the component assignment problem).
- **Likely publication type:** Journal note (counterexample or certified verification + partial proofs).
- **Reasons to reject quickly:** If all conjectures hold in the certified range, the unit shrinks to 'certified verification', which some venues treat as incremental unless accompanied by a proof of at least one case. Need to check the IIE Transactions version and later Zhu papers for any resolution not surfaced by search.
- **Sources:**
  - Q. Yao (advisor X. Zhu) (2011). *Birnbaum Importance Patterns and Their Applications in the Component Assignment Problem*. PhD dissertation, University of Tennessee, Knoxville (TRACE repository). https://trace.tennessee.edu/utk_graddiss/1043/ [handle 20.500.14382/18535] — accessed 2026-09-27, inspection `full_text`, peer reviewed: False. Relevance: States the full list of open BI-pattern conjectures and the computational test ranges (3 <= k <= 20, 2k+1 <= n <= 10k+1, p on a 0.01 grid).
  - X. Zhu, Q. Yao, W. Kuo (2012). *Patterns of the Birnbaum importance in linear consecutive-k-out-of-n systems*. IIE Transactions 44(4). https://www.tandfonline.com/doi/abs/10.1080/0740817X.2011.566909 [doi:10.1080/0740817X.2011.566909] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Journal version of the conjectures (403 on direct fetch; content seen via search snippet).
  - Chang, Chen, Hwang (as named in the search snippet; full names not verified) (2002). *The Structural Birnbaum Importance of Consecutive-k Systems*. Journal of Combinatorial Optimization 6. https://link.springer.com/article/10.1023/A:1013803728112 [doi:10.1023/A:1013803728112] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Origin of conjectures (2.32)–(2.36), (2.38); notes results 'claimed but with incomplete proofs'.
- **Verbatim quotes:**
  - Yao (2011), Sec. 2.3.2: "We present the following conjectures on the BI patterns for a Lin/Con/k/n (either F or G) system. We neither prove nor find counterexamples to disprove them. Chang et al. (2002) made the conjectures of (2.32) – (2.36) and (2.38), and we make the new conjectures of (2.37) and (2.39)"
  - Yao (2011): "2k − 1 ≻c 2k + 1 for k ≥ 4 (2.32); i+ 1 ≻c i for 2k < i < 3k − 1 (2.33); i ≻c tk + 1 for i > tk + 1 and t ≥ 2 (2.34); i ≻u 2k + 1 for i > 2k + 1 (2.35); i ≻u k + 1 for i > k + 1 (2.36); 2k + 2 ≻u 2k + 1 (2.37); 2k + 1 ≻u k + 1 (2.38); 3k + 2 ≻u 3k + 1 (2.39)" (order symbols rendered as ≻; the extracted text shows a replacement glyph)
  - Yao (2011): "component i is said to be more uniformly B-important than component j (denoted by i ≻u j) if In(i) > In(j) for all 0 < p < 1 ... and more combinatorially B-important (denoted by i ≻c j) if In(i) > In(j) for p = 1/2"
  - Yao (2011): "we conduct more comprehensive computational tests with 3 ≤ k ≤ 20, 2k + 1 ≤ n ≤ 10k + 1, and p = 0.01, 0.02, . . . , 0.99, and, consequently, more patterns are disproved and conjectured."
  - Yao (2011): "As future research, the conjectures presented in Subsection 2.3.2 need to be proved."
- **Notes:** Full text obtained from the TRACE repository text bitstream (server/api/core/bitstreams/b15defc3-.../content). Whether conjectures quantify over all n (or n above a threshold) must be re-read in Sec. 2.3 before planning; the combinatorial versions at p = 1/2 are the cheapest first test.

---

### S3-06 — Wang–Cheng l-order conjecture: l-order of hazard-rate vectors implies likelihood-ratio order of parallel systems with exponential components (proved only for n <= 5)

- **Field / subfield:** Reliability engineering / Stochastic comparisons of systems / order statistics (tier A)
- **Status:** `OPENNESS_UNCONFIRMED`; confidence open: **medium**; promise: **2/5**
- **Question / gap:** Wang and Cheng (Comm. Statist. Theory Methods 51(19), 2022) introduce the l-order and conjecture that, for parallel systems with independent heterogeneous exponential components, the l-order between hazard-rate vectors implies the likelihood-ratio order between system lifetimes; the conjecture is reported proved for at most 5 components. Does it hold for n = 6, 7, ... or is there a certified counterexample?
- **Strongest known result:** Conjecture proved for n <= 5 components (per search snippets of Wang–Cheng 2022). Related: lr-order results for 2-component and multiple-outlier models (Balakrishnan–Zhao 2013 open problem with partial solutions, per snippet).
- **Why maybe unresolved:** No 2023–2026 paper resolving the general case surfaced in two searches; the proof technique for n <= 5 is presumably case-based and does not scale.
- **Minimal publishable improvement:** A certified counterexample for some n >= 6 (explicit rational hazard vectors with the l-order relation and an interval-arithmetic certificate that the density ratio is non-monotone), or a computer-assisted proof for n = 6 (short note in Statistics & Probability Letters / PEIS / Comm. Statist.).
- **Public data / benchmarks:** None needed.
- **Independent verification:** Yes for counterexamples: densities of exponential parallel systems are finite exponential sums; non-monotonicity of the ratio can be certified with interval arithmetic (arb) at explicit points.
- **Tools:** Python + mpmath/python-flint (arb), scipy for search; optional sympy; **compute:** Minutes to hours for counterexample search; a proof for n = 6 is research-level and may not be computational.
- **Saturation:** High (stochastic-ordering literature is large), but this specific conjecture is narrow.; **2024–2026 competition:** Medium (many groups publish stochastic-comparison papers; no one visibly on this conjecture).
- **Likely publication type:** Short note (counterexample) or partial-proof paper.
- **Reasons to reject quickly:** The exact definition of the l-order was not read (publisher page blocked); if the conjecture is true, a computational attack yields only evidence, not a proof. Must read Wang–Cheng full text before any work.
- **Sources:**
  - J. Wang, B. Cheng (2022). *Likelihood ratio ordering for parallel systems with exponential components*. Communications in Statistics – Theory and Methods 51(19) (online Jan 2021). https://www.tandfonline.com/doi/abs/10.1080/03610926.2020.1866205 [doi:10.1080/03610926.2020.1866205] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Source of the conjecture and the n <= 5 proof (content seen only in search snippets; publisher page not opened).
  - I. Arab, M. Hadjikyriakou, P. E. Oliveira (2019). *On a conjecture about the comparability of parallel systems with respect to convex transform order*. arXiv:1901.03238 (math.PR). https://arxiv.org/abs/1901.03238 [arXiv:1901.03238] — accessed 2026-09-27, inspection `abstract`, peer reviewed: unknown. Relevance: Shows the neighbouring convex-transform-order conjecture for heterogeneous exponential parallel systems fails (partial answer to a decade-old problem): evidence that such conjectures can be settled by explicit counterexamples.
- **Verbatim quotes:**
  - Arab–Hadjikyriakou–Oliveira abstract: "we prove that two heterogeneous parallel systems with independent exponentially distributed components are comparable via the star transform order while the comparison via the convex transform fails. The latter conclusion provides a partial answer to a problem that remained open for a decade."
- **Notes:** The l-order conjecture wording ('the l-order of hazard rate vectors of components implies the likelihood ratio order of parallel systems ... proved when the number of components is no more than 5') is from search-engine summaries, not a verbatim quote from the paper.

---

### S3-07 — Skiving stock problem (dual of bin covering): MIRDP conjecture Delta(E) < 2 and instances with gap above the largest known 1.2

- **Field / subfield:** Integer programming / combinatorial optimization structure / Cutting and packing LP gaps (skiving stock / bin covering), not the cutting-stock MIRUP (tier A)
- **Status:** `OPENNESS_UNCONFIRMED`; confidence open: **medium**; promise: **3/5**
- **Question / gap:** For the one-dimensional skiving stock problem (SSP), is the gap Delta(E) = z_LP rounded-down minus z_IP always < 2 (MIRDP conjecture of Martinovic–Scheithauer)? Can exact search find instances with gap larger than the largest known value 1.2?
- **Strongest known result:** Largest known SSP gap 1.2 (snippet); MIRDP proved for the divisible case, with Delta(E) < 3/2 there; general case open (snippets only).
- **Why maybe unresolved:** Same structural difficulty as the CSP MIRUP conjecture, with far fewer researchers; exact search tools (arc-flow + exact LP) developed for CSP gaps transfer directly.
- **Minimal publishable improvement:** An explicit SSP instance with certified gap > 1.2 (exact rational LP value + proven integer optimum), or exhaustive certification that no instance with item sizes/capacity up to some bound exceeds 1.2.
- **Public data / benchmarks:** None needed; instances are generated.
- **Independent verification:** Yes: exact LP (column generation re-solved in rationals) and integer optimum via arc-flow ILP with proof of optimality.
- **Tools:** Python, HiGHS/SCIP (exact mode), arc-flow formulation, python-flint rationals; **compute:** Hours to days for enumeration of small capacities; same scale as CSP gap searches.
- **Saturation:** Low-moderate (one German group).; **2024–2026 competition:** Low (no 2024–2026 SSP gap paper surfaced).
- **Likely publication type:** Short note (ORL, Discrete Optimization, Pesquisa Operacional).
- **Reasons to reject quickly:** Adjacent to the orchestrator's cutting-stock MIRUP lead (O-09); may be viewed as the same line. Largest-known-gap value and conjecture wording seen only in snippets; must read the Martinovic papers first.
- **Sources:**
  - J. Martinovic, G. Scheithauer (2016). *Integer rounding and modified integer rounding for the skiving stock problem*. Discrete Optimization. https://www.sciencedirect.com/science/article/pii/S1572528616300421 [S1572528616300421] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Introduces IRDP/MIRDP for SSP (content seen via snippet).
  - J. Martinovic, G. Scheithauer (2017). *An upper bound of Delta(E) < 3/2 for skiving stock instances of the divisible case*. Discrete Applied Mathematics. https://www.sciencedirect.com/science/article/pii/S0166218X17302731 [S0166218X17302731] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Proved bound for the divisible case.
  - J. Martinovic (et al.; exact author list not verified) (2019). *New theoretical investigations on the gap of the skiving stock problem*. Pesquisa Operacional (SciELO). https://www.scielo.br/j/pope/a/gbJztFmGWqVRp89qXS3ncpD/?lang=en [SciELO pope gbJztFmGWqVRp89qXS3ncpD] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: Snippet: 'the currently largest known gap was constructed to be Delta(E) = 1.2'; MIRDP conjecture Delta(E) < 2 (page returned 403 when fetched).
- **Notes:** No verbatim quote could be extracted (SciELO returned 403; ScienceDirect not fetched). Search summaries state: 'The MIRDP-conjecture states that Delta(E) < 2 holds for all instances of the skiving stock problem' and 'the currently largest known gap was constructed to be Delta(E) = 1.2' — treat as snippet-level. Shares tooling with orchestrator lead O-09.

---

### S3-08 — Traveling Tournament Problem: 2026 survey open problems (NL12 optimality; complementary HAP sets for constant-distance TTP(3); ILB tightness for RTTP)

- **Field / subfield:** OR benchmark libraries / sports scheduling / Traveling tournament problem (TTP) (tier A)
- **Status:** `LEAD`; confidence open: **high**; promise: **2/5**
- **Question / gap:** Open Problem 4 of the 2026 TTP overview: prove optimality for NL12 (bounds 108,629 vs 110,729). Open Problem 3: does every constant-distance CD-TTP(3) instance have an optimal solution with a complementary home/away pattern (HAP) set? Open Problem 2: is the independent lower bound ILB(k) tight for RTTP(k) with 2n-2+alpha slots?
- **Strongest known result:** Largest real-distance TTP instance solved to optimality has 10 teams; constant-distance instances solved up to 16 teams; NL12 gap about 2% (108,629 / 110,729).
- **Why maybe unresolved:** NL12 has resisted 20+ years of exact attacks (branch-and-price, Benders, DD); the HAP question is structural.
- **Minimal publishable improvement:** NL12 closure would be publishable but needs very large compute (INFEASIBLE_WITH_CURRENT_RESOURCES as a first guess). Smaller unit: exhaustive CP-SAT/SAT certification that for all n <= some N every optimal CD-TTP(3) schedule set contains one with complementary HAPs, or a counterexample (Open Problem 3).
- **Public data / benchmarks:** RobinX / Trick TTP instance pages (NL, CIRC, CON, NFL, SUPER, GALAXY).
- **Independent verification:** Counterexample/verification for Open Problem 3 is checkable by re-solving small CP models; NL12 bound certificates would need LP duals.
- **Tools:** OR-Tools CP-SAT, SCIP/HiGHS, Python; **compute:** NL12: months of cluster time (infeasible); Open Problem 3 small-n checks: hours to days.
- **Saturation:** High for NL instances; low for Open Problem 3.; **2024–2026 competition:** High for bounds (TU Wien, KU Leuven, CMU groups); low for Open Problem 3.
- **Likely publication type:** Note in Journal of Scheduling / Annals of OR if Open Problem 3 gets a counterexample; otherwise weak.
- **Reasons to reject quickly:** NL12 is a compute race we cannot win on 4 CPUs; Open Problem 3 asks 'always', so finite verification yields evidence rather than resolution unless a counterexample appears.
- **Sources:**
  - D. Van Bulck, F. Yang, D. Goossens, M. Trick (2026). *The Traveling Tournament Problem: An Overview*. arXiv:2609.03612v1 (Sept 2026). https://arxiv.org/abs/2609.03612 [arXiv:2609.03612] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Up-to-date state of the art and seven explicit open problems.
  - T. Frohner, B. Neumann, G. Raidl (TU Wien; author list per filename, not verified) (2019). *A Beam Search Approach to the Traveling Tournament Problem*. EvoCOP 2020 / TU Wien report. https://www.ac.tuwien.ac.at/files/pub/frohner-19d.pdf [none] — accessed 2026-09-27, inspection `snippet`, peer reviewed: unknown. Relevance: Snippet: NL14 BKS 188,728, LB 182,797; NL16 bounds.
- **Verbatim quotes:**
  - Van Bulck et al. (2026): "the largest TTP real-distance instance solved to optimality contains merely 10 teams."
  - Van Bulck et al. (2026): "The current best upper bound for NL12 is 110,729, with the best lower bound being 108,629, leaving a gap of approximately 2%."
  - Open Problem 3: "Determine whether there always exists an optimal solution to CD-TTP(3) that has a complementary HAP set."
  - Open Problem 4: "Determine a proven optimal solution for the NL12 instance."
  - Open Problem 2: "Determine whether there exists an α such that the ILB(k) is tight for RTTP(k) with 2n−2+α time slots, where α may depend on n and k."
- **Notes:** Quotes are as returned by WebFetch on the arXiv HTML (v1); the NL12 sentence may be a close paraphrase and should be re-checked in the PDF.

---

### S3-09 — CROWDED MARKER: small-n exact integrality-gap sweeps (metric TSP, ATSP, vertex cover, multiple knapsack, unrelated machines / restricted-assignment configuration LP)

- **Field / subfield:** Integer programming / combinatorial optimization structure / Integrality gaps by exact small-instance computation (tier A)
- **Status:** `LEAD`; confidence open: **high**; promise: **1/5**
- **Question / gap:** Should the program pursue small-n exact integrality-gap computations for the metric TSP subtour LP (n >= 17), ATSP, weighted vertex cover, multiple knapsack, unrelated machine scheduling or the restricted-assignment configuration LP?
- **Strongest known result:** TSP: exact gaps to n = 16 (27/22 at n = 16), half-integral 26/21 at n = 18; ATSP small-n (2025); restricted assignment and others (Sept 2026).
- **Why maybe unresolved:** The questions are open in general (4/3 conjecture etc.) but the small-n computational niche is owned by two well-resourced groups (Bonn; IDSIA) publishing in 2025–2026.
- **Minimal publishable improvement:** Not recommended except via the side-doors S3-02 (2EC) and S3-03 (1,2-TSP), which reuse the public TSP data for problems the data owners did not treat.
- **Public data / benchmarks:** bonndata extreme-point lists (doi:10.60507/FK2/JK95PC).
- **Independent verification:** Yes in principle, but n >= 17 enumeration is beyond 4 CPUs.
- **Tools:** n/a; **compute:** TSP n = 17 general: tens of billions of extreme points (infeasible for us).
- **Saturation:** High.; **2024–2026 competition:** High (two active groups, papers in March and September 2026).
- **Likely publication type:** n/a
- **Reasons to reject quickly:** Direct competition with the groups that own the data and methods; our marginal contribution would be small.
- **Sources:**
  - W. Cook, S. Hougardy, M. Petrich (2026). *Extending Exact Integrality Gap Computations for the Metric TSP*. arXiv (Mar 2026, rev. Sep 2026). https://arxiv.org/abs/2603.12995 [arXiv:2603.12995] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: TSP exact gap to n = 16 (6.17e9 extreme points), half-integral to n = 18.
  - K. I. Encz, M. Mastrolilli, E. Vercesi (2026). *Integrality gap preserving reductions*. arXiv (17 Sep 2026). https://arxiv.org/abs/2609.19967 [arXiv:2609.19967] — accessed 2026-09-27, inspection `abstract`, peer reviewed: unknown. Relevance: Covers weighted vertex cover, multiple knapsack, unrelated machines and restricted assignment (configuration LP), improving some lower bounds.
  - E. Vercesi, S. Gualandi, M. Mastrolilli, L. M. Gambardella (2023). *On the generation of metric TSP instances with a large integrality gap by branch-and-cut*. Mathematical Programming Computation. https://link.springer.com/article/10.1007/s12532-023-00235-7 [arXiv:2109.02454] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: IDSIA 'gap problem' methodology.
  - (authors not verified) (2025). *On the integrality gap of small Asymmetric Traveling Salesman Problems: A polyhedral and computational approach*. Discrete Optimization 57. https://dl.acm.org/doi/abs/10.1016/j.disopt.2025.100901 [doi:10.1016/j.disopt.2025.100901] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: ATSP small-n gaps already covered.
- **Verbatim quotes:**
  - Encz–Mastrolilli–Vercesi abstract (as returned): the framework involves "iteratively shrinking the input universe of the problem while guaranteeing that gap-maximizing instances remain selected"; "for some remaining cases, we improve the current lower bound using our technique"
  - Cook–Hougardy–Petrich: "Restricted to half-integral extreme points, we extend the enumeration to n=18."
- **Notes:** Recorded so that the orchestrator does not re-scout this niche. Also relevant as a caution for S3-01 (the IDSIA group also works on Steiner BCR).

---


## Search log

All accesses on 2026-09-27. "WS" = WebSearch query; "WF" = WebFetch of a URL; "curl" = direct download via the proxy for PDF/text extraction.

| # | type | query / URL | outcome |
|---|---|---|---|
| 1 | WS | bidirected cut relaxation Steiner tree integrality gap lower bound instances 36/31 improved | Found Vicari 2020 (6/5), Paschmanns–Traub 2026 (1.898), BGT FOCS 2024 |
| 2 | WF | arxiv.org/abs/2602.19879 | Abstract: BCR upper bound 1.898, 12/7 MST-optimal |
| 3 | WF | arxiv.org/abs/2002.07912 | Vicari abstract: gaps tend to at least 6/5 |
| 4 | WF | arxiv.org/html/2602.19879 | Quote: best known lower bound 6/5 |
| 5 | WS | "bidirected cut relaxation" integrality gap "lower bound" new instances 2024–2026 quasi-bipartite | Found Bernardelli et al. arXiv:2405.13773 (competitor) |
| 6 | WF | arxiv.org/abs/2405.13773 | Abstract: heuristic small-instance search, n <= 10, two conjectures |
| 7 | WF | arxiv.org/html/2405.13773 | Conjectures 1–2 (alpha_{n,t} = 6/5) quoted -> S3-01 |
| 8 | WS | integrality gap subtour elimination LP small n n=13 n=14 metric TSP Vercesi Gualandi Mastrolilli | IDSIA MPC 2023; n+6 nonzeros paper; ATSP small-n 2025; 'Integrality gap preserving reductions' 2026 |
| 9 | WS | 2-edge-connected spanning subgraph LP integrality gap 6/5 conjecture computational small n | ABEM 2006 PDF; Boyd–Legault 2017 |
| 10 | WF | arxiv.org/abs/2609.19967 | Encz–Mastrolilli–Vercesi Sept 2026: vertex cover, multiple knapsack, unrelated machines, restricted assignment (crowding signal) |
| 11 | WF+pymupdf | site.uottawa.ca/~sylvia/publications/AlexanderBoydElliottmagwood2EC.pdf | Full text: exact alpha2EC_n for n <= 10, half-integer 11..14, Conjecture 6 (6/5) -> S3-02 |
| 12 | WS | Boyd Elliott-Magwood extreme points subtour polytope n = 11 12 ... | Found Cook–Hougardy–Petrich arXiv:2603.12995 |
| 13 | WF | arxiv.org/abs/2603.12995 | Abstract: n <= 16 general, 18 half-integral; missing points in old lists; public data |
| 14 | WF | arxiv.org/html/2603.12995 | Table 4 counts and gaps; bonndata DOI 10.60507/FK2/JK95PC; TSP only -> S3-02, S3-03 |
| 15 | WS | 1,2-TSP subtour LP integrality gap conjecture 10/9 computational small n | Qian et al. Math Prog 2015 |
| 16 | WF | arxiv.org/abs/1107.1630 | Abstract quoted: 10/9 conjecture, verified n <= 12 -> S3-03 |
| 17 | WS | "1,2-TSP" ... "10/9" conjecture resolved OR improved 2022–2025 | Mnich–Mömke EJOR 2018; no resolution found |
| 18 | WS | price of stability undirected network design fair cost sharing lower bound 2.245 348/155 | Bilò et al. TOCS 2013; broadcast/multicast bounds |
| 19 | WF | link.springer.com/article/10.1007/s00224-012-9411-6 | Redirect to login (not read) |
| 20 | WS | "price of stability" "network design" "fair cost" undirected "lower bound" new 2019–2025 | Freeman–Haney–Panigrahi 2016; no newer lower bounds |
| 21 | WF | arxiv.org/abs/1610.06515 | Abstract quoted (main open problem) |
| 22 | WF | arxiv.org/abs/1406.3597 | Abstract quoted (worst-case known example ~2.25) |
| 23 | WS | price of stability ... three players ... 286/175 OR 1.634 OR 1.65 | Disser et al. arXiv:1211.2090 |
| 24 | WF | arxiv.org/abs/1211.2090 | Abstract summary |
| 25 | WF+pymupdf | arxiv.org/pdf/1211.2090 | Full text: k=3 gap [1.571, 1.634] quoted -> S3-04 |
| 26 | WS | "price of stability" "three players" ... 1.571 improved | No newer work; arXiv:2312.02668 irrelevant |
| 27 | WF | arxiv.org/abs/2312.02668 | Irrelevant (approximate NE algorithms) |
| 28 | WS | uniformly most reliable two-terminal graphs Bertrand Goff Graves Sun conjecture Networks | Bertrand et al. 2018; Romero 2025 LMRTTG; Brown 2020 node failures |
| 29 | WF | arxiv.org/html/2509.16514 | Romero 2025: locally most reliable two-terminal graphs settled for n >= 4 |
| 30 | WF | onlinelibrary.wiley.com/doi/abs/10.1002/net.22085 | 403 (not read) |
| 31 | WS | Romero "uniformly optimally reliable graphs" survey arXiv open problems ... | Only excluded all-terminal UMR/Boesch items (skipped) |
| 32 | WS | residual connectedness reliability optimal graphs open problem ... Brown McMullin | Split reliability 2023; node reliability papers |
| 33 | WF | arxiv.org/abs/2103.13923 | Node reliability: arbitrarily many inflection points (settled) |
| 34 | WS | all-terminal reliability polynomial "inflection points" simple graph ... | Reliability-roots activity 2026 (Buys; Omar) |
| 35 | WF | arxiv.org/abs/2604.07541 | Buys 2026 confirms Brown–McMullin density conjecture (area active) |
| 36 | WS | consecutive-k-out-of-n system Birnbaum importance pattern conjecture ... | Zhu–Yao–Kuo IIE Trans 2012 |
| 37 | WF | tandfonline.com/doi/abs/10.1080/0740817X.2011.566909 | 403 (not read) |
| 38 | WS | "Birnbaum importance" "consecutive-k-out-of-n" conjecture Zhu Yao Kuo ... | Yao 2011 dissertation (open access) |
| 39 | WF | trace.tennessee.edu/cgi/viewcontent.cgi?...article=2129 | 404 |
| 40 | WF | trace.tennessee.edu/utk_graddiss/1043/ | Abstract page |
| 41 | WF+curl | trace.tennessee.edu/handle/20.500.14382/18535 and server/api/core/bitstreams/.../content | Full text obtained; conjectures (2.32)–(2.39) quoted -> S3-05 |
| 42 | WS | "structural Birnbaum importance" ... consecutive-k conjecture Chang Hwang 2002 ... | No later resolution found |
