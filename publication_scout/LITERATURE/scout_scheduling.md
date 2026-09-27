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

### S1-03 — PSPLIB single-mode RCPSP J60/J90/J120 open instances (lower-bound race) - CROWDED, negative triage

- **Subfield:** Resource-constrained project scheduling (RCPSP); benchmark closure  |  **Status:** `LEAD`  |  **Confidence open:** high  |  **Promise (1–5):** 2
- **Question / gap:** Close (prove optimal) any of the PSPLIB instances still without a proven optimum: per the 2025 OptalCP/FDS paper, 37 (J60), 66 (J90) and 290 (J120) instances were open at the time of their study; they closed 3 J120 instances.
- **Strongest known result:** Open counts (Heinz-Vilim-Hanzalek 2025, Table 4 'Total' row for open instances): J60 37, J90 66, J120 290; their enhanced FDS closed 3 J120 instances and improved many lower bounds; seven further lower bounds were reported by another group [their ref 56].
- **Why maybe unresolved:** Instances are genuinely hard; but the remaining ones are exactly those that CP Optimizer, OptalCP, LCG (Chuffed), CP-SAT and MIP groups have all failed on.
- **Minimal publishable improvement:** Certified closure of several J60/J90 instances (optimal schedule + independently checkable infeasibility proof of makespan-1, e.g., DRAT/VeriPB proof from a SAT/pseudo-Boolean encoding).
- **Public data / benchmarks:** PSPLIB (om-db.wi.tum.de/psplib) instance files and best-known tables
- **Independent verification:** Upper bounds: yes (schedule check). Lower bounds: only with proof logging (VeriPB/DRAT) or by independent re-solve; CP solvers do not emit certificates by default.
- **Tools:** CP-SAT, OptalCP (commercial), Chuffed/LCG, SAT solver with DRAT/VeriPB proof logging  |  **Compute:** CPU-weeks per hard J120 instance; J60 remainder likely similar
- **Saturation:** high  |  **Competition 2024–26:** high: OptalCP/ScheduleOpt, IBM CP Optimizer, CP-SAT, metaheuristic groups (2025 hybrid heuristic, 2PGA)
- **Likely publication type:** only as a by-product (e.g., certified-proof methodology paper); closure alone is unlikely to be publishable now
- **Reasons to reject quickly:** Crowded benchmark race with a solver company; 4 CPUs is far below what others throw at it; low marginal publication value.
- **Sources:**
  - V. Heinz, P. Vilim, Z. Hanzalek (2025). *Reinforcement Learning for Search Tree Size Minimization in Constraint Programming: New Results on Scheduling Benchmarks*. arXiv (submitted to Computers & Industrial Engineering). arXiv:2508.20056 — <https://arxiv.org/abs/2508.20056> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: state of open PSPLIB/JSSP instances in 2025; OptalCP (ScheduleOpt, a solver company) improves 226 of 393 open RCPSP lower bounds in 900 s each
  - (PSPLIB hybrid heuristic authors; arXiv 2502.18330) (2025). *A hybrid heuristic algorithm for the resource-constrained project scheduling problem*. arXiv / SSRN 5178621. arXiv:2502.18330 — <https://arxiv.org/abs/2502.18330> — accessed 2026-09-27; inspection `snippet`; peer reviewed: unknown. Relevance: upper-bound side still moving in 2025 (new best-knowns for J90/J120)
  - P. J. Stuckey et al. (LCG group page) (2012). *rcpsp max (results page for RCPSP and RCPSP/max by lazy clause generation)*. web page, University of Melbourne. n/a — <https://people.eng.unimelb.edu.au/pstuckey/rcpsp/> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: historical LCG closures (2012) for PSPLIB and RCPSP/max; shows long-running race
- **Verbatim quotes:**
  - "Furthermore, using only a 900 s time limit per instance, the enhanced FDS improved the existing state-of-the-art lower bounds of 78 of 84 JSSP and 226 of 393 RCPSP standard open benchmark instances while also completely closing a few of them." (Heinz-Vilim-Hanzalek 2025, abstract)
  - "Note that Table 4 does not account for seven new lower bounds just recently reported in [56], which, however, required much longer runtimes to be obtained." (ibid., Sec. 6)
- **Scout notes:** Recorded as negative triage. A possibly publishable angle is proof-logged (VeriPB) closure of a few instances, which would be methodologically new for RCPSP, but it competes with the CP-proof-logging community (Gocht, Nordstrom, McCreesh et al.).
- **Searches for this lead:**
  - WebSearch 'PSPLIB J120 J90 J60 open instances closed optimality proven 2024 2025 ...' -> arXiv 2502.18330 hybrid heuristic; 2PGA arXiv 2506.21915
  - WebFetch people.eng.unimelb.edu.au/pstuckey/rcpsp/ (2012 results page)
  - WebSearch '"J120" "open instances" RCPSP ...' -> arXiv 2508.20056 (downloaded full text), Tesch 2020 cutting planes, sofdem.github.io/rcpsp

### S1-04 — Certified closure of the small-but-hard CV RCPSP dataset (Coelho-Vanhoucke 2020) and other OR&S datasets (RG30/RG300, sD, MMLIB)

- **Subfield:** RCPSP / multi-mode RCPSP; benchmark closure with certificates  |  **Status:** `OPENNESS_UNCONFIRMED`  |  **Confidence open:** medium  |  **Promise (1–5):** 3
- **Question / gap:** How many of the 623 CV instances (built to be 'impossible to solve' by 2020 branch-and-bound codes while being as small as possible) still lack a proven optimum, and can they be closed with CP-SAT/LCG/SAT plus proof logging? Same question for the other Ghent OR&S datasets (RG30, RG300, DC1/DC2, sD, MMLIB50/100/+) whose best-known tables are maintained via the 'SolutionsUpdate' tool.
- **Strongest known result:** CV instances were unsolved by 2020 B&B codes; since then SAT-based methods (Coelho-Vanhoucke 2026) and CP (OptalCP, CP-SAT) have been applied; the current open count was not found in accessible sources.
- **Why maybe unresolved:** The datasets are used mainly by the metaheuristic community (upper bounds); exact closure with certificates is rarely attempted outside the owners' group.
- **Minimal publishable improvement:** A table closing a substantial fraction of the remaining CV / RG300 / MMLIB instances, each with an optimal schedule and a machine-checkable optimality proof (VeriPB/DRAT from a SAT/PB model), plus a note on which instance features resist closure.
- **Public data / benchmarks:** Yes: Ghent OR&S datasets and best-known Excel files (projectmanagement.ugent.be/research/data); mmlib.eu
- **Independent verification:** Schedules: trivial. Optimality: yes if proof logging is used (VeriPB for PB/CP, DRAT for SAT) or via independent re-solves with different solvers.
- **Tools:** OR-Tools CP-SAT, a SAT solver with proof output (CaDiCaL/kissat + drat-trim), VeriPB, Python schedule checker  |  **Compute:** hours to days per batch on 4 CPUs for 30-activity CV instances; larger sets (RG300, MMLIB100) much harder
- **Saturation:** medium  |  **Competition 2024–26:** moderate: dataset owners (Coelho-Vanhoucke SAT 2026), OptalCP; low from others
- **Likely publication type:** Computers & OR / J. Scheduling short computational paper or data note
- **Reasons to reject quickly:** If the 2026 SAT paper already closed nearly all CV instances, the lead collapses to RG300/MMLIB where 4 CPUs may not suffice. Pure benchmark closure has modest publication value unless paired with certificates or a method.
- **Sources:**
  - J. Coelho, M. Vanhoucke (2020). *Going to the core of hard resource-constrained project scheduling instances*. Computers & Operations Research 121:104976. 10.1016/j.cor.2020.104976 — <https://doi.org/10.1016/j.cor.2020.104976> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: defines the CV set: small instances that current B&B cannot solve (623 instances per search snippets)
  - J. Coelho, M. Vanhoucke (2026). *Comparing and extending satisfiability solution methods for the resource-constrained project scheduling problem*. Computers & Operations Research 186:107308 (open access CC BY). 10.1016/j.cor.2025.107308 — <https://doi.org/10.1016/j.cor.2025.107308> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: dataset owners now attack their own sets with SAT (minimal forbidden sets vs covers); must be read to know how many CV instances remain open
  - OR&S research group (M. Vanhoucke), Ghent University (2026). *Research data: project scheduling datasets (RG30, RG300, DC1, DC2, MT, PSPLIB, CV, sD, ..., MMLIB50/100/+, MSLIB, ASLIB, MPLIB)*. web page. n/a — <https://www.projectmanagement.ugent.be/research/data> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: instance files + Excel of best-known solutions; SolutionsUpdate portal (http://solutionsupdate.ugent.be) returned HTTP 503 on 2026-09-27
  - M. Kolter, M. Grunow, R. Kolisch (2025). *On Branch-and-Price for Project Scheduling*. arXiv. arXiv:2501.04563 — <https://arxiv.org/abs/2501.04563> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: MMLIB50 lower-bound experiments (200 sampled instances); shows exact LBs for MRCPSP remain weak
- **Verbatim quotes:**
  - "The purpose of this study is to create insight and understanding into what makes an RCPSP instance hard, and propose a new dataset that consists of a small set of instances that are impossible to solve with the algorithms currently existing in the literature. These instances should be as small as possible in terms of number of activities and resources..." (Coelho-Vanhoucke 2020, abstract via Semantic Scholar)
  - "Download our 13 datasets... This folder contains an excel file with best known solutions." (OR&S data page, as rendered by WebFetch)
- **Scout notes:** First action: download the CV set and the best-known Excel, run CP-SAT with 1 h/instance to measure how many are still open for us, and read Coelho-Vanhoucke 2026 (CC BY) to avoid collision.
- **Searches for this lead:**
  - WebSearch 'MMLIB50 MMLIB100 MMLIB+ ... open instances closed 2023-2025' -> arXiv 2501.04563 (full text), Ann. OR 2025 IP for MRCPSP (s10479-025-06572-1, not opened), mmlib.eu mention
  - WebFetch projectmanagement.ugent.be/research/data (dataset list)
  - WebFetch solutionsupdate.ugent.be/introduction -> HTTP 503
  - WebSearch 'Coelho Vanhoucke CV dataset ... open' -> COR 2020 paper
  - Semantic Scholar abstract of 10.1016/j.cor.2020.104976; OpenAlex cited-by list (43 works)
  - WebSearch for the 2026 SAT paper abstract (snippet only; ScienceDirect 403 for WebFetch)
  - WebSearch '"623" instances CV dataset ...' -> no closure count found

### S1-05 — SALBP-1 / SALBP-2 open instances in the Otto et al. (2013) data set (n = 100..1000) - active race, moderate triage

- **Subfield:** Assembly-line balancing (SALBP-1, SALBP-2); benchmark closure  |  **Status:** `LEAD`  |  **Confidence open:** high  |  **Promise (1–5):** 2
- **Question / gap:** Prove optimality for the remaining open SALBP-1 instances (mainly Otto-1000, also the Kramer et al. 2017 n = 250/500/750 extensions) and SALBP-2 instances of the Otto sets (reported ~34% of very large SALBP-2 instances unsolved by the 2024 BBR).
- **Strongest known result:** SALBP-I Otto sets: PrecPack (2026) and BBR variants (BBR12, BBR14, I-BBR20 of Li et al. 2020, R-BBR23 of Alvarez-Miranda et al. 2023) solve nearly all n <= 100 and many n = 1000 instances; SALBP-2 very large instances ~66% solved (2024 BBR, snippet).
- **Why maybe unresolved:** Very large instances (1000 tasks) have tight but nonzero gaps; lower bounds are the bottleneck.
- **Minimal publishable improvement:** Closure of a batch of open SALBP-2 Otto instances (or SALBP-1 Otto-1000) with a new lower-bounding idea; pure closure without a method is unlikely to be publishable given PrecPack.
- **Public data / benchmarks:** Otto et al. 2013 sets (assembly-line-balancing.de), Kramer et al. 2017 extensions, PrecPack GitHub
- **Independent verification:** Solutions: trivial. Lower bounds: LP/column-generation dual bounds can be checked with exact arithmetic (PrecPack already uses fixed-point safe duals).
- **Tools:** C++ BBR/PrecPack, LP solver, CP-SAT  |  **Compute:** days to weeks for 1000-task instances
- **Saturation:** medium-high  |  **Competition 2024–26:** high relative to niche size: PrecPack group (Sept 2026), Alvarez-Miranda et al. 2023, Li et al., Letelier et al. 2022, 2025 ILS heuristic
- **Likely publication type:** C&OR / EJOR computational paper only if a new bounding method is included
- **Reasons to reject quickly:** Fresh open-source competitor (Sept 2026) with far more engineering; 4-CPU budget insufficient for 1000-task closures.
- **Sources:**
  - S. Wang, Z. R. You, R. Baldacci, B. Mo, H. Qin, L. Wei, Z. Xu (2026). *PrecPack: An Efficient Open-Source Exact Solver for Bin Packing with Generalized Precedence Constraints*. arXiv (submitted to INFORMS J. Computing). arXiv:2609.17368 — <https://arxiv.org/abs/2609.17368> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: Sept 2026 open-source exact solver covering SALBP-I, BPP-P, BPP-GP on the Otto sets; strongest current competitor; code MIT-licensed
  - (authors not verified) (2024). *A branch, bound and remember algorithm for maximizing the production rate in the simple assembly line balancing problem*. Computers & Operations Research (pii S0305054824000698). pii S0305054824000698 — <https://www.sciencedirect.com/science/article/pii/S0305054824000698> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: SALBP-2 on Otto sets; snippet: all small, 99.73% medium, 91.05% large and 65.9% very large instances solved (attribution in snippet ambiguous)
  - A. Otto, C. Otto, A. Scholl (data set); page by assembly-line-balancing.de (2013). *Benchmark Data Sets by Otto et al. (2013)*. web page. n/a — <https://assembly-line-balancing.de/salbp/benchmark-data-sets-2013/> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: data download; page gives no open-instance table
  - N. Boysen, P. Schulze, A. Scholl (2022). *Assembly line balancing: What happened in the last fifteen years?*. European Journal of Operational Research. 10.1016/j.ejor.2021.11.043 — <https://doi.org/10.1016/j.ejor.2021.11.043> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: survey with a research agenda (not read in full)
- **Verbatim quotes:**
  - "At n = 1000, it proves optimality for 319 instances with weights in {0,1} and 247 with weights in {0,1,2,3}, compared with 0 and 41 instances for CPLEX and 215 and 72 lower-..." (PrecPack arXiv:2609.17368, results on BPP-GP variants; text cut in extraction)
  - "For each size, the set contains 21 classes of 25 instances, resulting in 525 instances; we refer to these groups as Otto-20, Otto-50, and so on." (PrecPack, Sec. 4.1)
  - "Otto et al. (2013) defined a new challenging data set for SALBP-1 based on a full-factorial design of main problem parameters." (assembly-line-balancing.de data-set page)
- **Scout notes:** Recorded mostly as negative triage. The generalized-precedence variants (BPP-P, BPP-GP) look less saturated than SALBP-I itself, but PrecPack just targeted them.
- **Searches for this lead:**
  - WebSearch 'SALBP-1 Otto ... very large 1000 tasks instances open ...' -> assembly-line-balancing.de pages, Morrison et al. 2014 EJOR, 2023 COR complexity paper, 2025 ILS
  - WebFetch assembly-line-balancing.de/salbp/benchmark-data-sets-2013/ (no bounds table)
  - OpenAlex search for BB&R 2014 paper (no abstract) and Boysen et al. 2022 survey (abstract)
  - WebFetch assembly-line-balancing.de/salbp/ (no bounds)
  - WebSearch 'SALBP-1 very large instances Otto dataset remaining open ... 2022-2024' -> PrecPack arXiv 2609.17368 (full text downloaded), COR 2024 SALBP-2 BBR (snippet)

### S1-06 — Scheduling with testing (explorable uncertainty), single machine, sum of completion times: deterministic [1.8546, 2] / randomized [1.6257, 1.7453] gaps

- **Subfield:** Online / explorable-uncertainty scheduling; competitive-ratio gaps  |  **Status:** `LEAD`  |  **Confidence open:** high  |  **Promise (1–5):** 2
- **Question / gap:** Close or narrow the competitive-ratio gaps for 1|testing, t_j = 1|sum C_j in the adversarial model (deterministic: LB 1.8546, UB 2; randomized: LB 1.6257, UB 1.7453), and for arbitrary testing times (deterministic UB 2.3166, randomized UB 2.1523, no better lower bounds listed).
- **Strongest known result:** Uniform testing times (t_j = 1): deterministic 1.8546 <= rho <= 2; randomized 1.6257 <= rho <= 1.7453 (Duerr et al.). Arbitrary testing times: deterministic UB 2.3166, randomized UB 2.1523 (ref [21] in Buld-Schulz; extended to weights by Buld-Schulz 2026). Makespan versions are tight (phi deterministic, 4/3 randomized).
- **Why maybe unresolved:** Buld-Schulz (June 2026) explicitly list 'tightening the gaps between the lower and upper bounds for this model in general' as future work; no newer closure found.
- **Minimal publishable improvement:** An improved deterministic lower bound above 1.8546 (e.g., from a computer-searched adversary family) or an improved lower bound for arbitrary testing times separating it from the uniform case; alternatively, a factor-revealing-LP based upper bound below 2 for t_j = 1.
- **Public data / benchmarks:** None (theory).
- **Independent verification:** Partly: adversary instance families with parameters can be checked with exact arithmetic for each algorithm decision; but lower bounds against ALL deterministic algorithms need a game argument, which is harder to certify mechanically than a single-instance computation.
- **Tools:** Python/SymPy, LP (factor-revealing), game-tree search over discretized adversaries  |  **Compute:** hours to days
- **Saturation:** medium  |  **Competition 2024–26:** moderate-high: Megow, Erlebach, Schulz, Albers, Kling/Li groups publish yearly in this niche
- **Likely publication type:** theory conference (WAOA/ESA/APPROX) or Algorithmica/ORL note
- **Reasons to reject quickly:** Continuous adversary strategies; bounds come from analytic families (n -> infinity), so finite computer search may not beat them; active expert competition.
- **Sources:**
  - F. Buld, A. S. Schulz (2026). *Scheduling with Testing: Competitive Algorithms for Minimizing the Total Weighted Completion Time in the Adversarial Model*. arXiv (extended version of FAW 2025, LNCS 15828). arXiv:2606.25166 — <https://arxiv.org/abs/2606.25166> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: June 2026 state-of-the-art table of bounds for all variants; states gaps remain
  - C. Duerr, T. Erlebach, N. Megow, J. Meissner (2020). *An adversarial model for scheduling with testing*. Algorithmica 82:3630-3675 (ITCS 2018 version 'Scheduling with explorable uncertainty'). arXiv:1709.02592 — <https://arxiv.org/abs/1709.02592> — accessed 2026-09-27; inspection `snippet`; peer reviewed: True. Relevance: source [10] of the uniform-testing bounds 1.8546/2 and 1.6257/1.7453
  - (arXiv 2606.02029 authors, not verified) (2026). *Hardness of Obligatory-Test Scheduling on Multiple Machines*. arXiv. arXiv:2606.02029 — <https://arxiv.org/abs/2606.02029> — accessed 2026-09-27; inspection `snippet`; peer reviewed: False. Relevance: evidence of active 2026 research in the area
- **Verbatim quotes:**
  - Table 1 (Buld-Schulz 2026): "P j Cj Deterministic 1.8546 [10] 2 [10] 2.3166 [21] Randomized 1.6257 [10] 1.7453 [10] 2.1523 [21]" (columns: lower bound t_j = 1, upper bound t_j = 1, upper bound t_j arbitrary)
  - "An interesting open question is whether there is a gap between the problem without job-dependent weights and the one with them. ... Hence, this remains a natural direction for future work, alongside tightening the gaps between the lower and upper bounds for this model in general." (Buld-Schulz 2026, conclusion)
  - "No tight example for this bound of the Weighted (φ, 1)-PCP algorithm is currently known." (Buld-Schulz 2026, Sec. 2)
- **Scout notes:** A smaller, cleanly finite sub-question: the tight competitive ratio of the specific Weighted (phi,1)-PCP algorithm lies in [2phi-1, 2phi] per Buld-Schulz; a computer search for bad instances of that fixed algorithm is finite and exactly checkable (worst-case instance search for a fixed algorithm is much easier than lower bounds against all algorithms).
- **Searches for this lead:**
  - WebSearch 'scheduling with testing explorable uncertainty deterministic competitive ratio lower bound 1.8546 ...' -> Duerr et al. ITCS 2018 / Algorithmica 2020, 2026 arXiv papers 2606.02029 and 2606.25166
  - arXiv 2606.25166 PDF full text (bounds table + open questions)

### S1-07 — Open complexity of 1|p_j(t) = 1 + alpha_j t|sum C_j (linearly deteriorating jobs, unit basic times): structure of optimal V-shaped schedules

- **Subfield:** Time-dependent scheduling; complexity status and structural properties  |  **Status:** `LEAD`  |  **Confidence open:** high  |  **Promise (1–5):** 3
- **Question / gap:** Is problem (P) = 1|p_j(t) = 1 + alpha_j t|sum C_j polynomially solvable or NP-hard? Open since Mosheiov (1991). Computationally tractable sub-questions: which V-shaped sequences are optimal for families such as the 'regular' instances a = (n+1, n, ..., 2); do published greedy/signature algorithms or cyclic-shift local search always find optima for small n; can a stronger necessary condition be discovered from exhaustive data?
- **Strongest known result:** Optimal schedules start with the largest rate, are V-shaped and symmetric (Mosheiov 1991); search space reduced from O(n!) to O(2^(n-1)) and further by the Gawiejnowicz-Kurc 2020 necessary condition; FPTAS for rates bounded below (Ocetkiewicz 2010); polynomial special case (Kubale-Ocetkiewicz 2009); branch-and-bound (Ocetkiewicz 2013).
- **Why maybe unresolved:** The 2020 paper states 'the time complexity of problem (P) is still unknown'; the 2025 EJOR survey by the same author cites it; OpenAlex shows no citing paper resolving it (7 citing works checked).
- **Minimal publishable improvement:** A certified table of optimal schedules for structured families up to n ~ 40 via exact rational/integer DP over V-shapes, plus either (i) a new provable necessary condition or polynomial special case suggested by the data, or (ii) a counterexample to a published heuristic-optimality or structural claim. A full NP-hardness proof or polynomial algorithm would be a major result.
- **Public data / benchmarks:** None needed; instances are sequences of rationals.
- **Independent verification:** Yes: objective values are exact rationals via the recurrence C_j = 1 + a_j C_{j-1}; optimality for n <= ~35 via exhaustive V-shape enumeration (2^(n-1)) in exact integer arithmetic, re-run in a second language.
- **Tools:** C/Rust with big integers or exact rationals, Python cross-check  |  **Compute:** minutes to days (2^(n-1) V-shapes; n = 40 needs pruning with the necessary conditions)
- **Saturation:** low (one main group: Gawiejnowicz/Kurc, Ocetkiewicz)  |  **Competition 2024–26:** low
- **Likely publication type:** J. Scheduling / ORL / DAM note (structural result or counterexample); major paper if complexity is settled
- **Reasons to reject quickly:** The main question is a proof question; computation alone may only yield observations; values grow doubly fast (big numbers) so floating point cannot be trusted.
- **Sources:**
  - S. Gawiejnowicz, W. Kurc (2020). *New results for an open time-dependent scheduling problem*. Journal of Scheduling 23 (open access CC BY). 10.1007/s10951-020-00662-7 — <https://d-nb.info/1217407707/34> — accessed 2026-09-27; inspection `full_text`; peer reviewed: True. Relevance: states the complexity is unknown; gives Properties 1-3 (Mosheiov), a new necessary condition, numerical experiments n = 6..16, and future-work directions
  - S. Gawiejnowicz (2020). *A review of four decades of time-dependent scheduling: main results, new topics, and open problems*. Journal of Scheduling 23:3-47. 10.1007/s10951-019-00630-w — <https://link.springer.com/article/10.1007/s10951-019-00630-w> — accessed 2026-09-27; inspection `metadata`; peer reviewed: True. Relevance: open-problem list (closed access, not read) - must be read for further conjectures
  - S. Gawiejnowicz (2025). *Theory and methodology of time-dependent scheduling: Past, present and future*. European Journal of Operational Research (open access). 10.1016/j.ejor.2025.05.024 — <https://doi.org/10.1016/j.ejor.2025.05.024> — accessed 2026-09-27; inspection `abstract`; peer reviewed: True. Relevance: 2025 survey citing the 2020 paper; indicates the problem is still treated as open
  - (authors not verified) (2023). *A note on exact algorithms and heuristics for generation of V- and Lambda-shaped sequences*. Computers & Industrial Engineering. 10.1016/j.cie.2023.109081 — <https://doi.org/10.1016/j.cie.2023.109081> — accessed 2026-09-27; inspection `metadata`; peer reviewed: True. Relevance: later related algorithmic work (V-shaped sequence generation)
- **Verbatim quotes:**
  - "Despite so long research history, the time complexity of problem (P) is still unknown. We only know that Properties 1–3 allow us to decrease the cardinality of the set containing all possible optimal schedules for (P) from O(n!) to O(2n−1). Hence, finding a new property for (P) is a challenging research task." (Gawiejnowicz-Kurc 2020, Sec. 2)
  - "Future research may concern the status of time complexity of problem (P) or algorithms that effectively generate schedules satisfying the new necessary condition of optimality for the problem." (ibid., Sec. 7)
  - "Property 3 (Mosheiov1991) If(aπ0, aπ1, . . . , aπn) ∈P(a◦) is an optimal schedule for problem (P), then it is V-shaped." (ibid., Sec. 2)
- **Scout notes:** Good fit for exact computation + pattern discovery, low competition; weak point is that the headline question needs a proof. Pair with the closed-access 2020 review's open-problem list before committing.
- **Searches for this lead:**
  - WebSearch 'time-dependent scheduling open problem 1|p_j=1+b_j t|sum C_j ... Gawiejnowicz Kurc' -> J Sched 2020 paper (d-nb.info OA PDF), 2020 review
  - d-nb.info PDF downloaded (full text)
  - OpenAlex OA check for the 2020 review (closed)
  - OpenAlex cited-by for 10.1007/s10951-020-00662-7 (7 works) + EJOR 2025 survey abstract

### S1-08 — Independent computational audit of the Chen-Hall (arXiv, 23 Sep 2026) strong NP-hardness proof for 1|r_j, p_j = p|sum w_j T_j and its 3/2 - 1/(2N) phase-grid algorithm

- **Subfield:** Complexity of equal-processing-time single-machine scheduling; verification of a fresh unrefereed claim  |  **Status:** `LEAD`  |  **Confidence open:** low  |  **Promise (1–5):** 2
- **Question / gap:** Is the MAX-CUT reduction in Chen-Hall (2026) correct, i.e., for every graph does the constructed instance (quadratic number of jobs) have optimal total weighted tardiness equal to 'a constant minus a scaled cut value' as claimed by their normalization theorem? Is the claimed tight ratio 3/2 - 1/(2N) of the phase-grid assignment algorithm (for the shifted objective F + p sum w_j) valid on all small instances?
- **Strongest known result:** Chen-Hall (2026, unrefereed) claim strong NP-completeness via a MAX-CUT reduction with polynomially bounded data, plus an O(N^5) phase-grid assignment algorithm with tight ratio 3/2 - 1/(2N) for the shifted objective. Related equal-p problems (1|r_j,p_j=p|sum w_j U_j, sum T_j) are polynomial (Baptiste).
- **Why maybe unresolved:** The claim is four days old, 38 pages, not refereed; long normalization arguments are a classic place for gaps. Until independently checked, the problem's status is 'claimed resolved'.
- **Minimal publishable improvement:** If a flaw is found: a counterexample instance (graph + constructed schedule) with exact objective values contradicting the normalization theorem, or an instance beating the claimed approximation ratio - publishable as a comment/note. If no flaw: a certified computational check (all graphs up to k vertices) is supporting evidence only (low standalone value, but could be offered to the authors/referees).
- **Public data / benchmarks:** None; instances generated from small graphs via the paper's construction.
- **Independent verification:** Yes: construct instances for every graph on <= 5-6 vertices, solve 1|r_j,p_j=p|sum w_jT_j exactly (CP-SAT/MIP; equal p gives a finite start-time grid), compare with the formula; approximation check via exhaustive small-N instances in exact integer arithmetic.
- **Tools:** Python, OR-Tools CP-SAT or HiGHS time-indexed MIP, networkx for graph enumeration  |  **Compute:** hours (instances of tens of jobs)
- **Saturation:** low (fresh claim)  |  **Competition 2024–26:** the authors themselves and referees; low otherwise
- **Likely publication type:** comment/note only if an error is found; otherwise internal verification
- **Reasons to reject quickly:** Most likely outcome is that the reduction is correct (experienced authors), giving no publication; instance sizes from a quadratic reduction may already be too large for exact solves beyond 4-5 vertices.
- **Sources:**
  - Z.-L. Chen, N. G. Hall (2026). *Strong NP-Hardness and Approximation Algorithm for Weighted Tardiness with Release Dates and Identical Processing Times*. arXiv (v1, 2026-09-23; 38 pages). arXiv:2609.28751 — <https://arxiv.org/abs/2609.28751> — accessed 2026-09-27; inspection `abstract`; peer reviewed: False. Relevance: claims resolution of a problem open 'since 2010'; full text must be read before any work
  - P. Brucker, S. Knust (2006). *Complexity results for scheduling problems (single machine page, last update 03.07.06)*. web page, Univ. Osnabrueck. n/a — <http://www2.informatik.uni-osnabrueck.de/knust/class/dateien/classes/ein_ma/ein_ma> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: lists 1|p_i=p;r_i|sum w_iT_i and 1|pmtn;p_i=p;r_i|sum w_iC_i as the only 'minimal open' single-machine problems
- **Verbatim quotes:**
  - "Although closely related equal-processing-time problems admit polynomial-time algorithms, the complexity of this problem has remained open in the literature since 2010. We prove that its decision version is strongly NP-complete, even when every job can meet its due date if processed immediately upon release." (Chen-Hall 2026, abstract)
  - "Its main ingredient is a constructive normalization theorem that converts every sufficiently inexpensive feasible schedule into a binary choice for each graph vertex; after normalization, total weighted tardiness equals a constant minus a scaled cut value." (ibid.)
  - Brucker-Knust single-machine page, 'minimal open:' entries: "$ 1 \vert pmtn;p_i=p;r_i \vert \sum w_iC_i$" and "$ 1 \vert p_i=p;r_i \vert \sum w_iT_i$" (last update 03.07.06)
- **Scout notes:** Scout confidence 'open' is LOW because the problem is now claimed resolved. Value lies in the audit. The same audit pattern (computationally stress-testing fresh reductions/approximation claims) is reusable for other new arXiv scheduling complexity claims.
- **Searches for this lead:**
  - WebSearch '"equal processing times" release dates "total weighted tardiness" single machine complexity open ...' -> arXiv 2609.28751 (Chen-Hall, Sept 2026), arXiv 2405.18789 survey
  - arXiv abs page for 2609.28751 (abstract, authors, date, v1 only)
  - curl of Brucker-Knust single-machine class page (full list of minimal open problems)

### S1-09 — 'Minimal open' complexity cases with equal/unit processing times (e.g., 1|r_j;pmtn;p_j=p|sum w_jC_j, P|r_j;p_j=p;pmtn|sum U_j, 1|p-batch;b<n|sum C_j, J2|chains;n=3|Cmax): computer-guided structure search

- **Subfield:** Complexity classification; polynomially solvable special cases of NP-hard problems  |  **Status:** `OPENNESS_UNCONFIRMED`  |  **Confidence open:** medium  |  **Promise (1–5):** 3
- **Question / gap:** Settle the complexity (polynomial algorithm or NP-hardness) of any of the classification 'minimal open' problems, prioritising those whose optimal schedules have small finite structure: 1|r_j;pmtn;p_j=p|sum w_jC_j; P|r_j;p_j=p;pmtn|sum U_j; 1|p-batch;b<n|sum C_j; J2|chains;n=3|Cmax and J2|r_i;n=3|Cmax; O|p_ij=1|sum w_iU_i; O2|p_ij=1|sum w_iT_i.
- **Strongest known result:** Neighbouring problems: 1|p_j=p;r_j|sum w_jC_j in P (Baptiste 2000); 1|pmtn;r_j;p_j=p|sum T_j in P (Tian-Ng-Cheng 2006); 1|r_j;pmtn;p_j=p|sum w_j U_j in O(n^4) (Baptiste et al. 2004); P|p_j=p;pmtn;r_j|sum w_jC_j strongly NP-hard (Leung-Young 1990). J2|n=k|Cmax polynomial for fixed k (Brucker). The weighted-tardiness sibling 1|p_j=p;r_j|sum w_jT_j was claimed strongly NP-hard on 2026-09-23 (see S1-08).
- **Why maybe unresolved:** Listed as minimal open by Brucker-Knust (2002-2006) and, for P|r_j;p_j=p;pmtn|sum U_j, by a 2024 survey; the zoo has no entry for the single-machine preemptive weighted case. Each list entry must still be checked individually against the zoo and 2006-2026 literature.
- **Minimal publishable improvement:** A polynomial-time algorithm (with proof) or an NP-hardness proof for any one entry - standard J. Scheduling / ORL / DAM paper. Intermediate: a computer-verified structural lemma (e.g., bounded number of preemptions/batches types in some optimal schedule) plus a counterexample to a natural conjecture.
- **Public data / benchmarks:** None; small instances generated exhaustively.
- **Independent verification:** Algorithms: yes, against exhaustive search on all small integer instances (exact arithmetic), then a written proof. Hardness: gadget correctness can be checked by exhaustively solving gadget instances.
- **Tools:** Python/C brute-force solvers, CP-SAT/MIP for mid-size instances, SAT-based gadget search  |  **Compute:** hours to days
- **Saturation:** low-medium per problem (few experts, long-standing)  |  **Competition 2024–26:** low-moderate (Chen-Hall, Baptiste/Duerr/Chrobak-type experts occasionally resolve one)
- **Likely publication type:** J. Scheduling / ORL / Discrete Applied Mathematics
- **Reasons to reject quickly:** Success requires a proof insight; computation gives guidance, not the result. Some list entries may have been solved after 2006 without the pages being updated.
- **Sources:**
  - P. Brucker, S. Knust (2006). *Complexity results for scheduling problems (pages for single machine, parallel batching, job shop, open shop, parallel machines; last updates 2002-2006)*. web site, Univ. Osnabrueck. n/a — <http://www2.informatik.uni-osnabrueck.de/knust/class/> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: authoritative (but dated) lists of minimal/maximal open problems; lists extracted programmatically from the class pages
  - N. Vakhania, F. Werner, K. J. Ramirez-Fuentes, V. Pacheco-Valencia (2024). *An overview of some single machine scheduling problems: polynomial algorithms, complexity and approximability*. arXiv (v2). arXiv:2405.18789 — <https://arxiv.org/abs/2405.18789> — accessed 2026-09-27; inspection `full_text`; peer reviewed: unknown. Relevance: 2024 statement that P|r_j;p_j=p;pmtn|sum U_j is open
  - C. Duerr et al. (The Scheduling Zoo) (2026). *The scheduling zoo - search result for 1|r_j;pmtn;p_j=p|sum w_jC_j*. web database (schedulingzoo.proj.lip6.fr). n/a — <https://schedulingzoo.proj.lip6.fr/search.php> — accessed 2026-09-27; inspection `full_text`; peer reviewed: False. Relevance: 'No matching entries found' for the single-machine preemptive equal-length weighted problem; related P-version strongly NP-hard (Leung-Young 1990), non-preemptive single-machine version polynomial (Baptiste 2000)
- **Verbatim quotes:**
  - "In particular, it is not known whether the problem P|rj; pj = p; pmtn| P Uj can be solved in polynomial time." (Vakhania-Werner et al. 2024, arXiv:2405.18789; 'P Uj' is the extraction of sum U_j)
  - Brucker-Knust parallel-batching page (last update 14.10.04), 'minimal open:' includes "$ 1 \vert p-batch;b<n \vert \sum C_i$" and "$ 1 \vert p-batch \vert \sum T_i$"
  - Brucker-Knust job-shop page (last update 14.10.04), 'minimal open:' includes "$ J2 \vert chains;n=3 \vert C_{max}$" and "$ J2 \vert r_i;n=3 \vert C_{max}$"
  - Scheduling Zoo query '1|r_j;pmtn;p_j=p|\sum w_jC_j': "No matching entries found"
- **Scout notes:** Full extracted Brucker-Knust open lists (single machine, p-batch, s-batch, P/Q/R, F, O, J, multiprocessor tasks) are in the scout's scratch notes; each candidate needs a 10-minute zoo + Google Scholar check before work starts.
- **Searches for this lead:**
  - WebSearch 'bounded parallel batch scheduling total completion time b<n complexity open ...' (no definitive status)
  - WebFetch Brucker-Knust index -> HTTP 503; curl succeeded; extracted minimal/maximal open lists for bat_p, bat_s, ein_ma, pqr_nop, f_nop, o_nop, j_nop, pmpt_nop
  - curl Scheduling Zoo main page + search.php POST queries for 1|r_j;pmtn;p_j=p|sum w_jC_j and 1|p-batch|sum C_j
  - arXiv 2405.18789 PDF scanned for open problems

### S1-10 — Semi-online makespan on two uniformly related machines with known optimum (speeds 1 and s): non-tight speed intervals s in [(sqrt73+3)/8 ~ 1.443, 5/3] and the 'narrow interval' [1.6934, 1.6963] (ADJACENT to excluded bin-stretching lane)

- **Subfield:** Semi-online scheduling on related machines; parametric competitive-ratio gaps  |  **Status:** `OPENNESS_UNCONFIRMED`  |  **Confidence open:** medium  |  **Promise (1–5):** 2
- **Question / gap:** Determine the optimal competitive ratio r*(s) of semi-online Q2||Cmax with known optimal makespan for speeds s where upper and lower bounds do not yet match: per Dosa-Fuegenschuh-Tan-Tuza-Wesek (CEJOR 2018) these were s in [(sqrt 73 + 3)/8 ~ 1.443, 5/3] and the narrow interval [(13+sqrt1429)/30, (31+sqrt8305)/72] ~ [1.6934, 1.6963] (gap < 0.000209).
- **Strongest known result:** Tight r*(s) known outside the ranges above (Epstein 2003; Ng et al. 2009; Dosa et al. 2015a, 2018). In [1.3956, 1.443] the lower bound (6s+6)/(4s+5) is known (Dosa et al. 2015a); tightness above 1.443 up to 5/3 was open as of the 2018 paper.
- **Why maybe unresolved:** The 2018 paper explicitly says the question 'remains open for speeds between (sqrt73+3)/8 ~ 1.443 and 5/3'; the only citing works found (OpenAlex, 6) are the companion lower-bound paper and surveys; companion paper not accessible, so the current status is unconfirmed.
- **Minimal publishable improvement:** A matching algorithm (upper bound) or adversary (lower bound) on a sub-interval of [1.443, 5/3], derived with computer-assisted case analysis (MILP/LP over 'safe sets' as in the 2018 paper) and certified piecewise in exact algebraic arithmetic.
- **Public data / benchmarks:** None (theory).
- **Independent verification:** Yes for adversary lower bounds at fixed rational s (finite game trees, exact arithmetic); algorithm upper bounds need a case proof, which can be checked by an exact LP/SMT-based case enumeration.
- **Tools:** Python + exact rationals, MILP (HiGHS/SCIP) for case search, SMT (z3) for parametric inequalities  |  **Compute:** hours to days
- **Saturation:** medium (niche; Dosa/Epstein/Tan/Tuza line)  |  **Competition 2024–26:** low (no 2020-2026 papers found on this exact problem)
- **Likely publication type:** CEJOR / J. Scheduling / ORL
- **Reasons to reject quickly:** Known-optimum semi-online scheduling is 'bin stretching' in another guise - coordinate with the agent covering online bin stretching before starting; the companion 2019 paper may already have closed most of the range.
- **Sources:**
  - G. Dosa, A. Fuegenschuh, Z. Tan, Zs. Tuza, K. Wesek (2018). *Tight upper bounds for semi-online scheduling on two uniform machines with known optimum*. Central European Journal of Operations Research 26:161-180 (open access). 10.1007/s10100-017-0481-z — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5767275/> — accessed 2026-09-27; inspection `full_text`; peer reviewed: True. Relevance: closes the 'wide interval' [1.7103, sqrt3]; states the remaining open range; used MILP-assisted analysis
  - G. Dosa, A. Fuegenschuh, Z. Tan, Zs. Tuza, K. Wesek (2019). *Tight lower bounds for semi-online scheduling on two uniform machines with known optimum*. Central European Journal of Operations Research. 10.1007/s10100-018-0536-9 — <https://doi.org/10.1007/s10100-018-0536-9> — accessed 2026-09-27; inspection `metadata`; peer reviewed: True. Relevance: companion paper (closed access, no abstract available) that may have closed part of the open range - must be read
- **Verbatim quotes:**
  - "Except for the narrow interval (which is approximately [1.6934, 1.6963]) where the gap between the upper and lower bounds is very small, the question about the tight value of the competitive ratio for our problem remains open for speeds between 73 + 3 8 ≈ 1.443 and 5 3." (Dosa et al. 2018, conclusion; '73 + 3 8' is the text extraction of (sqrt(73)+3)/8, confirmed from the MathML)
  - "In this paper, we make a further step towards completing the answer to this question by determining the optimal competitive ratio for s between 5 + 241 12 ≈ 1.7103 and 3 ≈ 1.7321, one of the intervals that were still open." (ibid., abstract; i.e. (5+sqrt241)/12 and sqrt3)
- **Scout notes:** Flagged as adjacent to the excluded online-bin-stretching lane; if that lane's agent is doing related-machine bin stretching, drop this lead.
- **Searches for this lead:**
  - WebSearch 'semi-online scheduling two uniformly related machines known optimal ... interval remains open ...' -> PMC5767275 (Dosa et al. 2018)
  - PMC page blocked by reCAPTCHA; Europe PMC fullTextXML fetched (full text)
  - OpenAlex cited-by for 10.1007/s10100-017-0481-z (6 works) and metadata for 10.1007/s10100-018-0536-9 (closed, no abstract)

