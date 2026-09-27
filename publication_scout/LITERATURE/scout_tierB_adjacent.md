# Scout report: TIER B ADJACENT FIELDS (AGT / social choice / fair division, online & approximation algorithms, network science & graph theory, applied probability, information & coding theory, formal methods)

- **Scout lane:** S4 (Tier B adjacent fields)
- **Started:** 2026-09-27 (UTC), literature-scout subagent of the publication-scout session
- **Mandate:** find publishable, verifiable open questions / conjectures / bound gaps / suspicious published claims in six
  fields adjacent to IE/OR, where discovery is hard but verification is cheap (explicit objects, exact LP duals, SAT/DRAT,
  interval-arithmetic certificates), feasible on 4 CPUs within hours-days, with low 2024-2026 competition.
- **Excluded (covered elsewhere or in our repositories):** graph labelling, graph reconstruction, Hadwiger-Nelson,
  Earth-Moon/biplanar colouring, Barnette, snarks of large girth, hypohamiltonian graphs, (n,r)-arcs, Folkman numbers, Ramsey
  numbers, chromatic number of girth-g graphs, perfect 1-factorisations, Kotzig, queen domination, uniformly most reliable
  graphs, online bin stretching, covering systems/IRDCS, Diophantine tuples, BPSW, Gog-Magog, Bulgarian solitaire, tree
  labelling, CRNs, three-body, Tammes, superpatterns, r_3(N), integer complexity, Lehmer, spoof/unitary perfect numbers,
  D-optimal designs, STS, integral point sets, Soltes graphs, permutation snarks, covering designs C(v,k,t), Erdos #617,
  cubic Diophantine equations, Sombor indices, stack sorting, permutation-poset unimodality, abelian squares, polyomino order.
- **Inspection levels:** `full_text` (opened and read the relevant part), `abstract` (opened abstract page), `metadata`
  (bibliographic record only), `snippet` (search-result snippet only). `UNVERIFIED_FROM_MEMORY` = recalled, not a source.
- **Machine-readable twin:** `scout_tierB_adjacent.jsonl` (one JSON object per lead, keys as specified by the orchestrator).

Status labels used: `LEAD`, `OPENNESS_UNCONFIRMED` only. No claim of SOLVED/NEW/FIRST/OPTIMAL/BEST/RECORD is made here.

---

## Leads

(appended incrementally below as each lead is researched)

### S4-01 — Maximum number of Nash equilibria in small nondegenerate bimatrix games beyond 5x5 (4x6, 5x6, 6x6): active single-group race

- **Field / subfield:** Algorithmic game theory / Equilibrium enumeration / polytope combinatorics (Quint-Shubik / von Stengel line)  |  **Status:** `LEAD`  |  **Confidence open:** high  |  **Promise (1–5):** 2
- **Question / gap:** What is the maximum number of Nash equilibria of a nondegenerate m x n bimatrix game for the smallest open sizes (4 x 6, 5 x 6, 6 x 6, 4 x n)? The square case is settled for n <= 5 (Quint-Shubik bound 2^n - 1 holds; 5x5 settled 2024/25) and 4x5 is settled (17) in Sept 2026; 6x6 is known to exceed 2^6-1 (von Stengel's 1999 construction) but its exact maximum is open.
- **Strongest known result:** n x n: max = 2^n - 1 for n <= 5 (5x5 = 31, MOR 2025); 6x6 >= 75 (von Stengel 1999; the 2026 paper reports '76 equilibria in a 6x6 game' for the swap-labelled cyclic construction, apparently counting the artificial equilibrium - to be checked). 3 x n: 2n+1 achievable (n = 3, n >= 5); 4x5 max = 17 (Sept 2026). Upper bounds for 6x6 come from the upper-bound theorem / stable-set bound and are far from 75.
- **Why maybe unresolved:** Exact maxima require exhaustive search over combinatorial types of pairs of simple polytopes and all facet labellings; each new size multiplies the search space. The 2026 paper only proves 4x5 and gives constructions/conjectures for larger even sizes.
- **Minimal publishable improvement:** Exact maximum for one new size (e.g. 4x6 via simple 4-polytopes with 10 facets = duals of simplicial 4-polytopes with 10 vertices, plus simple 6-polytopes with 10 facets) with the stable-set bound as pruning; or a 6x6 game with more equilibria than the cyclic/swap construction (explicit rational payoff matrices, trivially verifiable by support enumeration).
- **Public data / benchmarks:** Firsching's enumeration of simplicial 4-spheres/polytopes with few vertices (used by the 2026 paper); classification of dual neighborly 5-polytopes with 10 facets (used by the 2025 paper).
- **Independent verification:** Lower bounds: yes, cheap (enumerate all equilibria of an explicit nondegenerate game in exact arithmetic, e.g. lrsnash). Exact maxima: verification = rerun of the exhaustive polytope-labelling search (moderate).
- **Tools:** polymake/lrslib (lrsnash), exact rational arithmetic, polytope databases, C++ search with stable-set pruning  |  **Compute:** 4x6: unknown, likely days (10! labellings times ~1e5 polytope types before pruning); 6x6 constructions: hours
- **Saturation:** medium (classical question; one group has settled the last two small cases in 2024-2026)  |  **Competition 2024–26:** high for this specific table: Ickstadt-Theobald-von Stengel published 5x5 (MOR 2025) and 4x5 (arXiv 21 Sep 2026) and hold the datasets and code
- **Likely publication type:** short note (IJGT / Games and Economic Behavior / Optimization Letters) if a new size is settled
- **Reasons to reject quickly:** Direct collision with an active expert group that published 6 days ago and has the pipeline; exact maxima need large polytope databases.
- **Sources:**
  - C. Ickstadt, T. Theobald, B. von Stengel (2025). *A Stable-Set Bound and Maximal Numbers of Nash Equilibria in Bimatrix Games*. Mathematics of Operations Research (arXiv v1 Nov 2024, v3 Sep 2025). arXiv:2411.12385; 10.1287/moor.2024.0809 — <https://arxiv.org/abs/2411.12385> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: settles 5x5 (Quint-Shubik bound 31 holds) with a stable-set obstruction plus the classification of 159,375 dual neighborly 5-polytopes with 10 facets
  - C. Ickstadt, T. Theobald, B. von Stengel (2026). *Equilibrium Numbers in Non-Square Bimatrix Games*. arXiv preprint (dated 21 Sep 2026). arXiv:2609.24878 — <https://arxiv.org/html/2609.24878> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: settles 4x5 (=17) by exhaustive computation over Firsching's polytope data; constructions for 3xn, 4xn, 6xn; computational evidence up to d=n=8 (9 days on a laptop); shows the group is actively extending the table
- **Verbatim quotes:**
  - "We answer it positively for the remaining case n=5, which had been open since 1999." (Ickstadt-Theobald-von Stengel, arXiv:2411.12385 abstract)
  - "This bound is verified directly using the known classification of the 159,375 combinatorial types of dual neighborly polytopes in dimension 5 with 10 facets." (arXiv:2411.12385 abstract)
  - "The maximum number of Nash equilibria in a nondegenerate 4×5 game is 17" (arXiv:2609.24878, as returned by WebFetch)
  - "Theorem 11 can be applied to n=6, where it shows that the swap permutation π in (10) is an optimal labeling of Q. It gives rise to 76 equilibria in a 6×6 game." (arXiv:2609.24878, as returned by WebFetch)
  - "the proofs of tight bounds...unfortunately do not extend to d=8 and beyond" (arXiv:2609.24878, as returned by WebFetch; ellipsis from tool)
- **Scout notes:** Record-keeping lead: the natural next sizes (4x6, 5x6, 6x6) are being worked on by the group that owns the datasets. Only worth pursuing as an explicit-construction search for 6x6 games beating the swap/cyclic construction (cheap to verify), and only after contacting/reading the 2026 paper in full. The '76' vs von Stengel's '75' discrepancy should be resolved by reading the PDF (artificial equilibrium counted or not).
- **Searches for this lead:**
  - WebSearch 'maximum number of Nash equilibria nondegenerate 5x5 bimatrix game open problem upper bound' -> MOR 2025 (5x5 settled) and arXiv 2609.24878 (Sept 2026, non-square)
  - WebFetch arxiv.org/html/2609.24878 (twice: results; open questions) ; WebFetch arxiv.org/abs/2411.12385 (abstract)

### S4-02 — MMS impossibility for three agents with 10-12 items: beat Feige-Sapir-Tauber's 39/40 (goods) or 44/43 (chores), or certify them

- **Field / subfield:** Fair division / Maximin share (MMS) allocations of indivisible items; small-instance negative examples  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 4
- **Question / gap:** For three agents with additive valuations, what is the largest alpha such that an alpha-MMS allocation always exists? Known: alpha in [11/12, 39/40] for goods and, for chores, the best factor lies in [44/43, 19/18]. FST (2021) proved 39/40 is worst possible among instances with nine items; it is open whether 10, 11 or 12 items allow a larger gap for n = 3. For n = 4 the Sept 2026 bound is 20/21 (goods) and 31/30 (chores) with 11 items.
- **Strongest known result:** n = 3 goods: 11/12 <= alpha_3 <= 39/40 (FN 2022; FST 2021). n = 3 chores: 44/43 <= beta_3 <= 19/18. n = 4: alpha_4 <= 20/21, beta_4 >= 31/30 (Ezra-Garbuz, Sept 2026). General n: 1 - Omega((log n)^-2) impossibility (Ezra-Garbuz 2026).
- **Why maybe unresolved:** FST's optimality proof covers only nine items; the Sept 2026 paper jumps to four agents and says nothing about three agents with more items. Worst-case instances are highly structured (matrix-like valuations with small integer perturbations), which suits a structured computer search (MILP over perturbation patterns, local search) over 10-12 items.
- **Minimal publishable improvement:** An explicit 3-agent instance with 10-12 goods where every allocation gives some agent < 39/40 of her MMS (or 3-agent chores instance > 44/43); alternatively, a 4-agent instance beating 20/21 / 31/30, or a computer-assisted proof that 39/40 is optimal for 3 agents and 10 items within a structured class.
- **Public data / benchmarks:** None required; the FST and Ezra-Garbuz instances serve as seeds (valuation tables printed in the papers).
- **Independent verification:** Yes, cheap and exact: compute each agent's MMS by enumerating the 3^m partitions (m <= 12: 531,441) and check all 3^m allocations with integer arithmetic; Ezra-Garbuz already publish such a checker style.
- **Tools:** Python/C with integer arithmetic; MILP (HiGHS/SCIP) or CP-SAT for the inner max-min; local search / structured enumeration over integer valuation matrices  |  **Compute:** verification seconds; discovery hours-days on 4 CPUs (search over structured valuation families)
- **Saturation:** medium: MMS is a very active area, but negative small-instance examples have few papers (KPW 2018, FST 2021, Ezra-Garbuz 2026)  |  **Competition 2024–26:** moderate-high: Ezra-Garbuz posted 4-agent improvements on 14 Sep 2026; Feige's group owns the n = 3 case; others may now attack n = 3 with more items
- **Likely publication type:** short paper (IPL / Operations Research Letters / SAGT / WINE) with a verified instance
- **Reasons to reject quickly:** If the FST full text (not yet read) proves an item-independent 39/40 bound for n = 3 or conjectures it with strong evidence, discovery may be hopeless; area is fashionable so a scoop risk exists within months.
- **Sources:**
  - U. Feige, A. Sapir, L. Tauber (2021). *A tight negative example for MMS fair allocations*. WINE 2021 (LNCS), arXiv 2104.04977. arXiv:2104.04977; 10.1007/978-3-030-94676-0_20 — <https://arxiv.org/abs/2104.04977> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: 3 agents/9 goods: 39/40; 9 items is worst possible at 1/40; no negative example when m - n < 6; 3 agents/9 chores: gap 1/43
  - U. Feige, A. Norkin (2022). *Improved maximin fair allocation of indivisible items to three agents*. arXiv preprint 2205.05363. arXiv:2205.05363 — <https://arxiv.org/abs/2205.05363> — accessed 2026-09-27; inspection `abstract`; peer reviewed: unknown. Relevance: positive side for n = 3: 11/12-MMS (goods) and 19/18-MMS (chores) always exist
  - T. Ezra, T. Garbuz (2026). *Improved Impossibility Bounds for Maximin Share Allocations*. arXiv preprint (submitted 14 Sep 2026). arXiv:2609.15085 — <https://arxiv.org/html/2609.15085> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: 4 agents / 11 items: 20/21 (goods, MMS 2121 vs 2020) and 31/30 (chores); verification by exhaustive enumeration of all 4^11 allocations (Python, Appendix B); discovery method not disclosed; does not revisit n = 3
- **Verbatim quotes:**
  - "For three agents and nine items, we design an instance in which at least one agent does not get more than a 39/40 fraction of her maximin share. Moreover, we show that there is no negative example in which the difference between the number of items and the number of agents is smaller than six, and that the gap (of 1/40) of our example is worst possible among all instances with nine items." (Feige-Sapir-Tauber, arXiv:2104.04977 abstract)
  - "For three agents and nine chores, we design an instance in which the MMS gap is 1/43." (FST abstract)
  - "11/12-MMS allocation always exists, improving over the previously known bound of 8/9" (Feige-Norkin, arXiv:2205.05363 abstract, as returned by WebFetch)
  - "19/18-MMS allocation always exists" (Feige-Norkin abstract, as returned by WebFetch)
  - "We construct an instance with four agents and eleven items in which every agent has MMS equal to 2121, but every allocation gives some agent value at most 2020." (Ezra-Garbuz, arXiv:2609.15085, Sec. 3)
- **Scout notes:** Best attack: parametrise FST-style instances (3x3 or 3x4 'matrix' base values plus small perturbations) with 10-12 items; inner problem is tiny, so millions of candidate valuation profiles can be screened per hour. Also try n = 4 with 10 items (does a gap already exist at m - n = 6?) and n = 4 with 12 items to beat 20/21. Read FST full text first for their structural lemmas and for the proof method of 9-item optimality.
- **Searches for this lead:**
  - WebSearch 'maximin share three agents 39/40 tight negative example best approximation 3 agents open gap 11/12' -> FST 2021; Ezra-Garbuz Sept 2026
  - WebFetch arxiv abs 2609.15085 and html full text (discovery method not disclosed; n = 3 not revisited)
  - WebSearch '"three agents" maximin share 11/12 Feige Norkin improved guarantee 2024 2025' -> no improvement of 11/12 found in snippets (IJCAI 2025 subsidy / subadditive variants only)
  - WebFetch arxiv abs 2104.04977 and 2205.05363

### S4-03 — Condorcet dimension of elections: does any election need a Condorcet winning set of size 4? (gap 3 vs 5)

- **Field / subfield:** Social choice / Condorcet winning sets / committee voting; MILP and SAT searches with dual-LP certificates  |  **Status:** `LEAD`  |  **Confidence open:** high  |  **Promise (1–5):** 3
- **Question / gap:** Is there an election (strict rankings) whose Condorcet dimension is at least 4, i.e. no set of 3 candidates such that every outside candidate is beaten by a member preferred by a majority? Elections of dimension 3 exist; size 5 always suffices (Nguyen et al. 2025, after Charikar et al. 2025's size 6). The April 2026 MILP search found nothing needing more than 3 and conjectures a dual-LP bound u*_k <= 2/k that would imply size 4 suffices.
- **Strongest known result:** Lower bound: elections of Condorcet dimension 3 exist (Elkind-Lang-Saffidine line; UNVERIFIED_FROM_MEMORY for the original construction). Upper bound: a Condorcet winning set of size 5 always exists (Nguyen et al. 2025, as cited in arXiv:2604.19851). Computational: no election of dimension >= 4 among the searched moderate-size elections (m <= 7 reported).
- **Why maybe unresolved:** The general question is a genuine open problem with a 3-vs-5 gap; the April 2026 search stops at small m and the dual-LP conjecture is unproved even for fixed small m and k.
- **Minimal publishable improvement:** (a) Certified exhaustive non-existence of dimension-4 elections for m = 8 (or 9) candidates under an infinite-electorate (fractional profile) model, with an exact rational LP/MILP certificate; or (b) exact rational proofs of u*_k <= 2/k for all m <= M and k = 3, 4 (each a finite LP) - evidence for Conjecture 1.1; or (c) an explicit election of dimension 4 (cheap to verify).
- **Public data / benchmarks:** None; the 2026 paper's MILP models (code availability not checked) are the baseline.
- **Independent verification:** Counterexample: trivially (check all C(m,3) triples against all outside candidates using the pairwise majority matrix). Non-existence for fixed m: needs a certificate (exact LP duals per committee or VeriPB/DRAT proof of the MILP/SAT model); moderate.
- **Tools:** exact LP (SoPlex exact / QSopt_ex), MILP (Gurobi/HiGHS), SAT with symmetry breaking (CaDiCaL + DRAT), Python  |  **Compute:** m = 8: 8! = 40,320 ranking types as fractional variables - LP sizes fine; exhaustive committee-case splitting likely hours-days on 4 CPUs
- **Saturation:** medium-high (hot topic since Charikar et al. STOC 2025)  |  **Competition 2024–26:** high: CMU automated-reasoning group (Martins) + Charikar/Nguyen line + metric-version papers in 2025-2026
- **Likely publication type:** AAAI/IJCAI/SAT/CP paper or short journal note if (a)/(b) is achieved; major result if (c)
- **Reasons to reject quickly:** Crowded with strong groups; the natural next computational step (bigger m) is exactly what the April 2026 authors will do; the full resolution needs a proof, not computation.
- **Sources:**
  - I. Zilberstein, R. E. Berker, G. Li, R. Martins (2026). *Is Four Enough? Automated Reasoning Approaches and Dual Bounds for Condorcet Dimensions of Elections*. arXiv preprint (21 Apr 2026). arXiv:2604.19851 — <https://arxiv.org/abs/2604.19851> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: state of the art: MILP / infinite-electorate MILP search (results for m <= 7), no dimension-4 election found; Conjecture 1.1 (dual LP value u*_k <= 2/k); cites Charikar et al. 2025 (k = 6) and Nguyen et al. 2025 (k = 5)
  - (search result) unknown authors (2026). *Condorcet-Winning Sets and Peer Selection in Planar Metric Elections*. arXiv preprint 2608.27653. arXiv:2608.27653 — <https://arxiv.org/pdf/2608.27653> — accessed 2026-09-27; inspection `snippet`; peer reviewed: False. Relevance: follow-up activity (Aug 2026) on a restricted (metric) version; shows the topic is live
- **Verbatim quotes:**
  - "Despite extensive search on moderate-sized elections, we fail to find any election requiring a committee larger than size 3." (Zilberstein et al., arXiv:2604.19851)
  - "In a recent breakthrough, Charikar et al. (2025) prove that a set of size k=6 is always sufficient." ... "Most recently, Nguyen et al. (2025) refine this analysis to show that k=5 candidates always suffices." (arXiv:2604.19851, as returned by WebFetch)
  - "The most promising direction is the formal analysis of the simplified dual linear program. Proving that the optimal solution to the dual is bounded by 2/k would begin to close the gap between the existence and impossibility results in this domain." (arXiv:2604.19851, as returned by WebFetch)
- **Scout notes:** Good problem, but expert competition. A differentiated angle is (b): produce exact rational dual certificates proving u*_k <= 2/k for every m up to some M (a family of finite LPs, symmetric under S_m so reducible by orbit methods), which is verification-cheap and complements the CMU heuristic search.
- **Searches for this lead:**
  - WebSearch 'Condorcet dimension 4 election exists open question Condorcet winning set size 3 computer search' -> arXiv:2604.19851 (Apr 2026), arXiv:2410.09201 (metric spaces), arXiv:2608.27653 (Aug 2026 planar metric)
  - WebFetch arxiv abs + html 2604.19851

### S4-04 — Exact price of stability of 3-player undirected Shapley network design games: close [1769/1126 ~ 1.571, 286/175 ~ 1.634]

- **Field / subfield:** Algorithmic game theory / Price of stability / network cost-sharing games; small-parameter worst-case instance search  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 4
- **Question / gap:** What is the worst-case price of stability (PoS) of undirected Shapley (fair cost sharing) network design games with k = 3 players? Known: 1769/1126 ~ 1.571 <= PoS(3) <= 286/175 ~ 1.634, and the upper-bound technique (potential-optimal equilibria) cannot go below 286/175. Similar small-k questions for k = 4, 5 (only general bounds known).
- **Strongest known result:** k = 2: PoS = 4/3 exactly. k = 3: 1769/1126 ~ 1.571 (Disser et al. 2015) <= PoS(3) <= 286/175 ~ 1.634 (Bilo-Bove 2011). General k: lower 348/155 ~ 2.245 (Bilo et al.), upper (1 - Theta(1/k^4)) H_k (Disser et al.). No later small-k improvement found in two follow-up searches (2015-2026).
- **Why maybe unresolved:** The 1.571 example was a single hand-designed 5-vertex network checked by exhaustive enumeration; no systematic computer search over small weighted graphs appears in the literature. The authors state 'already for k = 3 players, the exact worst-case price of stability is unknown'.
- **Minimal publishable improvement:** An explicit 3-player instance (small graph with rational edge costs) with PoS > 1769/1126, verified by exhaustive enumeration of strategy profiles; or a computer-assisted proof of a better upper bound for k = 3 (below 286/175 would require non-potential-based reasoning - harder). Same for k = 4 lower bounds as a secondary table.
- **Public data / benchmarks:** None; the 5-vertex example of Disser et al. (Fig. 2(b)) serves as a seed.
- **Independent verification:** Yes, cheap and exact: enumerate all simple s_i-t_i paths per player, all profiles, check Nash conditions with rational arithmetic, compute the social optimum (Steiner forest) by enumeration.
- **Tools:** Python/C++ with exact rationals; MILP (for fixed graph topology, the edge costs making a target profile the unique/cheapest NE form a disjunctive linear system); graph enumeration (nauty geng) for topologies with <= 7-8 vertices  |  **Compute:** hours-days on 4 CPUs (topologies up to ~8 vertices, MILP per topology/profile pattern)
- **Saturation:** low for the k = 3 exact question (3-4 papers, last numeric progress 2013-2015)  |  **Competition 2024–26:** low: no 2024-2026 paper on small-k PoS found; recent AGT work focuses on weighted/approximate variants
- **Likely publication type:** short note (IPL / ORL / SAGT) with a certified instance; stronger if combined with a structural reduction bounding the graph size
- **Reasons to reject quickly:** Worst cases might need large graphs (the general 2.245 construction is recursive), making small-graph search insufficient; improvement may be tiny (third decimal).
- **Sources:**
  - Y. Disser, A. E. Feldmann, M. Klimm, M. Mihalak (2015). *Improving the Hk-bound on the price of stability in undirected Shapley network design games*. Theoretical Computer Science 562:557-564 (CIAC 2013; arXiv 1211.2090). arXiv:1211.2090; 10.1016/j.tcs.2014.10.037 (DOI UNVERIFIED_FROM_MEMORY) — <https://www2.mathematik.tu-darmstadt.de/~disser/pdfs/DisserFeldmannKlimmMihalak15.pdf> — accessed 2026-09-27; inspection `full_text`; peer reviewed: True. Relevance: states the k = 3 gap: lower bound 1769/1126 ~ 1.571 from a 5-vertex network verified 'by exhaustive enumeration of all strategy profiles'; upper bound 286/175 ~ 1.634 (Bilo-Bove 2011) is tight for the potential-optimal PoS/PoA
  - V. Bilo, R. Bove (2011). *Bounds on the price of stability of undirected network design games with three players*. Journal of Interconnection Networks 12(1-2):1-17. 10.1142/S0219265911002824 — <https://www.worldscientific.com/doi/abs/10.1142/S0219265911002824> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: upper bound 1.634 for k = 3
  - V. Bilo, I. Caragiannis, A. Fanelli, G. Monaco (2013). *Improved Lower Bounds on the Price of Stability of Undirected Network Design Games*. Theory of Computing Systems (SAGT 2010). 10.1007/s00224-012-9411-6 — <https://link.springer.com/article/10.1007/s00224-012-9411-6> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: general (many-player) lower bound 348/155 ~ 2.245; broadcast/multicast lower bound 12/7 ~ 1.714 per search snippet
- **Verbatim quotes:**
  - "Bilò and Bove [3] analyzed the case of k = 3 players and showed that the price of stability of any such game is at most 1.634 < H3 = 1.83̄3. For this case, however, a considerable gap remains, as the worst example known has a price of stability of 74/48 ≈1.542 [7]. Thus, already for k = 3 players, the exact worst-case price of stability is unknown." (Disser et al., TCS 2015, Sec. 1)
  - "We can slightly improve this bound by presenting a game with three players whose price of stability is 1769/1126 ≈1.571. Consider the network with 5 vertices shown in Fig. 2(b). By exhaustive enumeration of all strategy profiles, one can verify that only the strategy profile in which each player i uses the edge (si, ti) is a Nash equilibrium." (Disser et al., Sec. 4)
  - "Our result in particular implies that it is impossible to push the upper bound on the price of stability for three-player Shapley network design games on undirected networks below 286/175 by using inequalities that are only valid for global minima of the potential function." (Disser et al., Sec. 4)
- **Scout notes:** Very clean target: small graphs, 3 players, exact rational verification. Search design: enumerate connected graphs on 5-8 vertices with 3 terminal pairs; for a candidate 'bad' NE profile and optimum support, solve an LP/MILP over edge costs maximising cost(NE)/cost(OPT) subject to NE conditions for the target and non-equilibrium (some improving deviation) for every cheaper profile (disjunctions via binaries). Also check the Christodoulou et al. 74/48 example for reuse.
- **Searches for this lead:**
  - WebSearch 'price of stability undirected network design games lower bound 348/155 computer search broadcast games open' -> Bilo et al. 2010/2013; Disser et al. 2015
  - WebFetch Disser et al. TCS 2015 PDF (binary; text extracted locally with PyMuPDF)
  - WebSearch '"price of stability" "three players" undirected Shapley network design 1.571 OR 1769/1126 improved lower bound' -> no later improvement
  - WebSearch 'Shapley network design games price of stability small number of players exact value computer-aided 2023 2024 2025' -> only weighted/approximate-equilibrium variants (arXiv 2312.02668), no small-k progress

### S4-05 — Maximum number of stable matchings for 6 men and 6 women (Knuth's problem, OEIS A357269: 1, 2, 3, 10, 16, ?)

- **Field / subfield:** Algorithmic game theory / Stable matching; extremal counts via constraint programming and rotation posets  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 3
- **Question / gap:** Determine M(6), the maximum number of stable matchings of a stable marriage instance with 6 men and 6 women (exact values known: M(1..5) = 1, 2, 3, 10, 16; M(5) = 16 found in 2022 with a MiniZinc model). The composition/Latin constructions give M(6) >= 48 (OEIS A357271 / A351413 lower-bound sequences).
- **Strongest known result:** M(n) exact for n <= 5 (M(5) = 16, Eilers 2022, MiniZinc). M(6) >= 48 (composition / Latin constructions listed in OEIS). Asymptotically c^n bounds (Karlin-Oveis Gharan-Weber; 3.55^n, arXiv 2011.00915).
- **Why maybe unresolved:** The raw search space for n = 6 is (6!)^12 ~ 2e34 profiles; the n = 5 CP computation was already substantial (reduced-instance counting). No publication of M(6) found; Eilers' paper is listed as 'in preparation'.
- **Minimal publishable improvement:** (a) An explicit 6x6 instance with more than 48 stable matchings (verification: enumerate 720 matchings); or (b) an exact M(6) via a rotation-poset-based search: the number of stable matchings equals the number of closed sets of the rotation poset, so one can search over realizable rotation structures instead of profiles; or (c) better lower bounds for n = 7..10 by local search (beating 71, 268, 330, 1000).
- **Public data / benchmarks:** OEIS A357269/A357271/A368419 data (order-5 extremal instance counts).
- **Independent verification:** Lower bounds: yes, trivially (count stable matchings of an explicit instance). Exact M(6): only by re-running an exhaustive search (not cheap) unless a certificate-producing method (e.g. proof-logging CP/SAT) is used.
- **Tools:** CP-SAT / MiniZinc / SAT with symmetry breaking; rotation-poset enumeration; local search for lower bounds  |  **Compute:** lower-bound search: hours; exact M(6): unknown, plausibly weeks-months on 4 CPUs without a new reduction
- **Saturation:** low-medium (classical Knuth problem, few computational papers)  |  **Competition 2024–26:** low: D. Eilers (independent researcher) reported n = 5 in 2022; no 2024-2026 publication found
- **Likely publication type:** OEIS extension + short note (Discrete Math / J. Integer Sequences / arXiv) if (a) or (c); a stronger paper if (b)
- **Reasons to reject quickly:** Exact M(6) likely infeasible on 4 CPUs without a clever reduction; lower-bound-only improvements are minor unless they beat structured constructions noticeably.
- **Sources:**
  - OEIS (entry by D. Eilers et al.) (2022). *A357269: Maximum number of stable matchings in the stable marriage problem of order n*. On-Line Encyclopedia of Integer Sequences. OEIS A357269 — <https://oeis.org/A357269> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: exact values 1,2,3,10,16; a(5) = 16 found by Eilers with MiniZinc (added 21 Sep 2022); 176,130 reduced order-5 instances attain 16
  - OEIS search results (A357271, A351413, A069156, A368419) (2023). *OEIS search 'stable marriage maximum number'*. On-Line Encyclopedia of Integer Sequences. OEIS A357271; A351413 — <https://oeis.org/search?q=stable+marriage+maximum+number&fmt=short> — accessed 2026-09-27; inspection `metadata`; peer reviewed: False. Relevance: lower-bound sequence via composition 1, 2, 3, 10, 16, 48, 71, 268, 330, 1000, 1231, 6472; Latin-SMP maxima 1, 2, 3, 10, 9, 48, 61
  - M. Borodin, E. Chen, A. Duncan, B. Litchev, J. Liu, V. Moroz, M. Qian, R. Raghavan, G. Rastogi, M. Voigt, T. Khovanova (2022). *Sequences of the Stable Matching Problem*. arXiv 2201.00645; Journal of Integer Sequences vol. 27 (2024). arXiv:2201.00645 — <https://arxiv.org/pdf/2201.00645> — accessed 2026-09-27; inspection `full_text`; peer reviewed: True. Relevance: background; Latin profiles give lower bounds (A069124: 1, 2, 3, 10, 12, 32, 42, 268, ...)
  - E. G. Thurber (2002). *Concerning the maximum number of stable matchings in the stable marriage problem*. Discrete Mathematics 248:195-219. 10.1016/S0012-365X(01)00194-7 — <https://www.sciencedirect.com/science/article/pii/S0012365X01001947> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: classical lower-bound constructions
- **Verbatim quotes:**
  - "Maximum number of stable matchings in the stable marriage problem of order n." (OEIS A357269 NAME; DATA 1, 2, 3, 10, 16)
  - "a(5)=16 was found by Eilers using a MiniZinc constraint satisfaction model." (OEIS A357269 comment, as returned by WebFetch)
  - "This sequence counts the number of stable matchings for Latin proﬁles, thus providing a lower bound in the maximum number of stable matchings for any proﬁle for a given n." (Borodin et al., arXiv:2201.00645, Sec. 3.7)
- **Scout notes:** Pursue (a)+(c) first (cheap, fast, verifiable); (b) is the research-grade version. Check A357271's definition (composition lower bounds) and Eilers' preprint before starting.
- **Searches for this lead:**
  - WebSearch 'maximum number of stable matchings n=9 n=10 exact values small n stable marriage computer search OEIS' -> arXiv 2201.00645, OEIS A005154, Thurber 2002
  - WebFetch arXiv PDF 2201.00645 (binary; text extracted locally)
  - WebFetch OEIS search 'stable marriage maximum number' -> A357269, A357271, A351413, A368419
  - WebFetch oeis.org/A357269
  - WebSearch 'Eilers maximum number of stable matchings order 6 ...' -> no order-6 result found

### S4-06 — First-Fit and online colouring of interval graphs: R in [5, 8], small-omega exact values, and 2-count interval graphs [2.5, 4] via SAT / adversary game search

- **Field / subfield:** Online algorithms / Online graph colouring; First-Fit performance ratio; computer-assisted adversary constructions  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 3
- **Question / gap:** (i) Determine R = sup chi_FF(G)/omega(G) over interval graphs (known 5 <= R <= 8), or at least the exact values f(omega) = max chi_FF(G) over interval graphs with clique number omega for omega = 3, 4, 5 (finite search: any FF colouring using colour k has a witness with <= 2^(k-1) intervals). (ii) Close the online-colouring gaps for 2-count interval graphs (First-Fit <= 4; no online algorithm below 2.5 with unknown representation, below 2 with known representation) by computer-generated adversary strategies for small omega.
- **Strongest known result:** Interval graphs: 5 <= R <= 8 (KST 2016; upper 8 from refining Pemmaraju-Raman-Varadarajan's 10). Unit interval graphs: First-Fit uses exactly 2*omega - 1 in the worst case (search snippet). 2-count interval graphs: FF <= 4*omega-ish ratio 4; online lower bounds 2.5 / 2 (Curbelo 2024/2026).
- **Why maybe unresolved:** The lower-bound constructions for R are intricate hand-made recursive 'walls'; no computer search for small omega appears in the literature found, and the 2-count gaps were only stated in Dec 2024 / Apr 2026. Both are natural targets for SAT (exists an interval representation with omega <= w and an FF order reaching colour k) and for adversary game-tree search.
- **Minimal publishable improvement:** (a) Exact f(3), f(4) (and possibly f(5)) for First-Fit on interval graphs via SAT/CP over interval endpoints with a DRAT-certified upper bound; small-omega values that exceed 5*omega - O(1) would hint at R > 5; or (b) an improved online lower bound for 2-count interval graphs (e.g. > 2.5) given as an explicit adversary strategy tree.
- **Public data / benchmarks:** None; problem is mathematical.
- **Independent verification:** Lower bounds: yes, cheap (explicit interval family + FF order, or a finite adversary tree checked exhaustively). Upper bounds for fixed omega: DRAT/LRAT certificate of UNSAT (moderate).
- **Tools:** SAT (CaDiCaL/Kissat + DRAT-trim/cake_lpr), CP-SAT, Python; game-tree search with memoisation for adversary constructions  |  **Compute:** f(3), f(4): minutes-hours (witnesses up to 2^(k-1) intervals, k ~ 10-15); f(5) and adversary trees: hours-days
- **Saturation:** low-medium (classic online-colouring question; few papers per decade)  |  **Competition 2024–26:** low: Curbelo (2024/2026) on 2-count variants; random-order FF paper (Aug 2026); no computational attack on R found
- **Likely publication type:** short paper (Order / Discrete Applied Math / WAOA) with SAT certificates
- **Reasons to reject quickly:** Small-omega exact values may already appear in D. A. Smith's thesis or older literature (not checked); SAT witnesses of size 2^(k-1) may blow up before revealing anything about R.
- **Sources:**
  - H. A. Kierstead, D. A. Smith, W. T. Trotter (2016). *First-fit coloring on interval graphs has performance ratio at least 5*. European Journal of Combinatorics 51:236-254 (arXiv 1506.00192). arXiv:1506.00192; 10.1016/j.ejc.2015.05.015 (DOI UNVERIFIED_FROM_MEMORY) — <https://arxiv.org/abs/1506.00192> — accessed 2026-09-27; inspection `full_text`; peer reviewed: True. Relevance: current bounds 5 <= R <= 8; hand-made wall/cap constructions; no computer search
  - I. R. Curbelo (2024). *Online coloring of short interval graphs and two-count interval graphs*. arXiv preprint 2412.17193 (v2 30 Apr 2026). arXiv:2412.17193 — <https://arxiv.org/abs/2412.17193> — accessed 2026-09-27; inspection `abstract`; peer reviewed: False. Relevance: 2-count interval graphs: First-Fit ratio <= 4, online lower bounds 2.5 (unknown representation) / 2 (known); sigma-interval graphs: 3 - eps lower bound
  - (search result) (2026). *FirstFit online coloring in the random order model*. arXiv preprint 2608.29603. arXiv:2608.29603 — <https://arxiv.org/pdf/2608.29603> — accessed 2026-09-27; inspection `snippet`; peer reviewed: False. Relevance: shows ongoing 2026 interest in First-Fit colouring (random-order variant); not opened
- **Verbatim quotes:**
  - "The exact value of R := sup_G [χ_FF(G) / ω(G)] over interval graphs G is unknown. Pemmaraju, Raman, and Varadarajan (2004) proved R <= 10, and this can be improved to 8. Witsenhausen (1976) and Chrobak and Ślusarek (1988) showed R >= 4, and Ślusarek (1993) improved this to 4.45. We prove R >= 5." (Kierstead-Smith-Trotter, arXiv:1506.00192 abstract)
  - "For 2-count interval graphs, we show that the greedy algorithm First-Fit has competitive ratio at most 4, that there is no online algorithm with competitive ratio less than 2.5 when the interval representation is unknown, and that there is no online algorithm with competitive ratio less than 2 when the interval representation is known." (Curbelo, arXiv:2412.17193 abstract)
- **Scout notes:** Start with (a): encode 'interval graph with clique number <= w on N intervals (endpoint order variables) and an FF order where some interval gets colour k' as SAT; exploit that FF witness structures are trees of depth k. Check Smith's PhD thesis (Georgia Tech, ~2010) for small-omega tables before starting.
- **Searches for this lead:**
  - WebSearch 'First-Fit coloring interval graphs performance ratio between 5 and 8 open problem improved bound' -> KST 2016; no later improvement in snippets
  - WebFetch arxiv abs 1506.00192; WebFetch arxiv html 1506.00192 (no computer search; R unknown)
  - WebSearch 'first-fit interval graphs clique size small exact maximum number of colors ...' -> Curbelo 2412.17193; FirstFit random order 2608.29603; nothing on small-omega exact values
  - WebFetch arxiv abs 2412.17193

