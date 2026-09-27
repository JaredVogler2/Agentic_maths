# Scout report: SCHEDULING AND SEQUENCING (Tier A, IE/OR)

- **Scout lane:** S1 (scheduling & sequencing)
- **Started:** 2026-09-27 (UTC), literature-scout subagent of the publication-scout session
- **Mandate:** find publishable, verifiable open questions / gaps / open benchmark instances / possibly wrong claims in
  deterministic, online, stochastic scheduling, shop scheduling, RCPSP, assembly-line balancing, lot sizing, setups,
  approximation gaps and polynomial special cases.
- **Excluded (covered elsewhere):** dense open-shop schedules conjecture (Chen–Strusevich), online bin stretching lower
  bounds, cutting-stock MIRUP conjecture; anything already in our repositories (covering systems/IRDCS, graph labelling,
  Diophantine tuples, Gog–Magog, Earth–Moon, BPSW).
- **Inspection levels:** `full_text` (opened and read the relevant part), `abstract` (opened abstract page),
  `metadata` (bibliographic record only), `snippet` (search-result snippet only). `UNVERIFIED_FROM_MEMORY` = not a source.
- **Machine-readable twin:** `scout_scheduling.jsonl` (one JSON object per lead).

Status labels used: `LEAD`, `OPENNESS_UNCONFIRMED` only. No claim of SOLVED/NEW/FIRST/OPTIMAL/BEST/RECORD is made here.

---

## Leads

(appended incrementally below as each lead is researched)

### S1-01 — Tight worst-case ratio of LPT on uniformly related machines (Q||Cmax): general-m gap [1.54, 1.5773] and m >= 6

- **Subfield:** Approximation-ratio gaps; parallel (uniform) machine makespan  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 3
- **Question / gap:** What is the exact worst-case ratio of the LPT list rule for Q||Cmax? For general m it lies between Kovacs' lower-bound instance (>1.54) and 1+sqrt(3)/3 ~ 1.5773; the tight value for each fixed m is known only for m <= 5 (Mitsunobu-Suda-Suppakitpaisarn) and, per its abstract, some ratios up to m = 7 were derived by mathematical programming (Savant Aira-Scatamacchia-Della Croce, IJOC 2026).
- **Strongest known result:** General m: LPT ratio in [>1.54 (Kovacs 2010 instance), 1+sqrt(3)/3 ~ 1.5773 (Kovacs 2010)]. Fixed m: tight for m = 2 (classical), m = 3,4,5 (Mitsunobu et al. ~1.38/1.43/1.46, equal to the Gonzalez-Ibarra-Sahni lower bound); MP-derived ratios for up to 7 machines for several LPT-type algorithms (IJOC 2026; exact coverage not yet checked).
- **Why maybe unresolved:** The general-m gap has stood since 2010 (the 24 OpenAlex citing works include no later improvement of the general bound; the two small-m papers leave general m open). Bad instances for large m need many machines and speeds, which makes pure analysis hard but suits computer search over structured instance families.
- **Minimal publishable improvement:** (a) An explicit rational instance (speeds, job sizes) with LPT/OPT > 1.54... beyond Kovacs' instance, certified exactly (any tie-breaking); or (b) tight LPT ratios for m = 6..8 if not already in the IJOC 2026 paper, via an MP/MILP worst-case model plus an exact rational certificate.
- **Public data / benchmarks:** None needed (instances are constructed). IJOC 2026 supplement code on GitHub (INFORMSJoC/2025.1129) could be reused as a baseline.
- **Independent verification:** Yes, trivially for lower bounds: LPT schedule and an exhibited schedule (upper bound on OPT) computed in exact rational arithmetic; worst-case tie-breaking must be handled explicitly. Tight upper bounds for fixed m need an LP/MILP optimality certificate (dual) or a proof.
- **Tools:** Python (fractions), MILP/NLP solver (HiGHS/SCIP; the worst-case instance search is a bilevel/nonconvex model), local search over instance structure  |  **Compute:** hours to days on 4 CPUs for structured searches with m <= 20
- **Saturation:** medium (classical question, few recent papers)  |  **Competition 2024–26:** moderate: Della Croce group (IJOC 2026) is actively doing MP-based worst-case analysis of Qm||Cmax; Mitsunobu et al. 2022-24
- **Likely publication type:** short note (IPL / ORL / J. Scheduling) with a certified lower-bound instance or tight small-m values
- **Reasons to reject quickly:** If the IJOC 2026 paper already gives tight LPT ratios up to m = 7 and a general-m search, the remaining novelty shrinks to the general gap; the general upper bound needs a proof, not computation.
- **Sources:**
  - A. Kovacs (2010). *New Approximation Bounds for LPT Scheduling*. Algorithmica 57(2):413-433. 10.1007/s00453-008-9224-9 — <https://link.springer.com/article/10.1007/s00453-008-9224-9> — accessed 2026-09-27; inspection `metadata`; peer reviewed: True. Relevance: source of the current general-m bounds (lower-bound instance > 1.54, upper bound 1+sqrt(3)/3); full text not opened (Springer paywall redirect)
  - T. Mitsunobu, R. Suda, V. Suppakitpaisarn (2024). *Worst-case analysis of LPT scheduling on a small number of non-identical processors*. Information Processing Letters (arXiv v1 March 2022). arXiv:2203.02724; 10.1016/j.ipl.2023.106424 — <https://arxiv.org/abs/2203.02724> — accessed 2026-09-27; inspection `full_text`; peer reviewed: True. Relevance: tight LPT ratios for m = 3,4,5 (~1.38, 1.43, 1.46); states that m >= 6 needs a much harder analysis; restates Kovacs' general bounds
  - L. Savant Aira, R. Scatamacchia, F. Della Croce (2026). *Tight Low-Complexity Approximation for the Qm||Cmax Problem via Mathematical Programming Modeling*. INFORMS Journal on Computing. 10.1287/ijoc.2025.1129 — <https://doi.org/10.1287/ijoc.2025.1129> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: competitor: MP-based worst-case analysis of LPT-like algorithms for up to 7 machines; code on IJOC GitHub (INFORMSJoC/2025.1129). Must be read in full before any work to see which m and which algorithms are already tight.
- **Verbatim quotes:**
  - "While the tight approximation ratio is known for the case when all processors are identical, the ratio is not yet known when the processors have different speeds. In this work, we give a tight approximation ratio for the case when the number of processors is 3,4, and 5." (Mitsunobu et al., arXiv:2203.02724, abstract)
  - "Later, Kovács [13] gave an instance where the worst-case approximation ratio of LPT is greater than 1.54 and less than 1 + √3/3 ≈1.577." (Mitsunobu et al., Sec. 1.1)
  - "It is very clear that the analysis for m + 3 tasks, which would need for having the tight ratio for m ≥6, would be much more complicated than both of the analyses." (Mitsunobu et al., conclusion)
  - "We evaluate the worst case performance of several algorithms using mathematical programming formulations and derive both existing and new approximation ratios for the problem with up to seven machines." (Savant Aira et al., IJOC 2026, abstract)
- **Scout notes:** Verification-cheap, discovery-hard; the natural attack is a structured MILP/local search for bad LPT instances with m in 6..20. First action: read the IJOC 2026 paper and its GitHub code to avoid collision.
- **Searches for this lead:**
  - WebSearch 'LPT uniform machines Q||Cmax tight approximation ratio 1.5773 lower bound 1.5419 open' -> Kovacs 2010 Algorithmica, Kovacs 2009 JDA
  - OpenAlex cited-by for 10.1007/s00453-008-9224-9 (24 works) -> IJOC 2026 Savant Aira et al.; IPL Mitsunobu et al.
  - Semantic Scholar API abstracts for both
  - arXiv 2203.02724 PDF (full text)

### S1-02 — Deterministic online makespan on m = 4..7 identical machines (online-list P||Cmax): small-m competitive-ratio gaps

- **Subfield:** Online scheduling; computer-assisted adversary lower bounds  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 4
- **Question / gap:** Determine (or narrow) the optimal deterministic competitive ratio rho*(m) of online-list makespan minimization on m identical machines for small m. Stated bounds: rho*(4) in [1.7321 (sqrt 3), 1.7333]; rho*(5) in [1.746, 1.770]; rho*(6) in [1.773, 1.8]; m -> infinity in [1.88, 1.9201].
- **Strongest known result:** m = 4: LB 1.7321 (Rudin-Chandrasekaran 2003; asymptotic version Braun-Chung-Graham 2025), UB 1.7333 (Chen-van Vliet-Woeginger 1994). m = 5: [1.746, 1.770]; m = 6: [1.773, 1.8] (as tabulated by Megow-Wiese 2013). General: [1.88, 1.9201]. Exact values known only for m <= 3 (2 - 1/m).
- **Why maybe unresolved:** The m = 5, 6 values quoted in 2013 have (per two follow-up searches) no later improvement; the 2025 J. Scheduling paper still treats m = 4 as open. Lower bounds for these are adversary game trees whose size grows fast, which is exactly where modern search (alpha-beta with LP/MIP pruning, SAT, parallel search as in bin-stretching work) could beat 2000-era computations.
- **Minimal publishable improvement:** A certified improved lower bound for m = 5 or m = 6 (or first nontrivial lower bounds for m = 7..10 above the known general curve), delivered as an explicit adversary tree with exact rational job sizes, checked by an independent verifier.
- **Public data / benchmarks:** None; problem is fully specified mathematically.
- **Independent verification:** Yes: an adversary strategy tree (finite, rational) can be checked exhaustively: for every algorithm branch, verify ALG/OPT >= c using exact OPT of small job multisets (tiny P||Cmax instances).
- **Tools:** C/Rust game-tree search with memoisation and symmetry reduction; exact OPT via DP/ILP for small multisets; Python verifier with fractions  |  **Compute:** days on 4 CPUs for m = 5; state-space explosion likely beyond m = 6
- **Saturation:** medium-high overall (classical problem) but low for the specific small-m values  |  **Competition 2024–26:** low-moderate: Braun-Chung-Graham 2025 (m = 4, analytic); bin-stretching groups (Boehm-Simon; Lhomme-Romane-Catusse-Brauner) have the right tools and could pivot
- **Likely publication type:** J. Scheduling / ORL / Discrete Applied Math note with computer-assisted proof
- **Reasons to reject quickly:** Lower bounds may need continuous job sizes and very deep trees (Rudin's sqrt 3 bound for m = 4 uses an analytic limit); an m = 4 improvement would need to beat 1.7321 inside a gap of 0.0012, likely hard; the upper-bound side requires a new algorithm plus proof.
- **Sources:**
  - Z. Huang, N. Kang, Z. G. Tang, X. Wu, Y. Zhang (2018). *Online Makespan Minimization: The Power of Restart*. arXiv (APPROX 2018). arXiv:1806.02207 — <https://arxiv.org/abs/1806.02207> — accessed 2026-09-27; inspection `full_text`; peer reviewed: True. Relevance: states the m = 4 and m -> infinity bounds with attributions
  - N. Megow, A. Wiese (2013). *Competitive-Ratio Approximation Schemes for Minimizing the Makespan in the Online-List Model*. arXiv (later part of Guenther/Maurer/Megow/Wiese line, TALG 2017). arXiv:1303.1912 — <https://arxiv.org/abs/1303.1912> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: table of small-m bounds (m = 4, 5, 6); proves the optimal ratio is computable to any accuracy but notes the scheme is computationally impractical
  - O. Braun, F. Chung, R. L. Graham (2025). *Lower bounds for online scheduling on four processors*. Journal of Scheduling. 10.1007/s10951-025-00843-2 — <https://link.springer.com/article/10.1007/s10951-025-00843-2> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: 2025 activity on m = 4 (asymptotic sqrt 3 lower bound); shows the small-m question is still considered open
  - D. Dwibedy, R. Mohanty (2020). *Online Scheduling with Makespan Minimization: State of the Art Results, Research Challenges and Open Problems*. arXiv (SIGACT News 53(2), 2022 version). arXiv:2001.04698 — <https://arxiv.org/abs/2001.04698> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: survey tables; also lists randomized small-m bounds (Seiden UB 1.55665 for m = 3 vs Tichy LB 1.425/1.421) and related-machine small-m lower bounds (Jez et al.)
- **Verbatim quotes:**
  - "For m = 4, the best upper bound is 1.7333 Chen et al. [1994a], while the best lower bound stands at 1.7321 RudinIII and Chandrasekaran [2003]. For m that tends to infinity, the best upper bound is 1.9201 Fleischer and Wahl [2000], while the best lower bound is 1.880 RudinIII [2001]." (Huang et al., arXiv:1806.02207, Sec. 1)
  - "The currently best known bounds on the optimal competitive ratio ρ∗(m) for some particular values of m are ρ∗(4) ∈[1.732, 1.733], ρ∗(5) ∈[1.770, 1.746], ρ∗(6) ∈[1.8, 1.773], . . . , ρ∗∈[1.88, 1.9201]." (Megow-Wiese, arXiv:1303.1912; note intervals for m = 5, 6 printed upper-first)
  - "In particular, our theory proves that a computer may execute the algorithm to compute the desired bounds. However, the drawback of our presented construction is its computational complexity." (Megow-Wiese, conclusion)
  - "We prove that any online algorithm exhibits a makespan of at least √3 times that of an optimal offline schedule, minus an additional constant of 2−√3, thus yielding an asymptotic competitive ratio of √3." (Braun-Chung-Graham 2025, abstract via Crossref)
- **Scout notes:** Excluded neighbour (online bin stretching) is a different game; this lead is the classical online-list makespan game. Attribution of the m = 5, 6 bounds to Gormley-Reingold-Torng-Westbrook (SODA 2000, computer-generated adversaries) and Chen-van Vliet-Woeginger (1994) is UNVERIFIED_FROM_MEMORY and must be checked. Randomized small-m version (m = 3: LB ~1.42 vs UB 1.55665) is a secondary option (Yao principle + LP over finite adversaries).
- **Searches for this lead:**
  - WebSearch 'online makespan scheduling identical machines small number of machines m=4 lower bound sqrt3 1.7333 computer-assisted' -> Braun-Chung-Graham 2025 J Sched; Rudin-Chandrasekaran SICOMP 2003
  - WebSearch '"Lower bounds for online scheduling on four processors" arXiv' -> abstract only (Springer auth wall)
  - Crossref/OpenAlex/Semantic Scholar API for 10.1007/s10951-025-00843-2 (abstract; OA PDF blocked by auth redirect)
  - arXiv 1806.02207 PDF full text
  - WebSearch small-m table -> arXiv 1303.1912 PDF full text; SIGACT review arXiv 2001.04698 PDF
  - WebSearch 'online makespan scheduling five machines OR six machines ... 2023-2025' -> no newer small-m improvement found

### S3-02 — Exact integrality gap of the 2-edge-connected subgraph LP (2EC) for n = 11..13+ using the 2026 public subtour extreme-point lists

- **Subfield:** Integrality gaps (network design LPs: 2ECSS, subtour polytope)  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 4
- **Question / gap:** Determine alpha^{2EC}_n = max ratio opt(2EC)/opt(2EC-LP) over metric costs on K_n exactly for n = 11, 12, 13 (and the half-integral restriction for n up to 16-18). Alexander–Boyd–Elliott-Magwood (ABEM) found it exactly only for n <= 10 (value 7/6 at n = 9, 10) and for 11 <= n <= 14 only over half-integer extreme points, using extreme-point lists now known to be incomplete for n = 11, 12. Conjecture 6 of ABEM: alpha^{2EC} = 6/5.
- **Strongest known result:** 6/5 <= alpha^{2EC} <= 3/2 (asymptotic families reach 6/5: Carr–Ravi; ABEM family (6k+1)/(5k+1)). Exact alpha^{2EC}_n known for n <= 10 only (max 7/6 at n = 9, 10); half-integer-restricted values 7/6 for n = 11..14; ABEM note the ratio exceeds 7/6 at n = 16 (13/11 from their family).
- **Why maybe unresolved:** Exact computation for n >= 11 was blocked by the lack of complete extreme-point lists of the subtour polytope; those lists (4,973 / 68,342 / 1,050,837 points for n = 11 / 12 / 13 per the WebFetch reading of Table 4) became public only in 2026, and Cook–Hougardy–Petrich treat only TSP.
- **Minimal publishable improvement:** Exact alpha^{2EC}_n for n = 11, 12 (and 13 if compute allows) with per-instance rational certificates, plus half-integral values to n = 16-18; a check whether the ABEM half-integer table (n = 11..14) changes with the completed lists. Short journal note (ORL / Discrete Optimization / Math Prog Computation).
- **Public data / benchmarks:** bonndata extreme-point lists (doi:10.60507/FK2/JK95PC); ABEM tables for n <= 14 as a reproduction baseline.
- **Independent verification:** Yes: for each gap-attaining extreme point x*, publish the rational cost vector c (with c.x* = 1) and certify opt(2EC, c) by an exact ILP (small n) or combinatorial enumeration; the maximization over all x* is re-runnable from the public lists.
- **Tools:** Python, HiGHS/SCIP (exact mode for final certificates), networkx, python-flint/fractions for rational checks  |  **Compute:** n = 11, 12: hours (5k and 68k LPs with cutting planes whose separation is a small min-cost 2EC ILP); n = 13: days on 4 CPUs (about 1.05M LPs); n >= 14 general: likely infeasible (17.7M points) unless symmetry/pruning works.
- **Saturation:** Low for 2EC small-n gaps (ABEM 2006, Boyd–Legault 2017); TSP side is saturated.  |  **Competition 2024–26:** Medium: the Bonn group (Cook, Hougardy, Petrich) owns the data and could extend to 2EC; the IDSIA group (Mastrolilli, Vercesi) works on small-n gaps for other problems.
- **Likely publication type:** Short computational note (ORL, Discrete Optimization, INFORMS J. Computing short paper) with public certificates.
- **Reasons to reject quickly:** Result may simply confirm 7/6 or 6/5 patterns (still publishable as exact values, but modest). Need to confirm that ABEM's reformulation (max over SEP extreme points) is valid for 2EC with metric costs (parsimonious property) before building on it.
- **Sources:**
  - A. Alexander, S. Boyd, P. Elliott-Magwood (2006). *On the Integrality Gap of the 2-Edge Connected Subgraph Problem*. Technical report / manuscript, University of Ottawa (PDF on S. Boyd's web page). none (web PDF) — <https://www.site.uottawa.ca/~sylvia/publications/AlexanderBoydElliottmagwood2EC.pdf> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: Baseline: exact alpha^{2EC}_n for n <= 10; half-integer-only values 7/6 for n = 11..14; states Conjecture 6 (6/5).
  - W. Cook, S. Hougardy, M. Petrich (2026). *Extending Exact Integrality Gap Computations for the Metric TSP*. arXiv (submitted 13 Mar 2026, revised 8 Sep 2026). arXiv:2603.12995; data doi:10.60507/FK2/JK95PC — <https://arxiv.org/abs/2603.12995> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: Complete lists of subtour-polytope extreme points for n <= 16 (half-integral n <= 18) on bonndata; finds the Boyd–Elliott-Magwood lists incomplete for n = 11, 12; treats only TSP.
  - S. Boyd, P. Legault (2017). *Toward a 6/5 Bound for the Minimum Cost 2-Edge Connected Spanning Subgraph*. SIAM J. Discrete Math. (arXiv:1512.08070). arXiv:1512.08070 — <https://arxiv.org/abs/1512.08070> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: Search snippet: conjecture alpha_2EC = 6/5, known 6/5 <= alpha_2EC <= 3/2; proves 6/5 for a half-integer family J.
- **Verbatim quotes:**
  - ABEM abstract: "we were able to overcome such difficulties and obtain the exact integrality gap for all values of n up to 10, and a tight lower bound for this gap for 11 ≤ n ≤ 14."
  - ABEM: "Currently no example for which the integrality gap ratio is larger than 6/5 is known."
  - ABEM: "Conjecture 6 The integrality gap α2EC for 2ECLP is 6/5."
  - ABEM Table 2 (half-integer extreme points): n = 11, 12, 13, 14 all give α2EC_n = 7/6; "we know it grows higher than 7/6 for n = 16, since for k = 2 for the family of cost functions shown in Figure 1, we have n = 16, and opt(2EC)/opt(SEP) has value 13/11 > 7/6."
  - Cook–Hougardy–Petrich: "for n=11 and n=12, the published lists of extreme points of the subtour polytope are incomplete: one extreme point is missing for n=11 and twenty-two extreme points are missing for n=12."
  - Cook–Hougardy–Petrich: "We extend the enumeration of the extreme points of the subtour polytope to instances with up to n=16 vertices in the general case. Restricted to half-integral extreme points, we extend the enumeration to n=18."

### S3-03 — 1,2-TSP subtour-LP 10/9 conjecture: re-verify n <= 12 with complete extreme-point lists and extend to n = 13..16

- **Subfield:** Integrality gaps (TSP special cases)  |  **Status:** `LEAD`  |  **Confidence open:** medium  |  **Promise (1–5):** 3
- **Question / gap:** Qian–Schalekamp–Williamson–van Zuylen conjecture that the subtour-LP integrality gap for TSP with all costs in {1,2} is 10/9, and verified it computationally for n <= 12. Is the verification complete given that the then-available extreme-point lists were incomplete at n = 11, 12 (Cook–Hougardy–Petrich 2026), and does the 10/9 bound hold for n = 13..16?
- **Strongest known result:** Gap <= 10/9 verified computationally for n <= 12 (Qian et al.); general upper bound 5/4 (Qian et al.), with further structured bounds by Mnich–Mömke; conjecture 10/9 open as far as the 2025–2026 searches show.
- **Why maybe unresolved:** The conjecture needs a structural proof; the only computational evidence stops at n = 12 and was obtained before complete n = 11, 12 extreme-point lists existed.
- **Minimal publishable improvement:** Certified verification that the 1,2-TSP gap is <= 10/9 for all n <= 14 (or 16), with the list of extreme points attaining 10/9, plus a note on whether the missing n = 11, 12 extreme points change anything; alternatively a counterexample (would be a major result).
- **Public data / benchmarks:** bonndata extreme-point lists (doi:10.60507/FK2/JK95PC).
- **Independent verification:** Yes: per extreme point x*, the worst 1,2-cost function is a finite combinatorial object; certificates are (x*, set of 1-edges, optimal tour cost) checkable by exact TSP on <= 16 nodes.
- **Tools:** Python, OR-Tools CP-SAT or SCIP for the per-point worst-cost MIP, Concorde-free exact TSP DP for n <= 16  |  **Compute:** n = 13: about 1.05M extreme points x one small MIP each (days on 4 CPUs); n = 14: 17.7M points (weeks, needs pruning, e.g. only points whose support structure could beat 10/9).
- **Saturation:** Low-moderate (a handful of papers 2011–2018).  |  **Competition 2024–26:** Low-medium: nobody visible working on 1,2-TSP small-n since 2018, but the Bonn data owners could do it quickly.
- **Likely publication type:** Short note (ORL / Discrete Applied Math) bundled with S3-02 as 'further consequences of complete subtour extreme-point lists'.
- **Reasons to reject quickly:** If the per-point worst-case MIP is expensive, n = 14 is out of reach; likely outcome is confirmation (moderate value).
- **Sources:**
  - J. Qian, F. Schalekamp, D. P. Williamson, A. van Zuylen (2015). *On the integrality gap of the subtour LP for the 1,2-TSP*. Mathematical Programming (arXiv 2011, revised 2014; LATIN 2012). arXiv:1107.1630; doi:10.1007/s10107-014-0835-4 — <https://arxiv.org/abs/1107.1630> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: States the 10/9 conjecture and the computational verification for at most 12 cities.
  - M. Mnich, T. Mömke (2018). *Improved integrality gap upper bounds for traveling salesperson problems with distances one and two*. European J. Operational Research (arXiv:1312.2502). arXiv:1312.2502 — <https://arxiv.org/abs/1312.2502> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: Later upper bounds (snippet: 5/4 with one additional cutting plane, 7/6 half-integral, 10/9 subcubic support).
  - W. Cook, S. Hougardy, M. Petrich (2026). *Extending Exact Integrality Gap Computations for the Metric TSP*. arXiv. arXiv:2603.12995; data doi:10.60507/FK2/JK95PC — <https://arxiv.org/abs/2603.12995> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: Complete extreme-point lists (n <= 16) that make the extension possible; reports the older lists missed 1 point (n = 11) and 22 points (n = 12).
- **Verbatim quotes:**
  - Qian et al. abstract: "We conjecture that when all edge costs $c_{ij}\in \{1,2\}$, the integrality gap is $10/9$."
  - Qian et al. abstract: "When we do not make any assumptions on the structure of the optimal subtour LP solution, we can show that integrality gap is at most $5/4$"
  - Qian et al. abstract: "We show computationally that the integrality gap is at most $10/9$ for all instances with at most 12 cities."
  - Cook–Hougardy–Petrich: "for n=11 and n=12, the published lists of extreme points of the subtour polytope are incomplete: one extreme point is missing for n=11 and twenty-two extreme points are missing for n=12."

