# Scout report: Tier C biomedical / computational biology / biostatistics and health-care operations

Date checked: 2026-10-02. Scout prefix: `BHO` (tierC_biomed_healthops). Phase-1 discovery (brief §5-§7).

All entries are `LEAD` level (ladder 0). Openness is `OPENNESS_UNCONFIRMED` unless stated. Inspection levels are recorded per source. Items recalled but not re-read are marked UNVERIFIED_FROM_MEMORY. No clinical recommendations; computational work on public data only.

Counts: 13 leads passing safety screen; 1 rejected (REJECTED_SAFETY).

## Scope and method notes

- Duplicate check: titles of all 55 leads in raw_leads.json and all LITERATURE/scout_*.jsonl files were read on 2026-10-02. The existing health-ops-adjacent lead S2-06 (dome shape of optimal appointment intervals) was deliberately not duplicated; no other existing lead covers these topics.
- Diversity: 5 health-care operations leads (hospital timetabling, kidney exchange, nurse rostering, blood-platelet inventory, home-care routing) and 8 computational biology / biostatistics leads (minimizers, identifiability, reaction networks, phylogenetics, pooled testing, trial design, RNA designability, pharmacovigilance reproducibility).
- Overlap warning: BHO-01, BHO-05 and BHO-13 share the benchmark-closure pattern for health timetabling/routing; the portfolio should take at most one of them.
- Considered and dropped (no safety issue, but weak evidence of an open, agent-tractable gap after a quick check): multileaf-collimator decomposition (literature mostly 2004-2018, no current open-instance list found); Eterna100 design as such (fully solved under Vienna 1 by desiRNA/Montparnasse; only the Vienna 2 designability residue is kept as BHO-11).
- Biomedical leads are computational only, use public data without DUA/credentials, and make no clinical recommendations. A domain co-author would be needed for publication of BHO-03, 07, 11, 12.
- Fetch failures recorded honestly: bioRxiv 2026.01.25.701585 (HTTP 429), MDPI Systems 13(9):745 (HTTP 403), Springer READUS-PV page (login redirect).

## Ranked summary

| rank | id | title | subfield | tracks | promise (1-5) | saturation | compute |
|---|---|---|---|---|---|---|---|
| 1 | BHO-01 | IHTC-2024 integrated healthcare timetabling: certified lower bounds / optimality proofs for the 30 public + hidden instances (no instance proven optimal as of v1 of the Twente paper) | Hospital timetabling (surgical case planning + patient admission + nurse-to-room assignment) | P,O | 4 | Low-medium: competition ended 2025; a handful of team papers | Medium: per-instance MIP/CG runs of hours on 2 cor |
| 2 | BHO-06 | Optimal (nested and unrestricted) group testing for binomial / generalized binomial populations: Malinovsky's Conjecture 2 and exact optimal procedures for small N with p < (3-sqrt5)/2 | Group (pooled) testing: optimal adaptive procedures under i.i.d. or heterogeneous priors | P,O | 4 | Low-medium: a small statistics community (Malinovsky, Skorni | Small-medium: exponential in N; feasible to modera |
| 3 | BHO-09 | Phylogenetics: the critical leaf number n_r for defining every binary phylogenetic tree with ceil((n-3)/(r-1)) convex r-state characters, for r = 6, 7 (known: n_2=3, n_3=8, n_4=13, n_5=16) | Character-based tree definability; combinatorial phylogenetics | P | 4 | Low: small community (Semple, Steel, Bordewich, Long, Wang). | Medium: number of unrooted binary tree shapes up t |
| 4 | BHO-10 | Certified globally optimal and minimax K-stage (K = 3, 4, 5) single-arm binary-endpoint phase II designs: exact branch-and-bound to verify or beat the PSO / spherical-coordinate designs | Exact group-sequential / multi-stage clinical-trial design (Simon-type designs, exact binomial operating characteristics) | P,O | 4 | Medium: designs literature is large, but certified-global-op | Small-medium: hours to days per (p0,p1) point for  |
| 5 | BHO-02 | Minimum-density minimizers / forward sampling schemes for small (sigma,k,w): extend exact optima beyond Shur's (2,2..5),(4,2) and test the Kille et al. tightness conjecture (k = 1 mod w) | k-mer sampling schemes: minimizers, forward/local schemes, density lower bounds | P,O | 3 | Medium-high and rising: 5+ papers 2024-2026 from 3-4 groups  | Small-medium: hours to days per parameter point; e |
| 6 | BHO-03 | Settle global structural identifiability for the benchmark models where tools disagree or fail (JAK-STAT 2, A. thaliana, NFkB 1, PK 2, Competition) and extend to a BioModels/ODEbase-wide certified census | A priori structural identifiability of ODE models (differential algebra, Groebner bases) | P,O | 3 | Medium: active tool-building community (Villaverde, Pogudin, | Medium: hard cases may need tens of GB RAM; 4-CPU  |
| 7 | BHO-04 | Kidney exchange: certified optimal values for the instances of the Barkel-Colley-Delorme-Manlove-Pettersson (EJOR 2025/26) 4,320-instance benchmark that no method solved within the time limit | Kidney exchange programmes (cycle/chain packing ILPs, hierarchical objectives) | P,O | 3 | Medium-high: mature exact-methods literature (Glasgow, Porto | Medium: hours per hard instance on 2 cores; GitHub |
| 8 | BHO-05 | Nurse rostering benchmarks: close the 8-week INRC-II static instances (about 60% without proven optimum after Legrain-Omer 2024) and the 1-unit gap of Curtois-Qu Instance24 | Nurse rostering / personnel scheduling (branch-and-price, cutting planes) | P,O | 3 | High for heuristics, medium for exact proofs. | Medium-high: 8-week instances with up to 120 nurse |
| 9 | BHO-07 | Reaction network theory: certified classification of Hopf/Bautin/oscillation capacity for the next-smallest bimolecular mass-action networks ((3,5,3) or (4,4,3)) and the 19 'Hopf-ruled-out-but-imaginary-eigenvalue' (3,4,3) networks | Chemical reaction network theory (CRNT): bifurcations of small mass-action networks | P,O | 3 | Low-medium: essentially one active group (Banaji, Boros, Hof | Medium: tens of thousands of networks x symbolic c |
| 10 | BHO-08 | Platelet (perishable) inventory MDPs: exact optimal policies and certified optimality gaps for the published ADP benchmark scenarios beyond m = 3 shelf-life days | Blood-product supply chain; perishable inventory MDPs (value iteration, information relaxation) | P,O | 3 | Medium: active perishable-inventory/blood supply chain liter | Medium: m = 5 tens of millions of state-action eva |
| 11 | BHO-11 | RNA inverse folding: settle the designability status of the residual Eterna100 targets under ViennaRNA 2 (19 heuristically unsolvable vs 18 proven undesignable) and extend certified (un)designability to natural ArchiveII structures | RNA secondary-structure design / designability under the Turner 2004 nearest-neighbour model | P,O | 3 | Medium-high: very active (Huang group papers 2024-2026; Das  | Small-medium. |
| 12 | BHO-12 | Pre-registered meta-reproducibility audit of published FAERS disproportionality signals: how often do reported ROR/PRR signals survive independent, transparent deduplication and drug-name normalization? | Spontaneous-report disproportionality analysis (FAERS), research reproducibility | P,O | 3 | High for individual FAERS papers; low for systematic reprodu | Medium: FAERS full history tens of GB; DuckDB on 2 |
| 13 | BHO-13 | Home health care routing and scheduling (HHCRSP): certified optima / lower bounds for the open Mankowska et al. (2014) benchmark instances and the 2025 unified-framework instances | Home health care routing and scheduling with synchronization/precedence (VRPTW with temporal dependencies) | P,O | 2 | Medium-high (many heuristic papers; fewer exact). | Medium. |

## Rejected (safety gate)

- BHO-R1: REJECTED_SAFETY: main output would be re-identification / de-anonymization capability (brief §3.1).

## Lead records

### BHO-01: IHTC-2024 integrated healthcare timetabling: certified lower bounds / optimality proofs for the 30 public + hidden instances (no instance proven optimal as of v1 of the Twente paper)

- **field**: Health-care operations
- **subfield**: Hospital timetabling (surgical case planning + patient admission + nurse-to-room assignment)
- **tier**: C (health-ops bridge; Tier A methods)
- **tracks**: P, O
- **question**: For the IHTC-2024 benchmark (public i01-i30, test01-10, hidden m01-m10/m-series), compute certified lower bounds that close or substantially shrink the gap to the best-known competition solutions, and prove optimality for as many instances as possible. Team Twente's arXiv paper reports the first lower bounds, with public-instance gaps from 0.0% to 27.0% (mean about 5.2%) and some instances without any bound; no instance is reported proven optimal.
- **strongest_known_result**: Best-known upper bounds from the competition (winner v777v; SDU-IMADA 2nd with open-source award; Twente 3rd). Lower bounds only from Twente's Phase-1 MIP dual bound (valid when rho=0); gaps 0-27% on public instances, up to ~67% on hidden ones, some instances with no bound.
- **why_maybe_unresolved**: Competition entries optimized for upper bounds under time limits; only one team published bounds, and their bound comes from a decomposition relaxation that ignores nurse-assignment structure. The paper itself names cutting planes for the nurse continuity-of-care vs workload relaxation as an open problem.
- **agent_advantage**: Verification is cheap and fully specified (official C++ validator for upper bounds; LP/MIP dual certificates for lower bounds). The work is blocked by engineering scale rather than insight: decomposition-based bounds (Lagrangian over nurse/room subproblems, column generation over patient admission patterns, combinatorial bounds on unavoidable soft-constraint costs) can be built and run per instance on 2 cores for days, with results checkable by re-solving the certificate LP. Multiple independent bound families can be combined per instance (max of valid bounds).
- **minimal_publishable_improvement**: Certified lower bounds that halve the mean public-instance gap, plus optimality proofs for a handful of instances, released as a bound table + certificates (short paper / J. Scheduling or OR Spectrum note, or a benchmark-data paper).
- **public_data_or_benchmarks**: IHTC-2024 instances (JSON) and validator on GitHub via ihtc2024.github.io; license not stated on the page (must check repository LICENSE before redistribution; citing and linking is safe).
- **verification_route**: Upper bounds: official validator. Lower bounds: export dual LP solution / Lagrangian multipliers and recompute bound with exact rational arithmetic (e.g., SoPlex exact or fractions in Python); for MIP-based proofs use VIPR certificates where feasible.
- **required_tools**: OR-Tools CP-SAT, HiGHS/SCIP (open-source MIP), Python; exact LP checker.
- **compute_scale**: Medium: per-instance MIP/CG runs of hours on 2 cores; GitHub Actions matrix for 30-40 instances.
- **literature_saturation**: Low-medium: competition ended 2025; a handful of team papers (Twente, possibly SDU-IMADA, ORTEC note).
- **competition_2024_2026**: Checked 2026-10-02: Twente arXiv v2 May 2026; other finalists may publish bounds. No public bound leaderboard found.
- **safety_screen**: PASS
- **ip_notes**: Instances are synthetic competition data; no patient data. Validator code license to be confirmed.
- **beneficiary**: Hospital planners and the healthcare-timetabling OR community (benchmark curation).
- **likely_venue_type**: OR journal short paper (J. Scheduling, OR Spectrum, Health Care Management Science) or PATAT/MISTA proceedings
- **reasons_to_reject_quickly**: Other finalists (SDU-IMADA, v777v) may already hold tighter bounds unpublished; the soft-constraint structure may make strong bounds very hard (gaps could stay large).
- **scout_promise**: 4
- **sources**:
  - Guericke D., van der Hulst R., Karimpour A., Schrader I., Walter M. 'A hybrid solution approach for the Integrated Healthcare Timetabling Competition 2024', arXiv:2511.04685 (v1 Oct 2025, v2 May 2026) - preprint <https://arxiv.org/html/2511.04685v1> [inspection: full text (HTML v1, via fetch summary of tables 5-8 and open-problems section); checked 2026-10-02]
  - IHTC 2024 official competition site (problem, 30 public + 10 test + hidden instances, C++ validator, best solution costs per instance) <https://ihtc2024.github.io/> [inspection: full page; checked 2026-10-02]
  - KU Leuven news post 'The Integrated Healthcare Timetabling Competition 2024' <https://watt.cs.kuleuven.be/news-post/integrated-healthcare-timetabling-competition-2024> [inspection: snippet (search result only); checked 2026-10-02]

### BHO-06: Optimal (nested and unrestricted) group testing for binomial / generalized binomial populations: Malinovsky's Conjecture 2 and exact optimal procedures for small N with p < (3-sqrt5)/2

- **field**: Biostatistics / public-health screening
- **subfield**: Group (pooled) testing: optimal adaptive procedures under i.i.d. or heterogeneous priors
- **tier**: C
- **tracks**: P, O
- **question**: (a) Conjecture 2 (Malinovsky 2020): when all p_i lie in (1-1/sqrt2, (3-sqrt5)/2), the generalized pairwise testing algorithm (GPTA) is optimal among all nested procedures (not only order-preserving ones); Malinovsky-Skorniakov 2025 state it 'remains open'. (b) For the homogeneous binomial case with p < (3-sqrt5)/2, compute the exact optimal adaptive (nested and fully general) procedures and their expected test counts as exact algebraic/piecewise-rational functions of p for N up to as large as possible, and test structural conjectures (e.g., optimality of Hwang-type or nested policies).
- **strongest_known_result**: Ungar (1960): individual testing optimal iff p >= (3-sqrt5)/2 (UNVERIFIED_FROM_MEMORY attribution). Conjecture 1 (order-preserving nested optimality of GPTA in the R-range) proved 2025. Hwang's generalized binary splitting is near-optimal asymptotically, not exactly.
- **why_maybe_unresolved**: Exact optimal procedures require dynamic programming over subsets/states whose size explodes; analytic proofs cover only narrow ranges of p. Computation of exact optima appears to stop at small N (OPENNESS_UNCONFIRMED; check Malinovsky's 2019-2024 papers and Zaman-Pippenger results).
- **agent_advantage**: Computation stopped early (pattern 3) and verification is cheap: a candidate procedure's expected cost is an exact polynomial in p computable symbolically; optimality over a class can be certified by DP with exact rational arithmetic on a p-grid plus symbolic comparison of piecewise polynomials (Sturm sequences) over intervals. Conjecture 2 for each fixed N is a finite statement about a finite family of nested procedures and orderings that an agent can enumerate with dominance pruning, producing either a counterexample (checkable instantly) or a per-N certificate.
- **minimal_publishable_improvement**: Verification of Conjecture 2 for all N up to some N0 with symbolic certificates (or a counterexample), plus tables of exact optimal expected test counts; Sequential Analysis / Statistics & Probability Letters / J. Appl. Prob. note.
- **public_data_or_benchmarks**: None needed (pure probability/combinatorics).
- **verification_route**: Two implementations (DP over states in Python/sympy and C++ with rationals); interval-wise symbolic certificate that the optimal expected cost polynomial dominates; negative controls with perturbed procedures.
- **required_tools**: Python, sympy (exact rationals, Sturm), C++ for DP.
- **compute_scale**: Small-medium: exponential in N; feasible to moderate N on 2 cores.
- **literature_saturation**: Low-medium: a small statistics community (Malinovsky, Skorniakov, Albert, Hwang lineage).
- **competition_2024_2026**: Checked 2026-10-02: June 2025 paper settles Conjecture 1 only; no 2026 follow-up found in a quick search.
- **safety_screen**: PASS
- **ip_notes**: Pooled-testing protocols are mostly unpatented academic methods; low IP angle.
- **beneficiary**: Public-health laboratories using pooled screening (blood donation, infectious-disease surveillance) - as a mathematical result, not a protocol recommendation.
- **likely_venue_type**: Sequential Analysis, Statistics & Probability Letters, Methodology and Computing in Applied Probability
- **reasons_to_reject_quickly**: Finite-N verification of a for-all-N conjecture may be judged minor without a proof; the full (non-nested) optimum may be intractable beyond tiny N.
- **scout_promise**: 4
- **sources**:
  - Malinovsky Y., Skorniakov V. 'The Optimality of a Nested Generalized Pairwise Group Testing Procedure', arXiv:2506.15797 (June 2025), preprint <https://arxiv.org/html/2506.15797v1> [inspection: full text (HTML; fetch summary with quotes 'Conjecture 2 remains open' and 'optimal solution ... remains unknown, even for certain restricted procedures'); checked 2026-10-02]
  - Malinovsky Y. 'Conjectures on optimal nested generalized group testing algorithm', arXiv:1805.01345 (Applied Stochastic Models in Business and Industry 2020, UNVERIFIED_FROM_MEMORY for venue) <https://arxiv.org/pdf/1805.01345> [inspection: snippet; checked 2026-10-02]
  - Aldridge M., Johnson O., Scarlett J. 'Group Testing: An Information Theory Perspective', arXiv:1902.06002 (survey) <https://arxiv.org/pdf/1902.06002> [inspection: snippet; checked 2026-10-02]

### BHO-09: Phylogenetics: the critical leaf number n_r for defining every binary phylogenetic tree with ceil((n-3)/(r-1)) convex r-state characters, for r = 6, 7 (known: n_2=3, n_3=8, n_4=13, n_5=16)

- **field**: Mathematical phylogenetics (computational biology)
- **subfield**: Character-based tree definability; combinatorial phylogenetics
- **tier**: C (computational biology; Tier-B-style finite combinatorics)
- **tracks**: P
- **question**: Determine n_6 (and n_7): the least n such that every unrooted binary phylogenetic tree with n' >= n leaves is defined (uniquely displayed) by some set of ceil((n'-3)/(r-1)) convex r-state characters. Long and Wang (arXiv Aug 2025) settled n_5 = 16 and state minimal thresholds n_r 'remain largely unknown'. Computational targets: (i) find the largest n for which some tree is not definable with the minimum number of 6-state characters (explicit witness trees; lower bound on n_6); (ii) verify definability for all trees in the base-case window needed by an inductive argument (upper bound).
- **strongest_known_result**: n_2 = 3 (Buneman), n_3 = 8, n_4 = 13 (Bordewich-Semple 2015), n_5 = 16 (Long-Wang 2025, by induction with hand-verified base cases n = 16..19). General lower bound |C| >= ceil((n-3)/(r-1)) (Semple-Steel).
- **why_maybe_unresolved**: Proofs so far are hand case analyses with growing base cases; no computational search reported in the 2025 paper. The sequence 3, 8, 13, 16 suggests no obvious formula; r = 6 base cases probably exceed hand-checkable size.
- **agent_advantage**: Discovery expensive, verification cheap: a definability certificate for a tree is an explicit set of convex characters, and uniqueness can be checked by a SAT/ILP query 'is there another binary tree displaying all characters' (UNSAT certificate via DRAT) or by known characterizations (e.g., cluster/quartet closure). Non-definability witnesses need exhaustive search over character sets for one tree, which is a finite SAT problem. Exhaustive enumeration of trees up to symmetry for n ~ 20 is heavy but shardable; the 2025 Kelk et al. paper shows the community accepts computer-supported case analysis.
- **minimal_publishable_improvement**: Exact value of n_6 with computer-assisted proof (or tight bounds plus witnesses); Advances in Applied Mathematics / J. Math. Biol. / Bull. Math. Biol. / SIAM J. Discrete Math.
- **public_data_or_benchmarks**: None needed.
- **verification_route**: Definition-level checker of convexity and display; SAT encoding of 'unique tree' with DRAT certificates; second implementation via quartet-closure; negative controls on known n_5 = 16 boundary (must reproduce: some 15-leaf tree not definable by ceil(12/4) = 3 five-state characters).
- **required_tools**: Python, PySAT/kissat + drat-trim, tree enumeration (e.g., own generator), optionally Lean for the inductive step.
- **compute_scale**: Medium: number of unrooted binary tree shapes up to ~20 leaves is modest (thousands-to-hundreds-of-thousands of shapes), but per-tree searches may be expensive.
- **literature_saturation**: Low: small community (Semple, Steel, Bordewich, Long, Wang).
- **competition_2024_2026**: Checked 2026-10-02: Long-Wang Aug 2025; no r = 6 paper found in a quick search.
- **safety_screen**: PASS
- **ip_notes**: None.
- **beneficiary**: Mathematical phylogenetics (theory of character data requirements).
- **likely_venue_type**: Journal of Mathematical Biology, Advances in Applied Mathematics, Bulletin of Mathematical Biology
- **reasons_to_reject_quickly**: Inductive step for r = 6 may need new insight beyond base cases; definability check may be computationally harder than expected; niche impact.
- **scout_promise**: 4
- **sources**:
  - Long Y., Wang T. 'Defining a phylogenetic tree with the minimum number of small-state characters', arXiv:2508.15533 (Aug 2025), preprint <https://arxiv.org/html/2508.15533v1> [inspection: full text (HTML; fetch summaries; conclusion section truncated in fetch); checked 2026-10-02]
  - Bordewich M., Semple C. (2015) result n_4 = 13 and asymptotic tightness of the Semple-Steel bound, as cited in Long-Wang 2025 (original not opened: UNVERIFIED_FROM_MEMORY beyond the citation) <https://arxiv.org/html/2508.15533v1> [inspection: citation only (secondary); checked 2026-10-02]
  - Forte L., van Iersel L., Kelk S., Meuwese R. 'Computational support for case-heavy proofs in mathematical phylogenetics', arXiv:2512.16691 (Dec 2025), preprint (methodological precedent) <https://arxiv.org/abs/2512.16691v1> [inspection: abstract; checked 2026-10-02]

### BHO-10: Certified globally optimal and minimax K-stage (K = 3, 4, 5) single-arm binary-endpoint phase II designs: exact branch-and-bound to verify or beat the PSO / spherical-coordinate designs

- **field**: Biostatistics
- **subfield**: Exact group-sequential / multi-stage clinical-trial design (Simon-type designs, exact binomial operating characteristics)
- **tier**: C
- **tracks**: P, O
- **question**: For standard (p0, p1, alpha, beta) grids, compute provably optimal (min expected sample size under H0) and minimax (min max sample size) K-stage futility designs for K = 3, 4, 5 with exact binomial operating characteristics, and certify global optimality (or exhibit strictly better designs than those found by PSO in Chen's 2025 work and by earlier three-stage tables). Chen states exhaustive search 'quickly become[s] computationally infeasible when the number of stages is three or more' and uses PSO, which gives no optimality certificate.
- **strongest_known_result**: Exact exhaustive search for Simon two-stage designs (classical); published three-stage optimal tables (Ensign et al. 1994; Chen 1997 - UNVERIFIED_FROM_MEMORY) from restricted exhaustive search; PSO reproduces two-stage and some three-stage designs and proposes four/five-stage designs without certificates.
- **why_maybe_unresolved**: Search space grows combinatorially in stage sizes and boundaries; statisticians moved to metaheuristics instead of exact combinatorial optimization; nobody appears to have published certificates of global optimality for K >= 4. OPENNESS_UNCONFIRMED: check Mander-Thompson, Wason, and 2024-2026 'exact multi-stage design' papers.
- **agent_advantage**: Transfer between fields (pattern 6) and discovery-expensive/verification-cheap (pattern 1): a design's exact alpha, power and expected sample size are computed in milliseconds with exact rational binomial arithmetic, so any claimed design can be checked independently. Branch-and-bound with monotonicity bounds on expected sample size and error probabilities (or a MIP/CP-SAT model over boundaries for fixed stage sizes) can prove optimality; this OR technique is rarely used in trial-design statistics.
- **minimal_publishable_improvement**: Certified optimal/minimax tables for K = 3..5 over the standard parameter grid, with any PSO designs shown suboptimal, plus open code; Statistics in Medicine / Pharmaceutical Statistics / Contemporary Clinical Trials Communications methods note.
- **public_data_or_benchmarks**: None needed (exact computation). Benchmarks: published two- and three-stage tables; Chen's R code (to obtain).
- **verification_route**: Two independent evaluators (Python fractions + R with exact binomial sums); exhaustive check on small grids; certificate = B&B log with bounds that an independent script can replay; negative controls (perturbed boundaries must violate constraints or increase EN).
- **required_tools**: Python (fractions/mpmath), C++ for B&B, R for cross-check, OR-Tools CP-SAT optional.
- **compute_scale**: Small-medium: hours to days per (p0,p1) point for K = 5; embarrassingly parallel across the grid.
- **literature_saturation**: Medium: designs literature is large, but certified-global-optimality for K >= 4 appears thin.
- **competition_2024_2026**: Checked 2026-10-02: Chen 2025 PSO abstract; Kelter Jun 2026 (two-stage Bayes factor); no certified K >= 4 search found in a quick search.
- **safety_screen**: PASS
- **ip_notes**: None; design tables are public-domain style methodology.
- **beneficiary**: Trial statisticians designing early-phase single-arm studies (smaller expected sample sizes).
- **likely_venue_type**: Statistics in Medicine, Pharmaceutical Statistics, Statistical Methods in Medical Research (short communication)
- **reasons_to_reject_quickly**: Gains over PSO may be zero (PSO may already find optima), making the paper 'confirmation only'; reviewers may consider K >= 4 single-arm designs of limited practical use.
- **scout_promise**: 4
- **sources**:
  - Chen P.-Y. 'Swarm-Based Search Procedure for Finding Optimal Multi-Stage Designs for Phase II Clinical Trials', abstract, ICSA/CSA 2025 conference (Academia Sinica) <https://www3.stat.sinica.edu.tw/csa2025/dl/1011陳秉洋.pdf> [inspection: full text of the abstract (PDF extracted); checked 2026-10-02]
  - Chen T.T. 'Optimal three-stage designs for phase II cancer clinical trials', Statistics in Medicine 16 (1997) (UNVERIFIED_FROM_MEMORY for author/year/venue; the search result 'An optimal three-stage design for phase II clinical trials' (Ensign et al., Stat Med 1994) was seen only as a title) <https://mdanderson.elsevierpure.com/en/publications/an-optimal-threestage-design-for-phase-ii-clinical-trials> [inspection: snippet (title only); checked 2026-10-02]
  - Kelter R. 'Optimal sequential two-stage Bayes Factor Design for two-arm clinical Phase II Trials with binary Endpoints', arXiv:2606.02410 (June 2026), preprint (shows current interest in exact, simulation-free calibration) <https://arxiv.org/abs/2606.02410> [inspection: abstract; checked 2026-10-02]
  - GBOP2 R package (CRAN; PSO-based Bayesian optimal phase II designs; Chen among authors) <https://cran.r-project.org/web/packages/GBOP2/index.html> [inspection: snippet; checked 2026-10-02]

### BHO-02: Minimum-density minimizers / forward sampling schemes for small (sigma,k,w): extend exact optima beyond Shur's (2,2..5),(4,2) and test the Kille et al. tightness conjecture (k = 1 mod w)

- **field**: Computational biology (sequence algorithms)
- **subfield**: k-mer sampling schemes: minimizers, forward/local schemes, density lower bounds
- **tier**: C (biomed computational; Tier-B-style exact combinatorics)
- **tracks**: P, O
- **question**: (a) Compute exact minimum densities of minimizers and of forward sampling schemes for (sigma,k,w) beyond the published range (Shur 2025: (sigma,k) in {(2,2),(2,3),(2,4),(2,5),(4,2)}, all w>=2), e.g. sigma=2,k=6..8; sigma=4,k=3; sigma=3. (b) Test Conjecture 1 of Kille et al. (2024): for every w and k with k = 1 (mod w) some (w,k)-forward scheme attains the lower bound g_sigma(w,k); find a counterexample or certified constructions for new (sigma,w,k). (c) Open Problem 2 there: quantify the gap between local and forward schemes for small parameters.
- **strongest_known_result**: Lower bound g_sigma(w,k) (Kille et al. 2024), tight in all 40 small ILP-tested cases with k = 1 mod w; mod-minimizer within 1% of the bound for sigma=256 when k = 1 mod w. Exact minimum-density minimizers for (sigma,k) in {(2,2),(2,3),(2,4),(2,5),(4,2)}, all w (Shur 2025). A Jan-2026 bioRxiv preprint targets generating minimum-density minimizers (content not inspected).
- **why_maybe_unresolved**: Search spaces grow as sigma^(k+w) (ILP) or 2^(sigma^k) orders; published exact results stop at tiny parameters. The conjecture is verified only on small cases. Whether the Jan-2026 preprint already extends the range must be checked first.
- **agent_advantage**: Discovery expensive, verification cheap: a given order/scheme's density is computed exactly by enumerating the de Bruijn cycle structure (or by exact rational computation over all windows), and lower bounds come from the closed form. SAT/ILP with symmetry breaking (alphabet permutations, reversal) and incremental solving is engineering, not insight; an agent can sweep parameter grids on 2 cores and GitHub Actions and produce certificates (orders + exact densities, DRAT for infeasibility of 'density < x').
- **minimal_publishable_improvement**: Exact optimal density table for new (sigma,k,w) ranges with certificates, or a counterexample/extended verification of Conjecture 1; WABI/RECOMB-Seq short paper or Bioinformatics application note with released orders.
- **public_data_or_benchmarks**: No data needed (combinatorial). Reference code: GreedyMini (GitHub, Orenstein lab), Groot Koerkamp's minimizers repo (licenses to check; UNVERIFIED_FROM_MEMORY that both are MIT).
- **verification_route**: Independent exact density evaluator (two implementations: window enumeration over sigma^(w+k) strings and cycle-based formula); SAT certificates (DRAT) for optimality claims; rational arithmetic.
- **required_tools**: Python/Rust, CP-SAT or kissat/cadical + drat-trim, sympy for rationals.
- **compute_scale**: Small-medium: hours to days per parameter point; exponential wall soon.
- **literature_saturation**: Medium-high and rising: 5+ papers 2024-2026 from 3-4 groups (Groot Koerkamp, Kille/Treangen, Orenstein, Shur, Marcais/Kingsford).
- **competition_2024_2026**: Checked 2026-10-02: active (Shur arXiv Jun 2025; bioRxiv Jan 2026 'Generating minimum-density minimizers'; WABI 2026 10-minimizers). Must read the Jan 2026 preprint before investing.
- **safety_screen**: PASS
- **ip_notes**: Algorithmic; minimizer schemes used in open-source aligners; low patent relevance.
- **beneficiary**: Genome indexing/alignment tool developers (memory/runtime of k-mer indexes).
- **likely_venue_type**: WABI / RECOMB-Seq / Bioinformatics / Algorithms for Molecular Biology
- **reasons_to_reject_quickly**: Crowded small community already running ILPs; Jan-2026 preprint may already cover the natural next parameter ranges.
- **scout_promise**: 3
- **sources**:
  - Kille B., Groot Koerkamp R., McAdams D., Liu A., Treangen T. 'A near-tight lower bound on the density of forward sampling schemes', Bioinformatics 41(1):btae736 (Dec 2024), peer reviewed <https://pmc.ncbi.nlm.nih.gov/articles/PMC11676336/> [inspection: full text (fetch summary; Conjecture 1 and Open Problems 1-2 quoted); checked 2026-10-02]
  - Shur A. 'On Minimizers of Minimum Density', arXiv:2506.05277 (June 2025), preprint <https://arxiv.org/abs/2506.05277v1> [inspection: abstract; checked 2026-10-02]
  - 'Generating minimum-density minimizers', bioRxiv 10.64898/2026.01.25.701585 (Jan 2026), preprint <https://www.biorxiv.org/content/10.64898/2026.01.25.701585.full.pdf> [inspection: snippet (fetch returned HTTP 429; search snippet only; authors not verified); checked 2026-10-02]
  - Shur A., Tziony I., Orenstein Y. '10-Minimizers: a promising class of constant-space minimizers', WABI 2026, LIPIcs <https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.WABI.2026.5> [inspection: abstract; checked 2026-10-02]

### BHO-03: Settle global structural identifiability for the benchmark models where tools disagree or fail (JAK-STAT 2, A. thaliana, NFkB 1, PK 2, Competition) and extend to a BioModels/ODEbase-wide certified census

- **field**: Systems biology / biostatistics
- **subfield**: A priori structural identifiability of ODE models (differential algebra, Groebner bases)
- **tier**: C
- **tracks**: P, O
- **question**: For the 25-case Rey Barreiro-Villaverde benchmark, give certified global (not just local) identifiability verdicts, with identifiable-function generators, for the cases with no tool consensus (JAK-STAT 2, A. thaliana) or with timeouts/out-of-memory (NFkB 1, PK 2, Competition); then run the same pipeline over all polynomial/rational ODE models in a public curated collection (e.g., ODEbase derived from BioModels) to produce a verified identifiability census.
- **strongest_known_result**: Five tools (SIAN, StructuralIdentifiability.jl, ObservabilityTest, RORC-DF, STRIKE-GOLDD/FISPO) gave no wrong answers in 2023; JAK-STAT 2 and A. thaliana lacked consensus; NFkB 1 caused OOM/timeouts in most tools. Later versions of StructuralIdentifiability.jl (UNVERIFIED_FROM_MEMORY: Pogudin, Ovchinnikov et al. 2023-2024 identifiable-functions algorithm) may have resolved some cases; not yet checked.
- **why_maybe_unresolved**: Global identifiability via differential elimination is doubly exponential in the worst case; tool authors benchmark speed, not certified verdicts on hard cases; no published consolidated 'ground truth' table for the hard benchmark cases (OPENNESS_UNCONFIRMED until the 2024-2026 tool papers are checked).
- **agent_advantage**: Blocked by tedium and scale: running several independent symbolic tools with long time limits, reconciling disagreements, and producing certificates (input-output equations; Groebner bases that can be re-verified; random-point probabilistic checks with explicit error bounds) is exactly agent work. Cross-tool disagreement is itself a reproducibility finding. Verification is cheaper than discovery: a claimed identifiable-function field can be checked by substitution into IO equations.
- **minimal_publishable_improvement**: A certified ground-truth table for the 25 benchmark cases (with resolution of the disputed ones) plus a census over a public model collection; Bioinformatics application note / J. Math. Biol. / SIAM J. Appl. Dyn. Syst. software-validation paper.
- **public_data_or_benchmarks**: Benchmarking_files (GitHub; license not stated, check); BioModels (CC0 for curated models, UNVERIFIED_FROM_MEMORY); ODEbase (UNVERIFIED_FROM_MEMORY).
- **verification_route**: Two independent algorithms (e.g., SIAN-style randomized Groebner vs. IO-equation differential elimination), exact rational arithmetic, reproducible seeds; negative controls with deliberately non-identifiable reparameterizations.
- **required_tools**: Julia (StructuralIdentifiability.jl, SIAN.jl), Maple-free open stack (Singular/msolve, sympy), Python.
- **compute_scale**: Medium: hard cases may need tens of GB RAM; 4-CPU container may be memory-limited; GitHub Actions runners have ~16 GB.
- **literature_saturation**: Medium: active tool-building community (Villaverde, Pogudin, Ovchinnikov, Hong).
- **competition_2024_2026**: Checked 2026-10-02: tutorial arXiv May 2026; no 2025-2026 re-benchmark found in a quick search (not exhaustive).
- **safety_screen**: PASS
- **ip_notes**: Open-source tools; no IP angle.
- **beneficiary**: Systems-biology and pharmacometrics modelers choosing measurable outputs.
- **likely_venue_type**: Bioinformatics (application note), Mathematical Biosciences, J. Symbolic Computation (applications)
- **reasons_to_reject_quickly**: Newer tool versions may already solve all 25 cases in seconds, making the benchmark part trivial; census idea may already exist (check ODEbase papers).
- **scout_promise**: 3
- **sources**:
  - Rey Barreiro X., Villaverde A.F. 'Benchmarking tools for a priori identifiability analysis', Bioinformatics 39(2):btad065 (2023), peer reviewed <https://pmc.ncbi.nlm.nih.gov/articles/PMC9913045/> [inspection: full text (fetch summary); checked 2026-10-02]
  - Benchmarking_files GitHub repository (inputs/outputs for 13 tools, 25 case studies) <https://github.com/Xabo-RB/Benchmarking_files> [inspection: repository landing page; checked 2026-10-02]
  - Alsammani A. 'A Tutorial on Symbolic Structural Identifiability Analysis of ODE Models in Julia', arXiv:2605.18910 (May 2026), preprint <https://arxiv.org/abs/2605.18910> [inspection: abstract; checked 2026-10-02]
  - StructuralIdentifiability.jl documentation (assess_identifiability, find_identifiable_functions) <https://docs.sciml.ai/StructuralIdentifiability/dev/> [inspection: snippet; checked 2026-10-02]

### BHO-04: Kidney exchange: certified optimal values for the instances of the Barkel-Colley-Delorme-Manlove-Pettersson (EJOR 2025/26) 4,320-instance benchmark that no method solved within the time limit

- **field**: Health-care operations
- **subfield**: Kidney exchange programmes (cycle/chain packing ILPs, hierarchical objectives)
- **tier**: C (health-ops bridge; Tier A methods)
- **tracks**: P, O
- **question**: Using the publicly released 4,320-instance KEP benchmark and 49-method results of Barkel et al., identify the instances (large pools, long cycle limit K and chain limit L, altruists) left without a proven optimum by any method, and close them with certified optimal values or tightened dual bounds; publish an instance-status table analogous to MIPLIB 'open/closed'.
- **strongest_known_result**: Branch-and-price with decision-diagram pricing handles long cycles/chains on large realistic instances (Riascos-Alvarez et al., optimization-online; UNVERIFIED_FROM_MEMORY details); the Barkel et al. survey runs 49 cycle/chain models on 4,320 instances (>200k runs) and publishes all instances and implementations under CC BY 4.0.
- **why_maybe_unresolved**: Survey-style time-limited runs typically leave a residue of instances unsolved; nobody has an incentive to close them one by one. OPENNESS_UNCONFIRMED: the count of unsolved instances was not visible in the fetched text; must be read from the web app/results tables before investing.
- **agent_advantage**: Open benchmark instances (pattern 5) with cheap verification: a solution is a set of vertex-disjoint cycles/chains checkable in linear time; an optimality proof is an LP/MIP dual certificate (VIPR) or an exact B&P bound. The agent can run long, per-instance specialised attacks (symmetry reduction, reduced-cost fixing, decomposition by strongly connected components) that time-limited comparative studies do not.
- **minimal_publishable_improvement**: Close a meaningful fraction of open instances with certificates and report what structural feature made them hard; a short EJOR/Optimization Letters note or data paper, or a contribution back to the benchmark.
- **public_data_or_benchmarks**: Glasgow research data 10.5525/gla.researchdata.1878 + Zenodo code 10.5281/zenodo.14905243 (CC BY 4.0 per paper). Synthetic instances; no patient data.
- **verification_route**: Independent feasibility checker (disjointness, K/L limits, arc existence); exact-rational LP dual verification; VIPR for MIP proofs; cross-check against the survey's best values.
- **required_tools**: HiGHS/SCIP, OR-Tools, Python; optionally KidneyExchange.jl (branch-and-price).
- **compute_scale**: Medium: hours per hard instance on 2 cores; GitHub Actions matrix.
- **literature_saturation**: Medium-high: mature exact-methods literature (Glasgow, Porto, Toronto, Lyon groups).
- **competition_2024_2026**: Checked 2026-10-02: survey revised Aug 2025; FPT work Dec 2025; INFORMS JoC 2025 immunosuppressant KEP models; benchmark itself is new so closure race is unlikely yet.
- **safety_screen**: PASS
- **ip_notes**: Matching software for KEPs is open-source in several countries; low IP angle.
- **beneficiary**: KEP operators (UK, Netherlands, Canada, ENCKEP network) and the OR benchmark community.
- **likely_venue_type**: EJOR short communication, Optimization Letters, INFORMS JoC data/benchmark note
- **reasons_to_reject_quickly**: If all 4,320 instances were solved by at least one method, there is nothing to close; then reframe to LP-bound strength or new hierarchical objectives.
- **scout_promise**: 3
- **sources**:
  - Barkel M., Colley R., Delorme M., Manlove D., Pettersson W. 'Operational research approaches and mathematical models for kidney exchange: a literature survey and empirical evaluation', arXiv:2504.04091v2 (Aug 2025), to appear EJOR <https://arxiv.org/html/2504.04091v2> [inspection: full text (HTML; fetch summary; results section partially truncated in fetch); checked 2026-10-02]
  - Instances: University of Glasgow research data 10.5525/gla.researchdata.1878; code: Zenodo 10.5281/zenodo.14905243; web app optimalmatching.com/kep-survey-2025 (CC BY 4.0 per paper) <https://doi.org/10.5525/gla.researchdata.1878> [inspection: metadata (URLs taken from paper; landing pages not opened); checked 2026-10-02]
  - Delorme M., Garcia S., Gondzio J., Kalcsics J., Manlove D., Pettersson W. 'New algorithms for hierarchical optimization in kidney exchange programs', Operations Research 72(4):1654-1673 (2024) <https://ideas.repec.org/a/inm/oropre/v72y2024i4p1654-1673.html> [inspection: snippet; checked 2026-10-02]
  - Banik A., Bhore S., Dey P., Sahu A. 'Kidney Exchange: Faster Parameterized Algorithms and Tighter Lower Bounds', arXiv:2512.24037 (Dec 2025), preprint <https://www.arxiv.org/abs/2512.24037> [inspection: abstract; checked 2026-10-02]

### BHO-05: Nurse rostering benchmarks: close the 8-week INRC-II static instances (about 60% without proven optimum after Legrain-Omer 2024) and the 1-unit gap of Curtois-Qu Instance24

- **field**: Health-care operations
- **subfield**: Nurse rostering / personnel scheduling (branch-and-price, cutting planes)
- **tier**: C (health-ops bridge; Tier A methods)
- **tracks**: P, O
- **question**: (a) Prove optimality (or improve bounds) for the 8-week static INRC-II instances not solved by Legrain and Omer's branch-and-price (they solved all 4-week and 40% of 8-week instances). (b) Settle Curtois-Qu shift-scheduling Instance24 (LB 40,438, UB 40,439 on schedulingbenchmarks.org): either find a 40,438 roster or certify 40,439.
- **strongest_known_result**: All 4-week INRC-II instances and ~40% of 8-week ones solved to optimality (Legrain-Omer 2024). Curtois-Qu instances 1-23 proven optimal; Instance24 gap 1 (40,438 vs 40,439).
- **why_maybe_unresolved**: Weak column-generation bounds on long horizons; 2025 cut papers report improved bounds on selected instances but (from snippet) not full closure. OPENNESS_UNCONFIRMED: post-2024 closures must be checked (Legrain-Omer repository, the MDPI paper, and any 2025-2026 INFORMS/EJOR papers).
- **agent_advantage**: Open benchmark instances with a certified checker culture (Curtois verifies upper bounds). A 1-unit gap is a classic 'discovery expensive, verification cheap' target: an improving roster is checked instantly; an optimality proof needs a long, well-engineered B&P/CP-SAT run with dual certificates, which an agent can run for days with open-source code (NurseScheduler) on GitHub Actions shards.
- **minimal_publishable_improvement**: Closure of several 8-week INRC-II instances with proofs and a characterization of why they were hard; Instance24 settlement as a benchmark update (minor, but recordable on schedulingbenchmarks.org).
- **public_data_or_benchmarks**: INRC-II instances (competition site, public; license not stated, UNVERIFIED_FROM_MEMORY); schedulingbenchmarks.org instances (public, no license statement on page); NurseScheduler code (license to check).
- **verification_route**: Official INRC-II validator for rosters; exact-rational LP bound recomputation from duals; CP-SAT proof logs (DRAT/LRAT via its proof output for pure SAT encodings) as an independent check for Instance24.
- **required_tools**: NurseScheduler (C++), OR-Tools CP-SAT, HiGHS/SCIP.
- **compute_scale**: Medium-high: 8-week instances with up to 120 nurses may need days per instance.
- **literature_saturation**: High for heuristics, medium for exact proofs.
- **competition_2024_2026**: Checked 2026-10-02: Legrain-Omer IJOC 2024; MDPI Systems 2025 cuts paper; no 2026 closure report found in a quick search.
- **safety_screen**: PASS
- **ip_notes**: Commercial rostering vendors exist; benchmark-closure results are not patentable.
- **beneficiary**: Hospital nurse-rostering practitioners; personnel-scheduling OR community.
- **likely_venue_type**: J. Scheduling / EJOR short note; PATAT proceedings; benchmark-site update
- **reasons_to_reject_quickly**: Crowded heuristic community; the long-horizon instances may be out of reach with 4 CPUs; Instance24 may have been closed since the page was last updated (page undated).
- **scout_promise**: 3
- **sources**:
  - Legrain A., Omer J. 'A dedicated pricing algorithm to solve a large family of nurse scheduling problems with branch-and-price', INFORMS J. Computing 36(4):1108-1128 (2024); GERAD G-2023-02 <https://www.gerad.ca/en/papers/G-2023-02> [inspection: abstract; checked 2026-10-02]
  - Curtois T. 'Shift scheduling benchmark instances' (schedulingbenchmarks.org NRP page; Instance1-24 with best LB/UB) <https://www.schedulingbenchmarks.org/nrp/> [inspection: full page; checked 2026-10-02]
  - MDPI Systems 13(9):745 (2025) paper on cutting planes (SRC, CG rank-1, {0,1/2}-cuts) for branch-and-price nurse rostering on INRC-I/II <https://www.mdpi.com/2079-8954/13/9/745> [inspection: snippet (HTTP 403 on fetch; authors/title not verified); checked 2026-10-02]
  - NurseScheduler open-source code (wssuite, Legrain-Omer branch-and-price) <https://github.com/wssuite/NurseScheduler> [inspection: snippet; checked 2026-10-02]

### BHO-07: Reaction network theory: certified classification of Hopf/Bautin/oscillation capacity for the next-smallest bimolecular mass-action networks ((3,5,3) or (4,4,3)) and the 19 'Hopf-ruled-out-but-imaginary-eigenvalue' (3,4,3) networks

- **field**: Mathematical/systems biology
- **subfield**: Chemical reaction network theory (CRNT): bifurcations of small mass-action networks
- **tier**: C
- **tracks**: P, O
- **question**: Banaji-Boros (Nonlinearity 2023) fully classified bimolecular 3-species 4-reaction networks: 86 of 6486 (up to dynamical equivalence) admit nondegenerate Hopf bifurcation. Open directions stated in the paper: (i) the 19 (3,4,3) networks where nondegenerate Hopf is ruled out but purely imaginary eigenvalues and degenerate periodic orbits occur 'will be examined further in future work'; (ii) beyond inheritance from subnetworks (264 (4,4,3) networks inherit Hopf), larger classes are deferred to future work. Target: an exhaustive, certified classification of a next class (e.g., (3,5,3) bimolecular or (4,4,3)) for Hopf, Bautin (two limit cycles) and coexistence of stable cycle with stable equilibrium.
- **strongest_known_result**: Complete classification of bimolecular (3,4,3) networks for Hopf capacity; 54 supercritical, 25 with Bautin, 31 with two periodic orbits, 29 with stable orbit + stable equilibrium; inheritance theory yields many larger networks; planar quadratic few-reaction networks classified (2024).
- **why_maybe_unresolved**: The next classes have orders of magnitude more networks; each requires symbolic Hopf conditions (Hurwitz determinants on positive orthant) and first Lyapunov coefficient sign analysis. The authors defer these explicitly. OPENNESS_UNCONFIRMED for the exact class chosen: the 2026 Banaji paper on fold/cusp computation and any Boros-Hofbauer 2025-2026 papers must be checked.
- **agent_advantage**: Blocked by scale and tedium (pattern 2): enumeration of networks up to isomorphism and dynamical equivalence, then per-network symbolic tests (positivity certificates of polynomials on the orthant via Positivstellensatz/SOS, all-positive-coefficient arguments, or explicit witness parameter values). Positive claims are cheap to verify (explicit rate constants + numerical continuation + exact Lyapunov coefficient sign); negative claims need certificates (e.g., a polynomial identity with only positive terms, as in the paper's det(J^2+I) argument) which can be checked exactly in sympy.
- **minimal_publishable_improvement**: A complete certified census of one next class, with machine-checkable certificates for every 'no Hopf' verdict and witnesses for every 'Hopf' verdict; J. Math. Biol. / SIAM J. Appl. Dyn. Syst. / Bull. Math. Biol.
- **public_data_or_benchmarks**: No data; network enumeration is self-generated. Existing (3,4,3) list in the paper's Appendix B serves as a regression test.
- **verification_route**: Reproduce the 86/6486 count first (baseline); two independent pipelines (sympy + Singular/msolve); exact certificates; numerical continuation (e.g., via a Python continuation package) only as corroboration.
- **required_tools**: Python, sympy, Singular or msolve, an SOS/LP solver for positivity certificates.
- **compute_scale**: Medium: tens of thousands of networks x symbolic checks; parallelizable on Actions.
- **literature_saturation**: Low-medium: essentially one active group (Banaji, Boros, Hofbauer) plus Feliu, Shiu, Conradi on multistationarity.
- **competition_2024_2026**: Checked 2026-10-02: active group with papers 2024, 2025, 2026 (arXiv:2609.07265, Sep 2026); risk they are doing the next class now.
- **safety_screen**: PASS
- **ip_notes**: Pure mathematics; none.
- **beneficiary**: Mathematical/systems biologists modeling biochemical oscillators; synthetic-biology circuit designers (indirectly).
- **likely_venue_type**: Journal of Mathematical Biology, SIAM J. Applied Dynamical Systems, Bulletin of Mathematical Biology
- **reasons_to_reject_quickly**: Collision risk with the Banaji-Boros-Hofbauer program; Bautin/Lyapunov-coefficient analysis may require insight not just enumeration; domain-expert co-author needed.
- **scout_promise**: 3
- **sources**:
  - Banaji M., Boros B. 'The smallest bimolecular mass action reaction networks admitting Andronov-Hopf bifurcation', Nonlinearity 36:1398 (2023); arXiv:2207.04971 <https://arxiv.org/pdf/2207.04971.pdf> [inspection: full text (PDF text extracted; Remark 4.8 and Section 8 read); checked 2026-10-02]
  - Banaji M. arXiv author listing: Banaji-Boros-Hofbauer 'Oscillations in three-reaction quadratic mass-action systems' (arXiv:2304.02303, Stud. Appl. Math. 2024); 'The inheritance of local bifurcations in mass action networks' (arXiv:2312.12897, J. Nonlinear Sci. 2025); 'Bifurcations in planar, quadratic mass-action networks with few reactions and low molecularity' (arXiv:2406.13451, Nonlinear Dyn.); Banaji 'On the computation of fold and cusp bifurcations in mass action networks via dual equations' (arXiv:2609.07265, 2026) <https://arxiv.org/a/banaji_m_1.html> [inspection: metadata (listing only); checked 2026-10-02]

### BHO-08: Platelet (perishable) inventory MDPs: exact optimal policies and certified optimality gaps for the published ADP benchmark scenarios beyond m = 3 shelf-life days

- **field**: Health-care operations
- **subfield**: Blood-product supply chain; perishable inventory MDPs (value iteration, information relaxation)
- **tier**: C (health-ops bridge; Tier A methods)
- **tracks**: P, O
- **question**: Abouee-Mehrizi, Mirjalili and Sarhangian solve the platelet MDP exactly only for maximum shelf life m = 3 and, for m = 5 (7 x 21^4 = 1.36M states per period-of-week), benchmark their ADP policy only against information-relaxation lower bounds; m = 8 only against myopic policies. Compute exact optimal policies (CPU-only, sparse/vectorized value iteration with action-elimination and certified Bellman-residual stopping) for their m = 5 (and m = 6 if feasible) scenarios and report the true optimality gaps of ADP, the myopic policy and the information-relaxation bounds; test the (s,S,S(x)) structural claims numerically on these instances.
- **strongest_known_result**: Exact VI at m = 3; ADP policies with information-relaxation bounds at m = 5; GPU VI handles >16M-state scenarios from three other studies (Farrington et al.).
- **why_maybe_unresolved**: Authors judged m = 5 exact VI too expensive in their setting; Farrington et al. solved other papers' scenarios, not (to be checked) the Abouee-Mehrizi m = 5 instance. OPENNESS_UNCONFIRMED: check Farrington's thesis and 2024-2026 follow-ups for this instance.
- **agent_advantage**: Computation stopped early (pattern 3) and unreproduced computational claims (pattern 4): with public code and data (CC BY 4.0), an agent can re-run the ADP baseline, then compute exact optima with careful CPU engineering (state aggregation by symmetry is not available, but 1.36M x 7 states with vectorized transitions fits in RAM). Verification: Bellman residual bounds give certified epsilon-optimality; an independent simulator gives policy cost CIs.
- **minimal_publishable_improvement**: A reproducibility-plus-exact-benchmark note: true optimality gaps of ADP/myopic policies on published instances, and whether the information-relaxation bound is tight; IJOC/OR Letters/HCMS short paper or a contribution to the authors' repository.
- **public_data_or_benchmarks**: Authors' GitHub code and data (CC BY 4.0 per arXiv header; repository license to be confirmed); hospital demand data in the repo is described as data used in the paper (check whether aggregated/de-identified and redistributable).
- **verification_route**: Two VI implementations (numpy and numba/C++), certified epsilon-optimality from span-seminorm bounds, discrete-event simulation of the resulting policy with CRN against ADP.
- **required_tools**: Python (numpy, numba), optionally JAX on CPU.
- **compute_scale**: Medium: m = 5 tens of millions of state-action evaluations per sweep - hours on 2 cores; m = 6 (~28.6M states/period) borderline.
- **literature_saturation**: Medium: active perishable-inventory/blood supply chain literature.
- **competition_2024_2026**: Checked 2026-10-02: IJOC publication 2024-2025; Farrington et al. Ann. OR 2025. No specific m = 5 exact solution found in quick search.
- **safety_screen**: PASS
- **ip_notes**: Low; policy algorithms are academic.
- **beneficiary**: Hospital blood banks and blood centres (reduced wastage/shortage) - as a modeling benchmark, not an operational recommendation.
- **likely_venue_type**: INFORMS J. Computing (reproducibility), Operations Research Letters, Health Care Management Science
- **reasons_to_reject_quickly**: May be a minor computational note; Farrington-style GPU work may already cover it; the incremental insight (ADP gap) may be small.
- **scout_promise**: 3
- **sources**:
  - Abouee-Mehrizi H., Mirjalili M., Sarhangian V. 'Platelet Inventory Management with Approximate Dynamic Programming', arXiv:2307.09395v2 (Feb 2025); INFORMS J. Computing (ijoc.2023.0245), peer reviewed <https://arxiv.org/html/2307.09395v2> [inspection: full text (HTML; fetch summary); checked 2026-10-02]
  - Farrington J., Li K., Wong W.K., Utley M. 'Going faster to see further: GPU-accelerated value iteration and simulation for perishable inventory control using JAX', arXiv:2303.10672; Annals of Operations Research (2025) <https://www.arxiv.org/abs/2303.10672> [inspection: abstract (via search snippet + listing); checked 2026-10-02]
  - 'Managing hospital platelet inventory with mid-cycle expedited replenishments and returns' (structure (s,S,S(x)) result) <https://academicnewsletter.sufe.edu.cn/info/378076> [inspection: snippet; checked 2026-10-02]

### BHO-11: RNA inverse folding: settle the designability status of the residual Eterna100 targets under ViennaRNA 2 (19 heuristically unsolvable vs 18 proven undesignable) and extend certified (un)designability to natural ArchiveII structures

- **field**: Computational biology (RNA)
- **subfield**: RNA secondary-structure design / designability under the Turner 2004 nearest-neighbour model
- **tier**: C
- **tracks**: P, O
- **question**: Koodli et al. (bioRxiv, v. March 2025) report 19 Eterna100-V1 targets unsolvable under Vienna 2 (NEMO failed in 10 x 24 h runs), but this is heuristic evidence only. Zhou-Tang-Mathews-Huang (arXiv:2402.17206v4) prove 18 Eterna100 puzzles undesignable under the uMFE criterion via minimal undesignable motifs (RIGENDE had 16). Target: (i) identify which of the 19 (or any other Eterna100 target) has neither a design nor an undesignability proof under Vienna 2 uMFE, and settle it by either an explicit sequence (checked by RNAfold) or a rival-structure/motif certificate (checked exactly in integer energy units); (ii) also settle status under the non-unique MFE criterion and for the Eterna100-V2 set under other engines; (iii) scale certified classification to ArchiveII natural structures where motif search 'does not guarantee' a verdict.
- **strongest_known_result**: Eterna100-V1 fully solved under Vienna 1 (desiRNA, Montparnasse). Under Vienna 2: 19 targets resisted heuristics; 18 proven uMFE-undesignable with 24 minimal undesignable motifs; 331 minimal undesignable motifs found in ArchiveII natural structures.
- **why_maybe_unresolved**: Proof methods are sound but incomplete (rival search may fail); design heuristics are incomplete. The 19-vs-18 discrepancy suggests at least one target is unresolved, unless resolved in the 2025-2026 Huang-group papers (OPENNESS_UNCONFIRMED: must read Table 4 of 2402.17206 and 2602.13610 in full and cross-match puzzle names).
- **agent_advantage**: Discovery expensive, verification cheap in both directions: a design is verified by one RNAfold call (uMFE uniqueness via subopt within 0 kcal/mol); an undesignability certificate is a rival structure/motif with an exact (integer dcal/mol) energy inequality that holds for every sequence assignment of the motif's positions, checkable by exhaustive enumeration of the motif's few free nucleotides. An agent can combine exhaustive motif-local enumeration, SAT/ILP over nearest-neighbour energy terms, and long design runs on CI.
- **minimal_publishable_improvement**: Complete certified status table for Eterna100 (V1 targets and V2) under Vienna 2 with every verdict backed by a certificate, plus resolution of the residual case(s); Bioinformatics / RECOMB / WABI short paper.
- **public_data_or_benchmarks**: Eterna100 V1/V2 (GitHub, CC BY 4.0 per preprint licence statement - check repo); ArchiveII (public; licence to check); ViennaRNA (free, own licence permitting academic use - UNVERIFIED_FROM_MEMORY).
- **verification_route**: RNAfold/RNAsubopt independent check of designs with fixed ViennaRNA version and parameter file hash; independent re-implementation of loop energies for motif certificates; exhaustive check of every sequence on motif positions.
- **required_tools**: ViennaRNA (Python bindings), Python, SAT/ILP solver.
- **compute_scale**: Small-medium.
- **literature_saturation**: Medium-high: very active (Huang group papers 2024-2026; Das lab; Cazenave; desiRNA).
- **competition_2024_2026**: Checked 2026-10-02: Zhou et al. Feb/Apr 2026 probabilistic designability; Montparnasse 2025. High collision risk with Huang group.
- **safety_screen**: PASS
- **ip_notes**: RNA design tools have some commercial interest (RNA therapeutics) but benchmark results are not patentable.
- **beneficiary**: RNA design algorithm developers; benchmark curators (Eterna).
- **likely_venue_type**: Bioinformatics, RECOMB/WABI, NAR Genomics and Bioinformatics
- **reasons_to_reject_quickly**: The residual case may already be closed in 2025-2026 papers; Huang group likely to finish the census themselves.
- **scout_promise**: 3
- **sources**:
  - Koodli R.V., Rudolfs B., Romano J., Wayment-Steele H.K., Dunlap W.A., Eterna Participants, Das R. 'Redesigning the Eterna100 for the Vienna 2 folding engine', bioRxiv 10.1101/2021.08.26.457839 (version posted 1 March 2025), CC BY 4.0 preprint <https://daslab.stanford.edu/assets/pdfs/Koodli_et_al_Eterna100V2_bioRxiv_2025.pdf> [inspection: full text (PDF text extracted; Results and Methods read); checked 2026-10-02]
  - Zhou T., Tang W.Y., Mathews D.H., Huang L. 'Undesignable RNA structure identification via rival structure generation and structure decomposition' / motif-level undesignability paper, arXiv:2402.17206 (v4), preprint (later version may be peer reviewed: not checked) <https://arxiv.org/html/2402.17206v4> [inspection: full text (HTML downloaded and searched for key statements); checked 2026-10-02]
  - Zhou T., Mathews D.H., Huang L. 'Probabilistic RNA Designability via Interpretable Ensemble Approximation and Dynamic Decomposition', arXiv:2602.13610 (Feb 2026, rev. Apr 2026), preprint <https://www.arxiv.org/abs/2602.13610> [inspection: abstract; checked 2026-10-02]
  - Eterna100 V1/V2 benchmark repository <https://github.com/eternagame/eterna100-benchmarking> [inspection: metadata (URL from Koodli et al.; not opened); checked 2026-10-02]
  - Paris-Dauphine news: Cazenave's Montparnasse algorithm solved all Eterna100 (V1) <https://dauphine.psl.eu/dauphine/media-et-communication/article/tristan-cazenave-resout-un-defi-mondial-en-conception-darn-grace-a-lia> [inspection: snippet; checked 2026-10-02]

### BHO-12: Pre-registered meta-reproducibility audit of published FAERS disproportionality signals: how often do reported ROR/PRR signals survive independent, transparent deduplication and drug-name normalization?

- **field**: Pharmacovigilance / biostatistics
- **subfield**: Spontaneous-report disproportionality analysis (FAERS), research reproducibility
- **tier**: C
- **tracks**: P, O
- **question**: Sample (by a pre-registered, random rule) recent (2023-2026) published FAERS disproportionality papers that report specific drug-event ROR/PRR/IC values; re-compute every reported signal from the public FAERS quarterly files under two or more independent, documented pipelines (case-level deduplication per FDA guidance; RxNorm-normalized active ingredient; MedDRA PT/SMQ as stated); quantify agreement (case counts, ROR ratios, threshold crossings) and identify which undocumented analytic choices drive divergence. This is a reproducibility study, not a safety assessment of any drug.
- **strongest_known_result**: READUS-PV (2024) gives reporting standards; commentaries document exponential growth of FAERS disproportionality papers with transparency problems; single-paper replications exist (faers package 2026 replicated two studies). No large, pre-registered, multi-pipeline reproducibility audit of published FAERS signals was found in this quick search (OPENNESS_UNCONFIRMED).
- **why_maybe_unresolved**: Tedious: needs a full FAERS ETL with deduplication, drug-name normalization and per-paper re-specification; academics have little incentive; industry PV groups do this internally.
- **agent_advantage**: Blocked by tedium and scale (pattern 2) and unreproduced computational claims (pattern 4): an agent can build a fully scripted pipeline, extract signal specifications from dozens of papers, and re-run each one deterministically, with the analysis plan committed before outcomes are computed (brief §11 pre-registration). Verification is cheap per signal (2x2 table recomputation); the contribution is scale plus transparency.
- **minimal_publishable_improvement**: A pre-registered audit of >= 50 published signals with agreement statistics and a released open pipeline; Drug Safety / Pharmacoepidemiology and Drug Safety / BMJ Open methods-research paper (needs a pharmacovigilance co-author).
- **public_data_or_benchmarks**: FAERS quarterly data extract files (FDA, public; US government work) and openFDA drug/event API (public; openFDA terms of service; data CC0-like per openFDA - UNVERIFIED_FROM_MEMORY). MedDRA is licensed (free for academic/non-commercial via MSSO subscription? - must check; FAERS files contain MedDRA PT text so PT-level work may avoid the licence, SMQs may not). No credentials or DUA for FAERS.
- **verification_route**: Pre-registration commit; two independent pipelines (Python and the R 'faers' package); negative controls (drug-event pairs with no expected association); permutation of drug labels; report effect sizes with CIs; multiple-comparison handling; explicit statement that disproportionality is hypothesis-generating only.
- **required_tools**: Python (pandas, duckdb), R (faers Bioconductor package for cross-check), RxNorm (NLM, free UMLS-free RxNorm files - RxNorm full release requires UMLS licence; the 'RxNorm current prescribable content' subset does not - UNVERIFIED_FROM_MEMORY).
- **compute_scale**: Medium: FAERS full history tens of GB; DuckDB on 2 cores feasible; ~17 GB peak RAM reported for the R package on one year.
- **literature_saturation**: High for individual FAERS papers; low for systematic reproducibility audits.
- **competition_2024_2026**: Checked 2026-10-02: READUS-PV 2024; Hammad et al. Apr 2025; faers package Mar 2026. No large audit found in quick search.
- **safety_screen**: PASS
- **ip_notes**: None; pipeline code open source. Must not publish individual case narratives; FAERS data are de-identified public releases (no re-identification attempted).
- **beneficiary**: Pharmacovigilance researchers, journal editors and regulators assessing the reliability of published signals.
- **likely_venue_type**: Drug Safety, Pharmacoepidemiology and Drug Safety, BMJ Open, Clinical Pharmacology & Therapeutics (methods/reproducibility)
- **reasons_to_reject_quickly**: MedDRA/RxNorm licensing constraints; heavy domain dependency; papers may under-specify methods so badly that re-specification is ambiguous (which is itself a finding, but weakens the comparison); requires a domain co-author for publication.
- **scout_promise**: 3
- **sources**:
  - Hammad T.A., Naylor M., Ely D.M., Davies S. 'Exploring the complexities of disproportionality analysis in pharmacovigilance: reflections on the READUS-PV guideline and a call to action', Front. Pharmacol. 16:1573353 (Apr 2025), CC BY, peer reviewed perspective <https://www.frontiersin.org/journals/pharmacology/articles/10.3389/fphar.2025.1573353/pdf> [inspection: full text (PDF text extracted; header and key passages); checked 2026-10-02]
  - Wang Z., Peng Y., Zhou J.-G., et al. 'faers: A High-Fidelity Framework and R/Bioconductor Package for Precision Adverse Event Surveillance', medRxiv 10.64898/2026.03.26.26349444 (Mar 2026), preprint - replicated only two published studies; e.g. 212 vs 295 cases after deduplication <https://www.medrxiv.org/content/10.64898/2026.03.26.26349444v1.full> [inspection: full text (fetch summary); checked 2026-10-02]
  - Khaleel M.A. et al. 'A Standardized Dataset of a Spontaneous Adverse Event Reporting System' (Healthcare/2022; PMC8954498) - states different cleaning strategies can materially change results (UNVERIFIED_FROM_MEMORY for authors/venue) <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8954498/> [inspection: snippet; checked 2026-10-02]
  - READUS-PV guideline (Drug Safety 2024, doi 10.1007/s40264-024-01421-9) - reporting guideline for disproportionality analyses <https://dx.doi.org/10.1007/s40264-024-01421-9> [inspection: metadata (publisher page behind redirect/login; DOI resolved only); checked 2026-10-02]

### BHO-13: Home health care routing and scheduling (HHCRSP): certified optima / lower bounds for the open Mankowska et al. (2014) benchmark instances and the 2025 unified-framework instances

- **field**: Health-care operations
- **subfield**: Home health care routing and scheduling with synchronization/precedence (VRPTW with temporal dependencies)
- **tier**: C (health-ops bridge; Tier A methods)
- **tracks**: P, O
- **question**: For the widely used Mankowska-Meisel-Bierwirth (2014) HHCRSP benchmark (and the newer instance sets with validator infrastructure from the Uniud 'unified framework' paper and Reula et al. EJOR 2025), determine which instances still lack proven optima and close them (exact B&P/B&C or CP-SAT with synchronization handling), publishing certified bounds.
- **strongest_known_result**: Reula et al. (2025) MILP proves more optima and stronger bounds than prior formulations on the benchmark; metaheuristics dominate for upper bounds (2006-2024 review).
- **why_maybe_unresolved**: Synchronization/precedence constraints break standard VRP decompositions; most literature is heuristic. OPENNESS_UNCONFIRMED: the per-instance open list must be extracted from Reula et al. tables and the Uniud framework's leaderboard (if any).
- **agent_advantage**: Open benchmark instances (pattern 5) with cheap verification (route feasibility and synchronization checks in linear time). An agent can implement and combine formulations (Reula MILP, time-indexed CP-SAT, B&P with synchronization branching), run long per-instance attacks, and publish dual certificates; the 2025 validator infrastructure lowers the entry cost.
- **minimal_publishable_improvement**: Closure of a set of open instances with certificates and an ablation of what made them solvable; EJOR/Computers & OR short note or Health Care Management Science.
- **public_data_or_benchmarks**: Mankowska instances (publicly distributed by the authors; licence to check); Uniud framework instances and validator (licence to check). Synthetic data, no patients.
- **verification_route**: Independent feasibility/objective checker; exact LP dual recomputation; VIPR certificate where possible; agreement with exact solver on small instances.
- **required_tools**: OR-Tools CP-SAT, HiGHS/SCIP, Python.
- **compute_scale**: Medium.
- **literature_saturation**: Medium-high (many heuristic papers; fewer exact).
- **competition_2024_2026**: Checked 2026-10-02: EJOR 2025 exact formulation paper; Uniud framework (2024-2025); nested B&P arXiv 2024.
- **safety_screen**: PASS
- **ip_notes**: Commercial home-care scheduling vendors exist; benchmark results not patentable.
- **beneficiary**: Home-care providers and the HHC OR community.
- **likely_venue_type**: EJOR, Computers & Operations Research, Health Care Management Science, OR Spectrum
- **reasons_to_reject_quickly**: If remaining open instances are the large ones (e.g., 300 patients), exact closure may be infeasible with 4 CPUs; overlaps in method with BHO-01/BHO-05 (pick at most one health timetabling/routing benchmark-closure project).
- **scout_promise**: 2
- **sources**:
  - Reula M., Parreno-Torres C., Lamas-Fernandez C., Martinez-Sykora A. 'A flexible mathematical model for Home Health Care Problems', EJOR 327(3):791-807 (2025), doi 10.1016/j.ejor.2025.05.055 - proves 'a larger number of optimal solutions and stronger lower bounds' on benchmark instances (implying not all are closed) <https://ideas.repec.org/a/eee/ejores/v327y2025i3p791-807.html> [inspection: abstract; checked 2026-10-02]
  - University of Udine repository record: unified framework extending Mankowska et al. (2014) with new instance generator, real-world features, and solution-validation infrastructure (authors/title not captured in fetch) <https://air.uniud.it/handle/11390/1321406> [inspection: abstract (landing page); checked 2026-10-02]
  - 'Robust Routing and Scheduling of Home Healthcare Workers: A Nested Branch-and-Price Approach', arXiv:2407.06215 (2024), preprint <https://arxiv.org/pdf/2407.06215> [inspection: snippet; checked 2026-10-02]
  - Mankowska D.S., Meisel F., Bierwirth C. 'The home health care routing and scheduling problem with interdependent services', Health Care Management Science 17 (2014) (UNVERIFIED_FROM_MEMORY; not opened) <https://ideas.repec.org/a/eee/ejores/v327y2025i3p791-807.html> [inspection: citation only (secondary, via Reula et al. abstract); checked 2026-10-02]

