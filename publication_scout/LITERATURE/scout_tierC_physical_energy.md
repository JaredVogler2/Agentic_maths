# Scout report: Tier C physical sciences, chemistry, materials, energy systems, transportation, reliability

Scout: tierC_physical_energy (prefix TCPE). Date: 2026-10-02. Phase-1 discovery scout (brief §5-§7).
All leads are LEAD / OPENNESS_UNCONFIRMED unless stated. Nothing here is a result. Items marked UNVERIFIED_FROM_MEMORY were recalled, not re-read.

## Ranked summary

| rank | id | promise | tracks | title | safety |
|---|---|---|---|---|---|
| 1 | TCPE-01 | 4 | P | Real equilibria of small Kuramoto / lossless power-flow systems: can the Baillieul-Byrnes bound C(2n-2,n-1) = 14 be attained by real equilibria for n = 4 oscillators with arbitrary (non-uniform) coupling? | PASS |
| 2 | TCPE-03 | 4 | P,O | Water distribution network design benchmarks (foss_poly_1, pescara, modena; also balerma): close the remaining global-optimality gaps with certified lower bounds | PASS |
| 3 | TCPE-05 | 4 | P,O | Connelly's conjecture for ternary triangulated disc packings: decide the 72 open radius triplets (of 149 applicable cases) by finding denser non-triangulated packings or by interval-arithmetic density-redistribution proofs | PASS |
| 4 | TCPE-08 | 4 | P | Critical connectivity of Kuramoto networks (power-grid/oscillator synchronization): raise the lower bound mu_c >= 11/16 by constructing denser graphs with certified stable non-synchronous equilibria (gap now [0.6875, 3/4 - eta]) | PASS |
| 5 | TCPE-04 | 3 | P,O | Certified global minimum of the 7-atom (and 8-atom) Lennard-Jones cluster by rigorous interval branch-and-bound (deterministic proofs currently stop at N = 6) | PASS |
| 6 | TCPE-06 | 3 | P | Residual entropy of ice: certified two-sided enclosures of W for ice Ih and Ic (rigorous transfer-matrix bounds), as a rigorous complement to the open S_h = S_c question | PASS |
| 7 | TCPE-07 | 3 | P,O | Carr-Wang-Ye conjecture on the minimum Clar number of fullerenes, C(G) >= (v-20)/10: exhaustive certified verification over all fullerene isomers to the largest feasible v, extremal-structure classification, or a counterexample | PASS |
| 8 | TCPE-09 | 3 | P,O,I | Distribution-network reconfiguration (DNR) benchmarks (33/69/84/119/136/417/880-bus): certified global optima under the exact AC branch-flow model and an audit of literature-reported 'optimal' loss values | PASS |
| 9 | TCPE-10 | 3 | P,O | Fully rigorous (interval-verified, assumption-free) lower bounds for few-electron atomic ground-state energies (He, Li-like ions) at ppm-level accuracy via Lehmann-Goerisch + homotopy eigenvalue bounds | PASS |
| 10 | TCPE-11 | 3 | P,O | Crystal structure prediction with optimality guarantees: extend the integer-programming CSP certificates (Gusev et al., Nature 2023) with symmetry-reduced formulations, open solvers and rigorous discrete-to-continuous energy gap bounds to new compositions | PASS |
| 11 | TCPE-02 | 2 | P,O | PESPlib periodic timetabling (railway/bus): improve certified DUAL bounds on the 23 open instances (all still have 30-50% gaps) | PASS |
| 12 | TCPE-12 | 2 | P,O | PGLib-OPF v23.07: a certified global-optimality table for the small/medium AC-OPF instances (rigorous lower-bound certificates + interval-verified AC feasibility), resolving inconsistent gap reports such as case14_ieee_sad | PASS |
| 13 | TCPE-13 | 2 | P | Thomson problem for N = 7 electrons: computer-assisted proof that the pentagonal bipyramid is the global Coulomb-energy minimizer (rigorous results stop at N = 5, 6, 12) | PASS |
| - | TCPE-R1 | - | - | (rejected) | REJECTED_SAFETY: performance-oriented structure prediction/optimization of energetic (explosive) materials considered as a CSP extension; weapons-adjacent, no further work. |

Counts: 13 PASS leads, 1 REJECTED_SAFETY.

## TCPE-01: Real equilibria of small Kuramoto / lossless power-flow systems: can the Baillieul-Byrnes bound C(2n-2,n-1) = 14 be attained by real equilibria for n = 4 oscillators with arbitrary (non-uniform) coupling?

**field**: Energy systems / nonlinear dynamics (power-grid synchronization)

**subfield**: Real algebraic geometry of Kuramoto and power-flow equations; certified homotopy continuation

**tier**: C

**tracks**: P

**question**: For the Kuramoto model on the complete graph with n = 4 oscillators and arbitrary symmetric positive couplings k_ij and natural frequencies, does there exist a parameter choice with 14 = C(6,3) distinct real equilibria (modulo global phase shift)? If not, what is the maximum (12? 10?). Companion: the 4-bus lossless power-flow conjecture (at most 16 real of 20 complex solutions, Molzahn-Mehta-Niemerg). Note: for UNIFORM coupling the maximum 10 is stated by Bernal et al. (J. Symbolic Comput. 2023) and Xin et al. (ACC 2016), so the uniform case is not the target.

**strongest_known_result**: Complex bound C(2n-2,n-1) (Baillieul-Byrnes 1982), attained over C generically; sharp over R for n = 2, 3. Uniform coupling n = 4: max 10 real (Xin et al. 2016; restated Bernal et al. 2023). Arbitrary coupling n = 4: open whether 14 (or 12) real equilibria are attainable (Coss et al. 2017, Question 5.1 of Baillieul-Byrnes). Semantic Scholar forward citations of Coss et al. (25 papers, checked 2026-10-02) show no title claiming resolution.

**why_maybe_unresolved**: Search for parameters maximizing the number of real roots is a non-smooth, high-dimensional search (6 couplings + 3 frequencies after normalization); published work used coarse grids or rank-one coupling restrictions. Proving an upper bound below 14 needs a real-algebraic argument (discriminant/Sturm/CAD) that is heavy but finite-dimensional.

**agent_advantage**: Pattern 1 (discovery expensive, verification cheap) plus pattern 6 (transfer). A positive answer (14 real equilibria for some rational parameters) is a finite certificate: exact rational parameters plus 14 interval boxes each certified by Krawczyk/alpha-theory to contain a unique real root, checkable in seconds. Finding it is a black-box optimization over ~9 parameters that an agent can run with homotopy continuation (HomotopyContinuation.jl / Bertini-like) plus evolutionary search, in the style of real-root maximization ('Khovanskii/ real fewnomial' searches). A negative answer for the uniform-coupling n=4 case (max = 10) is a 3-parameter real algebraic problem amenable to cylindrical algebraic decomposition or discriminant-variety computation with certified sampling, which is tedious but within reach.

**minimal_publishable_improvement**: An explicit certified rational parameter point with more than 10 (ideally 14) real equilibria for n = 4 arbitrary coupling, or a certified proof that the maximum with arbitrary coupling is < 14; same for the 4-bus 16-of-20 power-flow conjecture; extension to n = 5 (bound 70).

**public_data_or_benchmarks**: No data needed; equations are standard. Tools open-source (HomotopyContinuation.jl MIT; msolve GPL; alphaCertified BSD-like).

**verification_route**: Exact rational parameters; interval Newton/Krawczyk certificates for each real root plus a certified count of all complex roots (monodromy + trace test or Groebner basis over Q with msolve real-root isolation) to exclude duplicates. For impossibility: CAD / discriminant decomposition with exact sample points, second implementation in another CAS.

**required_tools**: Julia HomotopyContinuation.jl, msolve or Singular, python-flint/arb for interval checks, CMA-ES

**compute_scale**: Low: each solve of a 4-oscillator system takes milliseconds; 1e6-1e7 parameter evaluations per day on 2 cores. Impossibility proof could be heavier (CAD in 3 parameters is feasible).

**literature_saturation**: Moderate-low: small community (Molzahn, Hauenstein, Chen, Lindberg, Mehta). Question explicitly listed open as of 2017; no resolution found in 2024-2026 searches.

**competition_2024_2026**: Semantic Scholar forward citations of arXiv:1705.06568 checked 2026-10-02: 2024-2026 citers are about synchronization definitions, subdivision datasets, numerical elimination; none claims resolution. OPENNESS_UNCONFIRMED until the 2016-2018 Molzahn/Mehta power-flow papers' citers are also checked.

**safety_screen**: PASS

**ip_notes**: Pure mathematics/power-systems theory; no IP angle.

**beneficiary**: Power-system stability analysts (number of operating points / synchronization states), nonlinear algebra community.

**likely_venue_type**: SIAM J. Applied Algebra and Geometry, Chaos, IEEE Trans. Power Systems letters, ISSAC-type venues

**reasons_to_reject_quickly**: If a forward-citation check reveals the question was settled (e.g., in a Lindberg/Chen paper on real Kuramoto counts after 2018); answer might be 'no 14' with a proof that requires heavy real algebraic geometry beyond CAD reach.

**scout_promise**: 4

**sources**:

- O. Coss, J. D. Hauenstein, H. Hong, D. K. Molzahn, 'Locating and counting equilibria of the Kuramoto model with rank one coupling', arXiv:1705.06568v2 (Oct 2017); SIAM J. Appl. Algebra Geometry 2018 (journal UNVERIFIED_FROM_MEMORY). States: 'It is an open question (first posed in [2, Question 5.1]) whether the upper bound of C(2n-2,n-1) can be achieved for n >= 4' and 'For n = 4, the maximum number of equilibria is 14 [2,40] and it is an open problem to determine if this bound is sharp'; grid experiment found max 10 for uniform coupling. <https://arxiv.org/abs/1705.06568> [inspection: full text (PDF text extracted, intro and Sec. 4.1 read); checked 2026-10-02]
- T. Chen, E. Korchevskaia, J. Lindberg, 'On the typical and atypical solutions to the Kuramoto equations', arXiv:2210.00784 v3 (25 Sep 2024): complex root count = adjacency-polytope normalized volume generically; does not address maximal REAL count. <https://arxiv.org/abs/2210.00784> [inspection: abstract + HTML skim; checked 2026-10-02]
- T. T. Nguyen et al., 'Equilibria in Kuramoto oscillator networks: an algebraic approach', arXiv:2111.02568v2 (Sep 2022): classifies equilibria for complete graphs with HOMOGENEOUS frequency only (not the max-real question). <https://arxiv.org/abs/2111.02568> [inspection: full text (PDF text grep); checked 2026-10-02]
- D. K. Molzahn, D. Mehta, M. Niemerg, 'Toward topologically based upper bounds on the number of power flow solutions' (arXiv:1509.09227) and 'Investigating the maximum number of real solutions to the power flow equations' (arXiv:1603.05908): 4-bus system conjectured to have at most 16 real of 20 complex solutions. <https://arxiv.org/abs/1603.05908> [inspection: search snippet; checked 2026-10-02]
- E. Bernal, J. D. Hauenstein, D. Mehta, M. H. Regan, T. Tang, 'Machine learning the real discriminant locus', arXiv:2006.14078; J. Symbolic Computation 2023 (doi 10.1016/j.jsc.2022.08.001). Sec. 6.2: for the uniform-coupling 4-oscillator model 'the generic number of complex solutions is 14, but the maximum number of real solutions is 10' (cites Xin-Kikkawa-Liu ACC 2016); 3-parameter space only, arbitrary coupling not treated. <https://arxiv.org/abs/2006.14078> [inspection: full text (PDF text grep of Sec. 5.3.2, 6.2, 7); checked 2026-10-02]

## TCPE-03: Water distribution network design benchmarks (foss_poly_1, pescara, modena; also balerma): close the remaining global-optimality gaps with certified lower bounds

**field**: Energy/utility systems (water networks)

**subfield**: Nonconvex MINLP / mixed-integer convex reformulation; pipe-sizing design

**tier**: C

**tracks**: P, O

**question**: For the standard least-cost pipe-sizing benchmarks of Bragalli et al. (2012), compute certified global optima or tighter lower bounds for the instances still open after Tasseff et al.: foss_poly_1 (LB 27,269.65 / UB 28,462.34), pescara (LB 1,708,090.52 / UB about 1,790,000 [Zheng et al. 2017]), modena (LB 2,206,914.89 [Raghunathan 2013] / UB about 2,560,000 [Artina et al. 2012]); and Balerma (443 nodes), which is only addressed heuristically to the scout's knowledge.

**strongest_known_result**: Five of eight Bragalli-type instances proven optimal (Raghunathan 2013; Tasseff et al. 2020). foss_poly_1, pescara, modena remain with 4-35% gaps as of the 2020 preprint; Balerma has only heuristic upper bounds (UNVERIFIED_FROM_MEMORY: best-known about EUR 1.92-1.94M).

**why_maybe_unresolved**: Niche between water-resources engineering (mostly metaheuristics) and global optimization (few groups); the LANL group moved on; the instance sizes are moderate (up to 317 arcs).

**agent_advantage**: Pattern 5 + 6: transfer of modern MIP machinery (strong per-arc convex hull of head-loss/diameter disjunctions, OBBT, Lagrangian/decomposition lower bounds over tree-plus-loop structure, symmetry handling of identical pipes) to a field dominated by metaheuristics. Lower bounds are certifiable: an LP/MICP relaxation dual or a branch-and-bound tree with exact verification (VIPR-style or interval re-check of each leaf's relaxation). Upper bounds are verified in seconds by an independent hydraulic solve (EPANET-like Hazen-Williams, interval Newton for the unique flow solution).

**minimal_publishable_improvement**: Proven optimality of foss_poly_1 or pescara, or substantially improved lower bounds on modena/balerma with a public, independently checkable certificate; plus open release of the formulation (track O).

**public_data_or_benchmarks**: Bragalli et al. 2012 instance set (shamir, hanoi, blacksburg, fossolo variants, pescara, modena) distributed with the Bragalli paper / MINLP collections; Balerma from Reca & Martinez (2006) via the Exeter CWS benchmark page (license to check, typically free academic use).

**verification_route**: Independent hydraulic feasibility checker (Hazen-Williams, rational/interval arithmetic) for upper bounds; for lower bounds, exact re-verification of the relaxation certificate (rational LP duals per leaf), second solver cross-check (SCIP vs HiGHS-based outer approximation).

**required_tools**: SCIP (Apache 2.0) / HiGHS / OR-Tools, Pyomo or JuMP, python-flint for interval checks, WNTR/EPANET for hydraulics

**compute_scale**: Medium: B&B runs of hours per instance on 2 cores; shardable by subtree on GitHub Actions.

**literature_saturation**: Low-medium for exact methods; high for heuristic upper bounds.

**competition_2024_2026**: No 2024-2026 exact closure found (searches 2026-10-02); OPENNESS_UNCONFIRMED until a Google Scholar forward search of Raghunathan (2013) and Bragalli et al. (2012) is done.

**safety_screen**: PASS

**ip_notes**: Water-utility design software is commercial; methodological contribution is publishable; track-I angle weak.

**beneficiary**: Water utilities (design cost), global-optimization benchmarking community.

**likely_venue_type**: INFORMS J. Computing, Optimization and Engineering, J. Water Resources Planning and Management, Math. Programming Computation

**reasons_to_reject_quickly**: Without Gurobi (commercial) the free solvers may be too slow for modena-size instances; benchmark definitions differ across papers (diameter sets, minimum heads, cost tables), risking non-comparable claims.

**scout_promise**: 4

**sources**:

- B. Tasseff, R. Bent, M. A. Epelman, D. Pasqualini, P. Van Hentenryck, 'Exact mixed-integer convex programming formulation for optimal water network design', arXiv:2010.03422 (Oct 2020). Tables 1-3: shamir, hanoi, blacksburg, foss_poly_0, foss_iron proven optimal; foss_poly_1 gap 4.19-4.90%, pescara 5.26%, modena 33.77% at time limit; best LB/UB table with literature references (Raghunathan 2013, Bragalli et al. 2012, Zheng et al. 2017, Artina et al. 2012). <https://arxiv.org/abs/2010.03422> [inspection: full text (PDF text extracted; Tables 1-3 read); checked 2026-10-02]
- Semantic Scholar record for arXiv:2010.03422: only 1 forward citation indexed (2022, pump scheduling relaxations) - weak evidence that nobody has since closed these instances. <https://api.semanticscholar.org/graph/v1/paper/arXiv:2010.03422> [inspection: metadata; checked 2026-10-02]
- Web search 2026-10-02 for 2024-2026 global-optimality results on pescara/modena returned no closure (only multi-objective design-for-control datasets on Mendeley Data and a 2025 Water Science and Engineering article not inspected). <https://data.mendeley.com/datasets/chsxc89s8r> [inspection: search snippet; checked 2026-10-02]

## TCPE-05: Connelly's conjecture for ternary triangulated disc packings: decide the 72 open radius triplets (of 149 applicable cases) by finding denser non-triangulated packings or by interval-arithmetic density-redistribution proofs

**field**: Materials science / soft matter (binary and ternary nanoparticle superlattices); discrete geometry

**subfield**: Maximal-density multi-size disc packings; computer-assisted proofs with interval arithmetic

**tier**: C

**tracks**: P, O

**question**: For the 164 radius pairs (r, s) admitting a triangulated packing by discs of radii 1 > r > s (Fernique-Hashemi-Sizova 2021), 149 have saturated triangulated packings. Pchelina's thesis (Oct 2023) and the 2026 survey classify 77: 16 where a ternary triangulated packing is densest (cases 53,54,55,56,66,76,77,79,93,108,115,116,118,129,131,146), 16 where a binary triangulated packing is densest (1-15, 19), 45 counterexamples. The remaining 72 cases (orange 'two coronas', blue 'empty polytopes', black 'other', thesis Ch. 5) are open: decide each.

**strongest_known_result**: Unary (Fejes Toth) and binary (Bedaride-Fernique 2022, all 9 triangulated ratios) cases proven; ternary: partial (31-32 proven, 40-45 refuted out of 164). Binary disc packings for general r: bounds only; hexagonal optimal for r >= 0.74299 (Blind) plus intervals from Fernique 2022.

**why_maybe_unresolved**: Each remaining triplet requires either a clever non-triangulated competitor (search problem) or a hand-tuned density redistribution plus a large interval-arithmetic verification; the authors' automated pipeline did not cover these, and the work is per-case tedium.

**agent_advantage**: Patterns 1 and 2. Counterexamples are cheap to verify (a periodic packing with exact algebraic radii, contact graph and density computable in exact arithmetic/intervals). Systematic search via flip-and-flow deformations of the 9 binary and 164 ternary triangulated packings plus floppy-box Monte Carlo over small unit cells is embarrassingly parallel. Positive cases need per-case redistribution weights found by LP over local configurations and verified by interval subdivision; the authors' open code is a starting point to reproduce before extending.

**minimal_publishable_improvement**: New exact counterexamples for a batch of the 72 open cases (blue 'empty polytope' cases are the natural first target, since an empty LP polytope suggests no local redistribution exists) and/or proofs for additional cases; a complete 149-case status table would be a strong paper. Binary side: decide the 'mysterious island' r in [0.4532, 0.4917].

**public_data_or_benchmarks**: 164 triplets list (FHS21) and SoCG 2023 code on GitHub (license to check); papers CC BY 4.0.

**verification_route**: Counterexample: exact algebraic-number check of non-overlap (squared distances >= (ri+rj)^2 with sympy/QQbar) and exact density of the periodic cell; second implementation with interval arithmetic. Proof: interval subdivision verifier re-implemented independently, negative controls.

**required_tools**: sympy / python-flint (arb, qqbar), numpy/scipy, the authors' repo, CMA-ES / Monte Carlo

**compute_scale**: Low-medium for counterexample search (hours per triplet); medium for interval proofs (the 3D analogue took ~75 CPU-hours per bound).

**literature_saturation**: Low: essentially one group (Fernique, Pchelina, Bedaride, Hashemi, Sizova).

**competition_2024_2026**: Pchelina survey Feb 2026 still describes the ternary classification as partial; no 2024-2026 completion found (Semantic Scholar citers of arXiv:2107.14079 checked 2026-10-02: 2025 hard-disk simulation paper, 2026 survey). Original authors may be continuing.

**safety_screen**: PASS

**ip_notes**: None.

**beneficiary**: Colloidal/nanoparticle self-assembly (binary/ternary superlattices), discrete geometry.

**likely_venue_type**: SoCG / Discrete & Computational Geometry / Experimental Mathematics; Soft Matter for the materials framing

**reasons_to_reject_quickly**: Chapter 5 of the thesis explains why the method fails on the 72 cases (two coronas, empty LP polytopes) - some may need genuinely new non-local techniques; the original authors may be continuing. Counterexample-side work is the low-risk entry point.

**scout_promise**: 4

**sources**:

- T. Fernique, D. Pchelina, 'When ternary triangulated disc packings are densest: examples, counter-examples and techniques', SoCG 2023, LIPIcs 258, paper 32, doi:10.4230/LIPIcs.SoCG.2023.32 (CC BY 4.0). Abstract: 164 pairs; conjecture holds for 31 triplets, fails for 40, remaining cases classified as not amenable to their methods. Code: github.com/tooticki/ternary_triangulated_disc_packings. <https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SoCG.2023.32> [inspection: abstract + landing page; checked 2026-10-02]
- D. Pchelina, PhD thesis 'Density of disc and sphere packings: theoretical and computational aspects of local density approach', Univ. Sorbonne Paris Nord, defended 26 Oct 2023. Ch. 3: Theorems 3.1 (16 + 16 cases) and 3.2 (45 counterexamples, case list given); 'The remaining 72 cases which are not covered by Theorems 3.1 and 3.2 are discussed in Chapter 5.' <https://perso.ens-lyon.fr/daria.pchelina/PhD_thesis.pdf> [inspection: full text (PDF text extracted; Ch. 3 opening read); checked 2026-10-02]
- D. Pchelina, 'Optimal packings of coins and oranges', Pittsburgh Interdisciplinary Mathematics Review 4 (Feb 2026) 18-55: survey; Conjecture 3.1 (Connelly 2018); 'This method yields a proof of optimality for the 16 packings shown in Figure 31 [FP23]. It also established the optimality of the two-disk triangulated packings ... for 16 triplets'; 'the conjecture is false: there are at least 45 counterexamples' via flip-and-flow deformation of binary packings (example: case 73 vs b7, 0.924545 > 0.920565). <https://pimr.pitt.edu/pimr/article/view/66> [inspection: full text (PDF text extracted; Sec. 3.3-3.4 read); checked 2026-10-02]
- T. Fernique, 'Density of binary disc packings: lower and upper bounds', Experimental Mathematics 2022, arXiv:2107.14079v3: binary analogue; conjectures tightness of lower bounds on several r-intervals, including the 'mysterious island' r in [0.4532, 0.4917] where no packing denser than hexagonal is known but the upper bound exceeds delta_1. <https://arxiv.org/abs/2107.14079> [inspection: full text (PDF text extracted; Sec. 1, 4, figure captions); checked 2026-10-02]

## TCPE-08: Critical connectivity of Kuramoto networks (power-grid/oscillator synchronization): raise the lower bound mu_c >= 11/16 by constructing denser graphs with certified stable non-synchronous equilibria (gap now [0.6875, 3/4 - eta])

**field**: Energy systems / network dynamics (synchronization of coupled oscillators, power-grid stability)

**subfield**: Kuramoto energy landscape on graphs; spurious local minima; certified Hessian positivity

**tier**: C

**tracks**: P

**question**: Find a finite simple graph G with minimum degree >= mu (n-1) [or the normalization used in the 2026 paper] for some mu > 11/16 whose homogeneous Kuramoto energy E_G has a strict non-synchronized local minimum (e.g., a twisted/clustered state), certified rigorously; or give evidence of where the true mu_c lies within [11/16, 3/4 - eta].

**strongest_known_result**: 11/16 <= mu_c <= 3/4 - eta (eta > 0 absolute, unspecified), as of Aug 2026.

**why_maybe_unresolved**: Upper-bound work is analytic; lower-bound constructions have been hand-designed (circulants, Canale's weighted-to-unweighted blow-ups). A systematic computational search over structured dense graphs (Cayley graphs of small groups, blow-ups of weighted templates, Kneser-like and strongly regular graphs) for stable non-synchronous states seems not to have been done at scale.

**agent_advantage**: Pattern 1: a counterexample graph plus a phase vector is checked in seconds: verify the equilibrium equations exactly (or via interval Newton/Krawczyk to get a true nearby equilibrium) and certify strict local minimality by a positive-definite Hessian on the complement of the rotation direction (rational LDL^T or interval Cholesky). Discovery is a large search (graph templates x phase patterns) suited to an agent with 2 cores + Actions. Weighted templates can be searched first (continuous optimization over weights with the 11/16 Canale reduction), then converted to unweighted graphs by Canale's blow-up.

**minimal_publishable_improvement**: An explicit (family of) graph(s) certifying mu_c > 11/16 + delta, with a public checker; or an explicit computable eta for the 2026 upper bound via computer-assisted optimization of their inequalities.

**public_data_or_benchmarks**: None needed; small-graph catalogs (House of Graphs, SageMath Cayley graphs) free.

**verification_route**: Exact/interval check of equilibrium + Hessian PD; second implementation (Julia vs Python-flint); check that min degree ratio computed exactly; negative controls (perturbed graphs where the state becomes unstable).

**required_tools**: numpy/scipy, python-flint (arb), networkx/Sage, nauty for graph generation

**compute_scale**: Low-medium (graphs of n ~ 50-500; Hessians of that size are cheap).

**literature_saturation**: Medium; strong analysts (MIT, Cornell, ETH) active on the upper bound; problem appears on the Randomstrasse101 open-problem list, so AI-lab competition is plausible.

**competition_2024_2026**: Very active: arXiv Aug 2026 upper-bound paper; 2025-2026 related papers (checked 2026-10-02). Lower-bound side unmoved since Canale 2022 per the Aug 2026 paper.

**safety_screen**: PASS

**ip_notes**: None.

**beneficiary**: Network-dynamics theory; power-grid synchronization (homogeneous Kuramoto is a lossless-grid idealization), nonconvex optimization landscape community.

**likely_venue_type**: Chaos, SIAM J. Applied Dynamical Systems, Nonlinearity, Experimental Mathematics

**reasons_to_reject_quickly**: If mu_c is in fact 11/16 (lower bound tight), searches will fail without a publishable negative result; problem sits on a public open-problem list likely targeted by AI labs.

**scout_promise**: 4

**sources**:

- S. Lepsveridze, S. Zhang, 'Graphs with connectivity 3/4 - epsilon are globally synchronizing', arXiv:2608.20010 (20 Aug 2026). Intro: prior bounds 11/16 <= mu_c <= 3/4; Canale's non-circulant graphs with strict nontrivial local minima and normalized min degree tending to 11/16; Yoneda-Tatsukawa-Teramae circulant twisted states 0.6838; Theorem 1: min deg >= (3/4 - eta) n implies global synchronization, refuting [Bandeira-Kireeva-Maillard-Rodder, Randomstrasse101 open problems 2024, Conjecture 5] that 3/4 is sharp. <https://arxiv.org/abs/2608.20010> [inspection: full text (PDF text extracted; intro, Remark 1, references); checked 2026-10-02]
- E. A. Canale, 'From weighted to unweighted graphs in synchronizing graph theory', arXiv:2209.06362 (2022): current lower-bound construction (-> 11/16). <https://arxiv.org/abs/2209.06362> [inspection: metadata (as cited by arXiv:2608.20010; not opened); checked 2026-10-02]
- M. Kassabov, S. H. Strogatz, A. Townsend, 'Sufficiently dense Kuramoto networks are globally synchronizing', Chaos 31 (2021) 073135, arXiv:2105.11406; Semantic Scholar forward citations (2026-10-02) list 2025-2026 activity (threshold graphs, random graph process, graph skeletons) but no lower-bound improvement beyond Canale. <https://arxiv.org/abs/2105.11406> [inspection: search snippet + citation metadata; checked 2026-10-02]
- R. Yoneda, T. Tatsukawa, J. Teramae, 'The lower bound of the network connectivity guaranteeing in-phase synchronization', Chaos 31 (2021) 063124, arXiv:2104.05954 (0.6838 via optimized circulants). <https://arxiv.org/abs/2104.05954> [inspection: search snippet; checked 2026-10-02]

## TCPE-04: Certified global minimum of the 7-atom (and 8-atom) Lennard-Jones cluster by rigorous interval branch-and-bound (deterministic proofs currently stop at N = 6)

**field**: Chemical physics / computational chemistry

**subfield**: Cluster global optimization; interval arithmetic; deterministic global optimization

**tier**: C

**tracks**: P, O

**question**: Prove, with a machine-checkable certificate, that the pentagonal bipyramid (E = -16.505384 in reduced units, Cambridge Cluster Database value UNVERIFIED_FROM_MEMORY) is the global minimum of the LJ_7 cluster; then LJ_8. Also analogous small-N Morse clusters.

**strongest_known_result**: Rigorous global optimality known for LJ_N, N <= 6 (Kuznetsov-Sahinidis 2025, using BARON-type solver). Putative global minima for N up to 150+ are well established numerically (Cambridge Cluster Database), but unproven for N >= 7.

**why_maybe_unresolved**: Dimension grows (3N - 6 = 15 dof for N = 7), the LJ potential is singular near r = 0 and flat at large r, and generic solvers lack problem-specific symmetry handling and pair-distance pruning.

**agent_advantage**: Pattern 1/3/6: the computation stopped at N = 6 with a general-purpose solver; a specialized interval B&B (in the style of Hales/Kepler or Schwartz's 5-point proofs) with (i) the new distance bounds, (ii) permutation-symmetry breaking, (iii) pairwise-energy lower bounds via precomputed interval tables, and (iv) sharding across GitHub Actions is a tedium-and-engineering task. The output is a certificate (list of boxes each with a verified energy lower bound above the putative minimum, plus a Krawczyk-verified uniqueness box for the minimizer), checkable independently in arbitrary-precision interval arithmetic.

**minimal_publishable_improvement**: Certified proof for LJ_7 (and possibly LJ_8 / Morse clusters at standard range parameters) with an open certificate and checker.

**public_data_or_benchmarks**: Cambridge Cluster Database putative minima (free academic access); no data licensing issues for the proof itself.

**verification_route**: Two independent checkers (Python + mpmath/arb intervals; C++ with Boost.Interval or Julia IntervalArithmetic.jl) re-evaluating every leaf box; negative controls (perturbed boxes, threshold set just below the putative optimum must fail).

**required_tools**: Julia IntervalArithmetic.jl / python-flint arb, custom B&B in C++ or Julia, GitHub Actions sharding

**compute_scale**: Medium-high and uncertain: could be 1e9-1e11 boxes for N = 7; must pilot with N = 5, 6 reproduction first (reproduce-before-extend).

**literature_saturation**: Low for rigorous proofs (few groups: Sahinidis, Vanaret/Messine); high for heuristic search.

**competition_2024_2026**: Kuznetsov-Sahinidis (Georgia Tech) published 2025 and could extend to N = 7; arXiv note Nov 2025 shows renewed interest (checked 2026-10-02).

**safety_screen**: PASS

**ip_notes**: None.

**beneficiary**: Computational chemistry / global-optimization benchmarking; reliable computing community.

**likely_venue_type**: Journal of Global Optimization, Reliable Computing, J. Chem. Phys. (short), Math. Programming Computation

**reasons_to_reject_quickly**: Box count may explode beyond the 4-CPU + Actions budget; the Sahinidis group may already have N = 7 in preparation; a 'proof by solver' result may be seen as incremental unless N = 7/8 is reached cleanly.

**scout_promise**: 3

**sources**:

- A. Kuznetsov, N. V. Sahinidis, 'New bounds and formulations for the deterministic global optimization of Lennard-Jones clusters', Journal of Global Optimization (published 11 Mar 2025), doi:10.1007/s10898-025-01476-7. Abstract: refined distance bounds, symmetry-eliminating formulation, convex underestimator; 'enable the proof of global optimality for the putatively optimal 5- and 6-atom Lennard-Jones clusters by a general-purpose global optimization solver'; global optimality 'has remained elusive for all but the smallest clusters'. <https://doi.org/10.1007/s10898-025-01476-7> [inspection: abstract (Crossref metadata); checked 2026-10-02]
- arXiv:2511.15008, 'A note on the minimal pairwise distance in optimal Lennard-Jones N-body clusters' (Nov 2025): minimal-distance bounds for stationary points; conjectured improved lower bound ~1.0 vs 0.768; aids search-space reduction, does not prove N >= 7. <https://arxiv.org/abs/2511.15008> [inspection: abstract; checked 2026-10-02]
- C. Vanaret et al. (Charibde, interval + evolutionary hybrid) first numerical proof of optimality for LJ_5 (2015) - search snippet; arXiv:2001.11465. <https://arxiv.org/abs/2001.11465> [inspection: search snippet; checked 2026-10-02]

## TCPE-06: Residual entropy of ice: certified two-sided enclosures of W for ice Ih and Ic (rigorous transfer-matrix bounds), as a rigorous complement to the open S_h = S_c question

**field**: Physical chemistry / statistical mechanics

**subfield**: Ice-rule (six-vertex-type) models in 3D; rigorous numerics for entropy constants

**tier**: C

**tracks**: P

**question**: Give rigorous, machine-checked numerical enclosures W_Ih in [a_h, b_h] and W_Ic in [a_c, b_c] for the Pauling residual-entropy constant of hexagonal and cubic ice (number of ice-rule configurations per molecule), tight enough to compare with the best non-rigorous estimates (Nagle 1966 series ~1.50685, tensor-network values 2025, UNVERIFIED_FROM_MEMORY for the digits), and, if possible, an upper bound on S_h - S_c. Rigorous upper bounds below the trivial ones are the main gap.

**strongest_known_result**: Rigorous: W >= 3/2 (Onsager-Dupuis), S_h >= S_c. Non-rigorous: series and tensor-network estimates agree to many digits and suggest S_h = S_c. Rigorous tight upper bounds not located.

**why_maybe_unresolved**: Physicists are satisfied with high-precision non-rigorous numbers; mathematicians focus on 2D (Lieb's square ice exact). Rigorous 3D upper bounds need symmetric transfer matrices and certified eigenvalue bounds (Friedland/Lundow-type), which is tedious engineering.

**agent_advantage**: Pattern 3 + 6 (transfer of the rigorous transfer-matrix/eigenvalue-certificate technology used for dimer and hard-square constants to 3D ice). Lower bounds come from certified Perron eigenvalues of finite-width column transfer matrices (rational arithmetic/interval power iteration); upper bounds from reflection-positivity/Hölder-type inequalities (lambda_{2m}^{1/2m} bounds) where the ice transfer matrix is symmetric. All certificates are finite and checkable.

**minimal_publishable_improvement**: First rigorous upper bound on W_Ih/W_Ic within, say, 1e-3 of the numerical value, with a public certificate; or a rigorous bound on |S_h - S_c| smaller than any previously proven.

**public_data_or_benchmarks**: None needed (combinatorial model).

**verification_route**: Exact/interval eigenvalue certificates (Collatz-Wielandt bounds with rational vectors), two independent implementations, check against known 2D square-ice exact value (Lieb: (4/3)^{3/2}) as a positive control.

**required_tools**: python-flint (arb), scipy.sparse eigensolvers, symmetry reduction of transfer matrices

**compute_scale**: Medium: transfer matrices grow as ~3^width; widths 6-10 feasible with symmetry reduction on 2 cores.

**literature_saturation**: Medium for numerics (crowded with tensor-network groups), low for rigorous bounds.

**competition_2024_2026**: Active non-rigorous work (PRB 2024; arXiv Nov 2025) checked 2026-10-02; no rigorous enclosure paper found.

**safety_screen**: PASS

**ip_notes**: None.

**beneficiary**: Statistical mechanics / physical chemistry (third-law entropy of ice).

**likely_venue_type**: J. Stat. Phys., J. Phys. A, Experimental Mathematics

**reasons_to_reject_quickly**: Upper bounds via reflection positivity may not apply to the ice lattice geometry; rigorous enclosure may be too loose to be interesting; overlaps methodologically with the existing dimer-constant lead S5-05 (different model, same toolkit - could share code).

**scout_promise**: 3

**sources**:

- X.-Z. Xu, T.-Y. Lin, G.-M. Zhang, 'Equivalence of residual entropy of hexagonal and cubic ices from tensor network methods', arXiv:2511.22477 (27 Nov 2025): the S_h vs S_c question 'remains unresolved despite decades of research'; analytic S_h >= S_c; high-accuracy (non-rigorous) CTMRG evidence for equality. <https://arxiv.org/abs/2511.22477> [inspection: abstract; checked 2026-10-02]
- D.-Z. Li, Y.-J. Cen, X. Wang, X.-B. Yang, 'Residual entropy of ice: a study based on transfer matrices', Phys. Rev. B 110, 195414 (2024), arXiv:2404.13897: transfer-matrix formulation; re-derives S_Ih >= S_Ic in the thermodynamic limit. <https://arxiv.org/abs/2404.13897> [inspection: abstract; checked 2026-10-02]
- Search 2026-10-02 ('residual entropy of ice rigorous upper bound'): Onsager-Dupuis lower bound (Pauling 3/2 is a lower bound for 4-coordinated ice) found in snippets; no rigorous tight upper bound found (OPENNESS_UNCONFIRMED). <https://arxiv.org/pdf/2404.13897> [inspection: search snippet; checked 2026-10-02]

## TCPE-07: Carr-Wang-Ye conjecture on the minimum Clar number of fullerenes, C(G) >= (v-20)/10: exhaustive certified verification over all fullerene isomers to the largest feasible v, extremal-structure classification, or a counterexample

**field**: Chemistry (chemical graph theory / carbon nanostructures)

**subfield**: Fullerene graphs, Kekule structures and Clar sextets; exact enumeration + ILP

**tier**: C

**tracks**: P, O

**question**: Is the Clar number of every fullerene graph on v vertices at least (v-20)/10 (Carr, Wang, Ye conjecture; the proven bound is (v-380)/61)? Verify with certificates for all isomers up to the largest feasible v (buckygen enumeration), characterize the extremal fullerenes attaining the bound, and test families (e.g., non-nanotube, IPR) where the long-nanotube proof does not apply.

**strongest_known_result**: Proven: C(G) >= (v-380)/61 for all fullerenes; (v-20)/10 holds for sufficiently long nanotubes (Graver-Hartung 2022); upper bound v/6 - 2 sharp. Extent of exhaustive computational verification of the lower-bound conjecture not yet located (OPENNESS_UNCONFIRMED).

**why_maybe_unresolved**: Clar number is NP-hard in general graphs but fast in practice via ILP; the open part is the general structural proof. Exhaustive checks need enumeration of ~1e8-1e9 isomers and per-isomer optimization, which nobody may have pushed far.

**agent_advantage**: Pattern 2 (tedium/scale) and pattern 1 (a counterexample is a single graph whose Clar number is certified by an ILP optimum with an LP-dual/branching certificate or by an exact second method). buckygen (open source) enumerates fullerenes; Clar numbers per isomer via CP-SAT with symmetry; sharded on GitHub Actions. Even without a counterexample, a certified table of min Clar number per v up to, e.g., v = 140 with the extremal isomers is a publishable data contribution (House of Graphs-style) and may suggest the proof's extremal structures.

**minimal_publishable_improvement**: Certified exhaustive verification for all fullerenes up to a stated v (beyond any previously reported range) plus classification of extremal isomers; or a counterexample.

**public_data_or_benchmarks**: buckygen (Brinkmann, Goedgebeur, McKay; open source), House of Graphs fullerene data (free).

**verification_route**: Two independent Clar-number solvers (CP-SAT ILP and a dedicated resonance/perfect-matching DP or SCIP), consistency with known counts (isomer numbers per v from OEIS A007894), negative controls, hashed certificate lists.

**required_tools**: buckygen (C), OR-Tools CP-SAT, networkx, GitHub Actions sharding

**compute_scale**: Medium-high: isomer counts grow ~v^9; v <= 120 is ~1e7 isomers (feasible), v ~ 150 ~1e8+ (needs Actions sharding).

**literature_saturation**: Low-medium (small chemical-graph-theory community; MATCH journal).

**competition_2024_2026**: No 2024-2026 resolution found in two searches (2026-10-02); Hartung's 2024 activity on anionic Clar numbers noted in snippets.

**safety_screen**: PASS

**ip_notes**: None.

**beneficiary**: Chemical graph theory; aromaticity models of carbon nanostructures.

**likely_venue_type**: MATCH Commun. Math. Comput. Chem., J. Math. Chem., Discrete Applied Math.

**reasons_to_reject_quickly**: An exhaustive check may already exist (e.g., in Carr-Wang-Ye or a thesis); MATCH-level impact is modest; finite verification does not prove the conjecture.

**scout_promise**: 3

**sources**:

- J. E. Graver, E. J. Hartung, 'The Clar numbers of capped nanotubes', MATCH Commun. Math. Comput. Chem. 87 (2022) 629-644, doi:10.46793/match.87-3.629G. Abstract: 'Carr, Wang and Ye proved that the Clar number for fullerenes on v vertices is bounded below by (v-380)/61 and further conjectured that the sharp lower bound is (v-20)/10 [4]. We prove that this sharp lower bound holds for nanotubes of sufficient length.' Conjecture 2.6 restated in Sec. 4. <https://match.pmf.kg.ac.rs/electronic_versions/Match87/n3/match87n3_629-644.pdf> [inspection: full text (PDF text extracted; abstract and Sec. 4 statements); checked 2026-10-02]
- Fullerenes with the maximum Clar number (arXiv:1410.7030) - related work on the upper bound v/6 - 2; search snippet only. <https://arxiv.org/abs/1410.7030> [inspection: search snippet; checked 2026-10-02]
- Dong Ye publication list (MTSU) - source for Carr-Wang-Ye paper details; not opened in this pass (UNVERIFIED_FROM_MEMORY: H. Carr, H. Wang, D. Ye, 'Clar number of fullerene graphs' circa 2013-2014). <https://people.mtsu.edu/dongye/publications/> [inspection: search snippet; checked 2026-10-02]

## TCPE-09: Distribution-network reconfiguration (DNR) benchmarks (33/69/84/119/136/417/880-bus): certified global optima under the exact AC branch-flow model and an audit of literature-reported 'optimal' loss values

**field**: Energy systems (power distribution)

**subfield**: Mixed-integer nonconvex OPF; network reconfiguration for loss minimization; reproducibility

**tier**: C

**tracks**: P, O, I

**question**: For the standard radial distribution test systems used in DNR papers, what is the globally optimal switch configuration and loss value under the exact (nonconvex) AC branch-flow equations with the usual voltage limits, certified by a rigorous lower bound (MISOCP relaxation + exactness check or spatial B&B) and an interval-verified AC power-flow solution? How many published 'optimal' values are reproducible, and which are inconsistent (e.g., the 119-bus case where a 2022 MILP found a configuration 1.86% better than the prior literature)?

**strongest_known_result**: MISOCP (Jabr-style) and MILP models claim global optimality for 33-136 bus systems under relaxed/linearized physics (UNVERIFIED_FROM_MEMORY: 33-bus optimal loss about 139.55 kW). Exact-AC certified optima and a systematic reproduction across the many published loss values were not found.

**why_maybe_unresolved**: The DNR literature is dominated by metaheuristics and by 'globally optimal' claims relative to approximations; few papers check SOC exactness or the exact AC power flow, and data-set variants (base values, load data) diverge.

**agent_advantage**: Pattern 4 (unreproduced/fragile computational claims) + pattern 9 (clear metric). The agent can build canonical data files, solve each instance with an MISOCP (open solvers: SCIP/HiGHS + OA, or Pajarito-like) and verify SOC exactness post hoc, then certify the AC feasibility of the incumbent with interval Newton and the lower bound with exact LP/SOCP duals. A reproducibility table over dozens of published claims is tedium, not insight.

**minimal_publishable_improvement**: A public, versioned benchmark suite (data + certified optimal configurations + bounds) for the classic DNR systems including 417/880-bus, plus an audit showing which published results are infeasible or suboptimal; possibly new best configurations for large systems.

**public_data_or_benchmarks**: Classic test systems (Baran-Wu 33-bus, 69-bus, Taiwan 84-bus, 119-bus, 136-bus, 417/880-bus) circulated in papers and MATPOWER/pandapower case files (pandapower BSD; MATPOWER BSD). Exact provenance must be pinned for each.

**verification_route**: Independent power-flow solver (backward-forward sweep in rational/interval arithmetic) for each reported configuration; radiality check by spanning-tree test; lower bounds via exact dual certificates; second solver cross-check.

**required_tools**: pandapower or PowerModelsDistribution, SCIP/HiGHS, CVXPY/Clarabel for SOCP, python-flint intervals

**compute_scale**: Low-medium (33-136 bus seconds-minutes; 880-bus hours).

**literature_saturation**: High for heuristics; low for certified exact-AC optima and audits.

**competition_2024_2026**: Steady stream of MILP/MISOCP DNR papers (2022-2025 found); none located that certifies exact-AC optima for 417/880-bus or audits literature claims (checked 2026-10-02).

**safety_screen**: PASS

**ip_notes**: Utilities' operational software is proprietary; a certified-benchmark release is open science. Track-I angle weak (reconfiguration methods are heavily patented - prior-art check needed if any method claim is made).

**beneficiary**: Distribution utilities, power-systems researchers needing trustworthy baselines.

**likely_venue_type**: IEEE Trans. Power Systems (letters), Electric Power Systems Research, IEEE Access, data papers (Scientific Data)

**reasons_to_reject_quickly**: Audits of engineering benchmarks may be seen as low novelty; data-variant ambiguity can make 'inconsistency' claims contestable; the 2022 MILP work may already have solved most cases near-optimally.

**scout_promise**: 3

**sources**:

- L. A. Gallego, J. M. Lopez-Lezama, O. Gomez Carmona, 'A mixed-integer linear programming model for simultaneous optimal reconfiguration and optimal placement of capacitor banks in distribution networks', IEEE Access 10 (2022), doi:10.1109/ACCESS.2022.3175189. Abstract: most DNR approaches are metaheuristics without global guarantees; tests on seven benchmark networks from 33 to 417 buses; 'a novel solution was found for the 119-bus test system which is 1.86% better than that previously reported'. Note: 'global optimality' is with respect to a linearized MILP model, not the exact AC model. <https://doi.org/10.1109/ACCESS.2022.3175189> [inspection: abstract (DOAJ API); checked 2026-10-02]
- L. A. Gallego Pareja et al., 'Optimal integration of distribution network reconfiguration and conductor selection in power distribution systems via MILP', Energies 16 (2023) 6998, doi:10.3390/en16196998 (CC BY): again 'globally optimal' relative to an MILP approximation on 33-, 69-, 85-bus systems. <https://doi.org/10.3390/en16196998> [inspection: abstract (DOAJ API); checked 2026-10-02]
- Web search 2026-10-02 found 880- and 1760-node results reported only from heuristic/graph-based methods; no certified exact-AC optimum located for 417/880-bus systems (OPENNESS_UNCONFIRMED). <https://repositorio.inesctec.pt/items/4ba43848-c5d4-4537-936b-1f26976f5f5e/full> [inspection: search snippet; checked 2026-10-02]

## TCPE-10: Fully rigorous (interval-verified, assumption-free) lower bounds for few-electron atomic ground-state energies (He, Li-like ions) at ppm-level accuracy via Lehmann-Goerisch + homotopy eigenvalue bounds

**field**: Quantum chemistry / atomic physics

**subfield**: Lower bounds to eigenvalues; computer-assisted proofs (Plum homotopy method); explicitly correlated bases

**tier**: C

**tracks**: P, O

**question**: Produce a mathematically rigorous enclosure [L, U] of the nonrelativistic helium ground-state energy (and of He-like ions / Li) where L is a certified lower bound that does not rely on approximate knowledge of excited-state energies, with |U - L| at or below the ppm level reported by Pollak-Martinazzo-type bounds.

**strongest_known_result**: Upper bounds for He known to >30 digits (variational, UNVERIFIED_FROM_MEMORY: E ~ -2.903724377 hartree). Lower bounds: Temple/Lehmann/Pollak-Martinazzo with sub-ppm convergence (2023), but these use an estimate of the next eigenvalue and floating-point integrals, so they are not fully rigorous as published (to be confirmed by reading the full text).

**why_maybe_unresolved**: Rigorous lower bounds need (i) a certified lower bound on the second eigenvalue (Temple/Lehmann input), typically obtained only by a homotopy from an exactly solvable base problem, and (ii) interval-arithmetic evaluation of all Hamiltonian/variance integrals over correlated bases. Atomic physicists rarely do (i)-(ii); the computer-assisted-proof community rarely tackles 6D Coulomb problems.

**agent_advantage**: Pattern 6 (transfer of the Plum/Goerisch homotopy method from PDE computer-assisted proofs to atomic physics) + pattern 3 (computation stopped at floating-point estimates). All ingredients are finite computations: closed-form correlated-Gaussian or Hylleraas integrals in arb ball arithmetic, small generalized eigenproblems with verified bounds (Rump-style), and a homotopy chain from the hydrogenic (no e-e repulsion) Hamiltonian. Output: a certificate file checkable independently.

**minimal_publishable_improvement**: First fully rigorous lower bound for He within, e.g., 1e-6 relative of the variational value (or, if prior fully rigorous bounds exist, a tighter one), with an open verifier; extension to He-like ions.

**public_data_or_benchmarks**: None needed beyond published reference energies.

**verification_route**: Two independent implementations of the integrals (symbolic/closed-form in Python-flint vs. Julia arb); verified eigenvalue enclosures (interval Cholesky / Sylvester inertia in exact arithmetic); positive control on hydrogen-like and Hooke's-atom (exactly solvable for special frequencies) models.

**required_tools**: python-flint (arb), mpmath, numpy; possibly Julia IntervalLinearAlgebra

**compute_scale**: Low-medium (basis sizes 100-1000; interval linear algebra on 2 cores).

**literature_saturation**: Low for fully rigorous bounds; medium for estimated lower bounds (Pollak, Matyus groups).

**competition_2024_2026**: Matyus/Pollak line active 2023+; OTAMP 2026 abstracts show mathematical-physics interest in helium eigenfunctions (not energies). OPENNESS_UNCONFIRMED: a prior fully rigorous helium lower bound may exist in the computer-assisted-proof literature - must search (Cances, Plum, Fefferman-Seco style) before any work.

**safety_screen**: PASS

**ip_notes**: None.

**beneficiary**: Precision atomic physics, quantum chemistry methodology (certified error bars), computer-assisted-proof community.

**likely_venue_type**: Phys. Rev. A, J. Chem. Phys., J. Math. Chem., Numerische Mathematik / SIAM J. Numer. Anal.

**reasons_to_reject_quickly**: A fully rigorous bound may already exist; the homotopy step for the 6D two-electron problem may require bases far larger than 2-core budgets; requires careful handling of the Coulomb singularities in verified integration.

**scout_promise**: 3

**sources**:

- M. Ronto, P. Jeszenszki, E. Matyus, E. Pollak, 'Lower bounds on par with upper bounds for few-electron atomic energies', Phys. Rev. A 107, 012204 (2023), arXiv:2301.02827. Abstract: upper bounds are known with high precision 'yet error bounds to the computed energies have been available only as estimates'; Pollak-Martinazzo lower-bound theory with correlated Gaussians gives sub-ppm convergence for He, Li, Be. <https://arxiv.org/abs/2301.02827> [inspection: abstract (via search snippet + arXiv page summary); checked 2026-10-02]
- M. G. Marmorino, 'Comparison and union of the Temple and Bazley lower bounds', J. Math. Chem. (2013), doi:10.1007/s10910-013-0199-7 (classical lower-bound methods; Temple bound requires a lower bound on the second eigenvalue). <https://doi.org/10.1007/s10910-013-0199-7> [inspection: metadata (Crossref); checked 2026-10-02]
- M. Plum and coauthors: Lehmann-Goerisch method with homotopy for rigorous eigenvalue lower bounds in computer-assisted proofs (e.g., arXiv:1210.5893 uses Rayleigh-Ritz + Lehmann-Goerisch + homotopy) - method transfer source. <https://arxiv.org/abs/1210.5893> [inspection: search snippet; checked 2026-10-02]

## TCPE-11: Crystal structure prediction with optimality guarantees: extend the integer-programming CSP certificates (Gusev et al., Nature 2023) with symmetry-reduced formulations, open solvers and rigorous discrete-to-continuous energy gap bounds to new compositions

**field**: Materials science (inorganic crystal structure prediction)

**subfield**: Integer/binary quadratic programming; certified global optimization of interatomic-potential energy landscapes

**tier**: C

**tracks**: P, O

**question**: For compositions beyond the five archetypes certified in Gusev et al. (SrTiO3, Y2O3, Y2Ti2O7, MgAl2O4, Ca3Al2Si3O12; up to 56-160 atoms per cell, Gurobi 9.5), can one certify the global minimum allocation (with fixed cell and force field) for further industrially relevant structure types (e.g., garnets/olivines/ilmenite/spinel variants, Li-ion cathode/electrolyte oxides) using symmetry-reduced encodings and open-source solvers, and bound rigorously the energy gap between the discretized optimum and the continuous global minimum?

**strongest_known_result**: Certified optimal lattice allocations for 5 archetypal compositions (Buckingham-Coulomb force fields, fixed cells), 2023; follow-ups on local methods (2024) and disjunctive-programming formalisms (2024, 2026).

**why_maybe_unresolved**: Binary quadratic programs grow quickly; the Nature work fixed cells and space groups and used a commercial solver; symmetry exploitation and rigorous discretization error bounds were left as future work.

**agent_advantage**: Pattern 6 + 2: standard MIP techniques (orbital fixing/symmetry breaking under the crystallographic site-symmetry group, linearization tightening, decomposition by Wyckoff orbits) can shrink the IP drastically; certification is checkable (the optimal allocation's energy is recomputed exactly; the lower bound needs an LP-dual/branch certificate). The discretization gap can be bounded rigorously with Lipschitz/interval estimates of the pair potential - a finite interval computation.

**minimal_publishable_improvement**: Reproduction of one Gusev et al. certificate with an open solver and a symmetry-reduced formulation (speedup ablation), plus certified optima for a handful of new compositions and a rigorous continuous-vs-discrete gap bound.

**public_data_or_benchmarks**: ipcsp code (GitHub, license to check), standard Buckingham force-field parameters (published), compositions from open databases (Materials Project CC BY 4.0, COD public domain). ICSD is licensed - do not use.

**verification_route**: Independent Ewald/Buckingham energy evaluator (two implementations, e.g., GULP-free Python + pymatgen EwaldSummation) for incumbents; exact verification of bound certificates; negative controls by perturbing allocations.

**required_tools**: SCIP or HiGHS (MIQP linearized), OR-Tools CP-SAT for symmetric assignments, pymatgen (MIT), spglib (BSD)

**compute_scale**: Medium-high (Nature runs used multi-core Xeon servers with Gurobi; open solvers may be 10-100x slower - symmetry reduction is essential).

**literature_saturation**: Low-medium (two groups on certified/mathematical-programming CSP).

**competition_2024_2026**: Liverpool group (follow-ups 2024) and the mathematical-crystal-chemistry group (arXiv June 2026) are active - checked 2026-10-02.

**safety_screen**: PASS

**ip_notes**: Liverpool group may have IP on the method; reproduction with open tools is fine; check ipcsp license before reuse.

**beneficiary**: Materials discovery (battery, catalyst, ceramics) - ground-truth benchmarks for heuristic CSP and ML generators.

**likely_venue_type**: npj Computational Materials, Digital Discovery, INFORMS J. Computing, Math. Programming Computation

**reasons_to_reject_quickly**: Without Gurobi, certification may be infeasible at relevant sizes; certification is relative to a force field and fixed cell, so chemists may view incremental extensions as limited; the original group may already be doing exactly this.

**scout_promise**: 3

**sources**:

- V. Gusev, D. Adamson, A. Deligkas, D. Antypov, C. Collins, P. Krysta, I. Potapov, G. Darling, M. Dyer, P. G. Spirakis, M. Rosseinsky, 'Optimality guarantees for crystal structure prediction', Nature 619, 68-72 (2023), doi:10.1038/s41586-023-06071-y. Author accepted manuscript: certifies SrTiO3 supercells up to 135 atoms and Y2O3, Y2Ti2O7, MgAl2O4, Ca3Al2Si3O12 (56-160 atoms) with 0.6-0.7 A discretisation; Gurobi 9.5; 'Further development will integrate this configuration space screening with the space group symmetry and unit cell metric determination'; code at github.com/lrcfmd/ipcsp. <https://livrepository.liverpool.ac.uk/id/eprint/3170275> [inspection: full text (author accepted manuscript PDF, text extracted; results and discussion read); checked 2026-10-02]
- 'Mathematical crystal chemistry: a formal theory for crystal structure prediction by generalized disjunctive programming', arXiv:2606.07927 (June 2026), and 'Mathematical crystal chemistry' arXiv:2404.14181 - competing mathematical-programming CSP line (Japanese group, per HTML affiliations). <https://arxiv.org/abs/2606.07927> [inspection: search snippet; checked 2026-10-02]
- A. Tsili et al., 'First order methods for geometric optimization of crystal structures', arXiv:2301.12941 (Adv. Theory Simul. 2024) - same Liverpool group follow-up (local methods). <https://arxiv.org/abs/2301.12941> [inspection: search snippet; checked 2026-10-02]

## TCPE-02: PESPlib periodic timetabling (railway/bus): improve certified DUAL bounds on the 23 open instances (all still have 30-50% gaps)

**field**: Transportation science

**subfield**: Periodic Event Scheduling Problem (PESP), public-transport timetabling, MIP dual bounds

**tier**: C

**tracks**: P, O

**question**: Raise the best known lower (dual) bound of any PESPlib instance (R1L1..R4L4, BL1..BL4, R1L1v..R4L4v and the other set-01..03 instances), ideally the bus instances BL1-BL4 whose dual bounds have received the least attention, with a bound that is independently checkable.

**strongest_known_result**: Primal side very active (Ramos, Aug 2026 entries). Dual side: flip/split cuts and forward-cycle-basis bounds by the ZIB group (2020-2023); gaps remain roughly 30-50% of the primal value on all instances.

**why_maybe_unresolved**: PESP is notoriously hard (modulo constraints); LP relaxations are weak. Dual-bound work is concentrated in one group and focused on railway instances; bus instances and variants have had fewer dual-bound attempts (to be verified).

**agent_advantage**: Pattern 5 (open benchmark instances) with pattern 2 (tedium/scale): a dual bound can be certified by a short certificate (e.g., a set of cycles with per-cycle exact sub-PESP optimal values that sum to a valid bound, or a MIP on a cycle subspace whose optimum is verified with an exact solver/VIPR). An agent can systematically enumerate cycle-packing decompositions and solve many small sub-PESPs exactly (a pattern that parallelizes over GitHub Actions), which is tedium-bound rather than insight-bound.

**minimal_publishable_improvement**: New best dual bounds for several PESPlib instances with a public certificate (cycle decomposition + exact sub-problem optima), or a structural reason why cycle-decomposition bounds plateau.

**public_data_or_benchmarks**: PESPlib instances, freely downloadable; license not stated on page (check before redistribution).

**verification_route**: Independent checker that (1) validates the cycle family is arc-disjoint (or weighted-feasible) in the event-activity network, (2) re-solves each sub-PESP exactly with a second solver (CP-SAT vs SCIP/HiGHS), (3) sums the bounds in exact arithmetic.

**required_tools**: OR-Tools CP-SAT, HiGHS/SCIP, networkx, Python

**compute_scale**: Medium: thousands of small MIPs; parallel across GitHub Actions shards.

**literature_saturation**: Medium-high on primal side; medium on dual side (one main group).

**competition_2024_2026**: Primal entries dated Aug 2026 (Ramos) show an active race (checked 2026-10-02). Dual-bound literature found 2020-2023; no 2025-2026 dual-bound paper found in one search (OPENNESS_UNCONFIRMED).

**safety_screen**: PASS

**ip_notes**: None; benchmark work.

**beneficiary**: Public-transport planners; timetabling research community.

**likely_venue_type**: ATMOS (OASIcs), Transportation Science, Public Transport, OR Letters

**reasons_to_reject_quickly**: ZIB group may already have stronger unpublished bounds; 30-50% gaps suggest bounds need new theory, and small improvements may be considered incremental; instance sizes (thousands of events) may exceed 4-CPU budgets for meaningful sub-problems.

**scout_promise**: 2

**sources**:

- PESPlib benchmark page (TimPassLib / Aalto mirror): tables of best primal (e.g., R1L1 29,824,049 Ramos 02/08/2026; BL1 6,134,104 Ramos 13/08/2026) and best lower bounds (R1L1 20,230,655; BL1 3,668,148; R4L4v 32,296,041); no instance marked optimal. <https://timpasslib.aalto.fi/pesplib.html> [inspection: full page (raw HTML re-read: R1L1 has 3664 events / 6386 activities, LB 20,230,655; BL1 LB 3,668,148, best 6,134,104 Ramos 13/08/2026; R4L4v LB 32,296,041, best 60,097,211 Ramos 02/08/2026; no license text on page); checked 2026-10-02]
- N. Lindner, B. Masing, 'On the split closure of the periodic timetabling polytope', arXiv:2306.02746 (June 2023), CC BY 4.0: split = flip inequalities; improved dual bounds for five PESPlib instances. <https://arxiv.org/abs/2306.02746> [inspection: abstract; checked 2026-10-02]
- B. Masing, N. Lindner, P. Ebert, forward cycle bases for PESP dual bounds (2023; improved dual bounds for 14 of 16 railway instances) - search snippet only, venue UNVERIFIED_FROM_MEMORY (SN Operations Research Forum 4(3) 2023 per IDEAS listing). <https://ideas.repec.org/a/spr/snopef/v4y2023i3d10.1007_s43069-023-00229-0.html> [inspection: search snippet; checked 2026-10-02]

## TCPE-12: PGLib-OPF v23.07: a certified global-optimality table for the small/medium AC-OPF instances (rigorous lower-bound certificates + interval-verified AC feasibility), resolving inconsistent gap reports such as case14_ieee_sad

**field**: Energy systems (transmission power grids)

**subfield**: AC optimal power flow; global optimization; convex relaxations (SOC/QC/SDP); certified numerics

**tier**: C

**tracks**: P, O

**question**: For every PGLib-OPF v23.07 instance up to a few hundred buses in all three operating modes (typ/api/sad), what is the certified global optimum (relative gap <= 1e-4, or exact enclosure), with (a) a lower bound whose validity is checked in exact/interval arithmetic (rounded SDP/SOC dual certificate or B&B tree) and (b) an incumbent whose AC feasibility is verified by interval Newton? Which published gap figures are inconsistent (e.g., a 2025 QC-B&B paper reports a residual 3.89% gap on case14_ieee_sad while other cases close)?

**strongest_known_result**: Many small PGLib cases are believed globally solved (Gopinath et al. 2020; spatial B&B 2025-2026), but certificates are floating-point solver outputs with tolerances, scattered across papers and library versions; no single verified table for v23.07 was found.

**why_maybe_unresolved**: Researchers report gaps from solver logs; rigorous (directed-rounding) verification of SDP/SOC bounds and of AC feasibility is rarely done, and library versions change instance data.

**agent_advantage**: Pattern 4 + 6 + 9: the agent can re-solve the small/medium cases with open tools (Ipopt for incumbents, QC/SOC + OBBT + spatial branching in a JuMP/Pyomo pipeline), then post-process each bound into a rigorous certificate (rational rounding of dual multipliers with a verified residual correction, as in Jansson-style verified SDP bounds) and verify incumbents with interval Newton. This is engineering-heavy and verification-cheap, and produces an open certified table (track O).

**minimal_publishable_improvement**: A versioned, independently verifiable optimality table for PGLib v23.07 up to N buses, flagging and explaining disagreements in published gaps; a short letter or data paper.

**public_data_or_benchmarks**: PGLib-OPF (Creative Commons Attribution 4.0 per repository LICENSE - to confirm), PowerModels.jl (BSD-3).

**verification_route**: Interval Newton/Krawczyk on the AC power-flow equations at the incumbent (feasibility with all limits), rigorous dual-bound evaluation in directed rounding (python-flint arb), cross-check with a second solver stack.

**required_tools**: Julia PowerModels + Ipopt (+ HiGHS/SCIP), Clarabel/SCS for conic relaxations, python-flint

**compute_scale**: Medium (<= 300-bus cases are minutes-hours; larger ones out of scope).

**literature_saturation**: High (LANL, Lasserre/Magron, Molzahn, Narimani, Charitopoulos groups).

**competition_2024_2026**: Active (2025 QC-B&B paper; June 2026 robust AC-OPF global optimization) - checked 2026-10-02.

**safety_screen**: PASS

**ip_notes**: None (benchmark verification).

**beneficiary**: Power-systems optimization community; solver developers needing trustworthy ground truth.

**likely_venue_type**: IEEE Trans. Power Systems letters, Electric Power Systems Research (PSCC), Optimization Online data note

**reasons_to_reject_quickly**: Crowded field with strong groups; certifying only small cases may be judged incremental; the case14_ieee_sad 3.89% figure might simply be a time-limit artifact.

**scout_promise**: 2

**sources**:

- PGLib-OPF BASELINE.md (v23.07 with PowerModels 0.19.9 / Ipopt): AC objective plus QC and SOC gaps per case; largest typical gaps include case8387_pegase (QC 54.6%), case6495_rte (15.1%), case30_ieee (18.8%); congested up to 38.8% (case3970_goc). No global-optimality status column. <https://github.com/power-grid-lib/pglib-opf/blob/master/BASELINE.md> [inspection: full page (WebFetch summary); checked 2026-10-02]
- M. Iranpour, M. R. Narimani, 'Scalable global optimization for AC-OPF via quadratic convex relaxation and branch-and-bound', arXiv:2505.18435v1 (24 May 2025): residual gaps e.g. case14_ieee_api 0.02%, case30_ieee 0.01%, case14_ieee_sad 3.89%; notes curse of dimensionality. <https://arxiv.org/abs/2505.18435> [inspection: HTML full text (WebFetch summary); checked 2026-10-02]
- S. Gopinath, H. L. Hijazi, T. Weisser, H. Nagarajan, M. Yetkin, K. Sundar, R. W. Bent, 'Proving global optimality of ACOPF solutions', arXiv:1910.03716 v3 (Feb 2020): closes the gap on 'a number of open instances' in PGLib/NESTA (earlier versions of the library). <https://arxiv.org/abs/1910.03716> [inspection: abstract; checked 2026-10-02]
- J. Wang, V. Magron, J. B. Lasserre, 'Certifying global optimality of AC-OPF solutions via sparse polynomial optimization' (CS-TSSOS), arXiv:2109.10005: 1% certification on PGLib instances up to 6515 buses (floating-point SDP). <https://arxiv.org/abs/2109.10005> [inspection: search snippet; checked 2026-10-02]
- Y. Yin, V. M. Charitopoulos, 'Global optimization of robust AC OPF' (LAPSE:2026.0277, June 2026): <0.01% certified gaps on standard PGLib cases for the robust variant. <https://psecommunity.org/LAPSE:2026.0277> [inspection: abstract; checked 2026-10-02]

## TCPE-13: Thomson problem for N = 7 electrons: computer-assisted proof that the pentagonal bipyramid is the global Coulomb-energy minimizer (rigorous results stop at N = 5, 6, 12)

**field**: Mathematical physics / physical chemistry (point-charge energy minimization)

**subfield**: Energy minimization on the sphere; interval branch-and-bound; Smale's 7th problem context

**tier**: C

**tracks**: P

**question**: Prove rigorously (with a checkable certificate) that the pentagonal bipyramid uniquely minimizes the Coulomb (1/r) energy of 7 points on the unit sphere.

**strongest_known_result**: Rigorous: N = 2, 3, 4, 6, 12 (classical / LP-bound and universal-optimality arguments), N = 5 (Schwartz, computer-assisted, 2013 and 2023+ revisions). N = 7: numerically certain, unproven (to the scout's knowledge).

**why_maybe_unresolved**: N = 7 is not universally optimal so LP/SDP bounds do not close it; configuration space after symmetry is 11-dimensional (vs 7 for N = 5), and Schwartz's N = 5 proof already needed heavy, carefully engineered interval computations.

**agent_advantage**: Patterns 1/3: the computation stopped at N = 5. A divide-and-conquer interval B&B with energy lower bounds over configuration boxes, symmetry normalization, and local uniqueness via Hessian positivity is mechanical but huge; GitHub Actions sharding could supply the volume Schwartz obtained via distributed computing. Certificates (box lists + bounds) are re-checkable.

**minimal_publishable_improvement**: A complete certified proof for N = 7 (Coulomb), or a certified reduction (e.g., excluding all configurations outside an explicit neighborhood of the bipyramid) as a partial result.

**public_data_or_benchmarks**: None needed.

**verification_route**: Independent re-evaluation of every leaf box in a second interval library; uniqueness via Krawczyk + Hessian PD; mutation tests.

**required_tools**: Julia IntervalArithmetic.jl or C++ with MPFI/Boost.Interval, python-flint for checking

**compute_scale**: High and uncertain (possibly 1e11+ boxes); pilot on N = 5 reproduction first.

**literature_saturation**: Low (essentially one mathematician on the rigorous side), but the problem is well known.

**competition_2024_2026**: Schwartz revised the N = 5 work in Sep 2026 (arXiv versions) - checked 2026-10-02; no N = 7 activity found.

**safety_screen**: PASS

**ip_notes**: None.

**beneficiary**: Mathematical physics / discrete geometry; benchmark for rigorous global optimization (related to TCPE-04 Lennard-Jones toolkit).

**likely_venue_type**: Experimental Mathematics, Discrete & Computational Geometry, J. Global Optimization

**reasons_to_reject_quickly**: Compute requirements may be orders of magnitude beyond budget; needs a genuinely clever reduction (Schwartz-type symmetrization) rather than brute force; overlaps in toolkit with TCPE-04 (do at most one of the two first).

**scout_promise**: 2

**sources**:

- R. E. Schwartz, 'Divide and conquer: a distributed approach to five point energy minimization', arXiv:2301.05090 (v1 Jan 2023, latest revision Sep 2026): rigorous computer-assisted proof of the Melnyk-Knop-Smith phase transition for 5 points and of Thomson's 5-electron case; no extension to 6-7 points discussed. <https://arxiv.org/abs/2301.05090> [inspection: abstract; checked 2026-10-02]
- R. E. Schwartz, 'The 5 electron case of Thomson's problem', arXiv:1001.3702 (Experimental Math. 2013, UNVERIFIED_FROM_MEMORY for venue). <https://arxiv.org/abs/1001.3702> [inspection: search snippet; checked 2026-10-02]
- Searches on 2026-10-02 ('Thomson problem seven points proof', 2025-2026) found no rigorous N = 7 proof; Wikipedia/MathPages describe N = 7 pentagonal bipyramid as the numerically known minimizer. <https://en.wikipedia.org/wiki/Thomson_problem> [inspection: search snippet; checked 2026-10-02]

## TCPE-R1: REJECTED_SAFETY: performance-oriented structure prediction/optimization of energetic (explosive) materials considered as a CSP extension; weapons-adjacent, no further work.

## Scope, method and de-duplication notes

- Date of all checks: 2026-10-02. Inspection levels are recorded per source; "WebFetch summary" means the page was opened but read through an automatic summarizer, so exact figures should be re-read before use.
- De-duplication: titles of the 55 leads in `raw_leads.json` and of all records in the other `LITERATURE/scout_*.jsonl` files were read first. Overlaps avoided: central configurations, N-vortex, SAW/percolation/dimer/Klarner constants (scout_tierC_sciences S5-01..06), reliability/combinatorial optimization (S3-*), queueing (S2-*), biomedical (BHO-*). TCPE-06 (ice entropy) uses the same transfer-matrix toolkit as S5-05 (dimer constant), but it is a different model and question. TCPE-04 (LJ_7) and TCPE-13 (Thomson N = 7) share an interval-B&B toolkit; at most one should be piloted first. TCPE-01 and TCPE-08 are both about Kuramoto networks, but they ask different questions: the real-root count for n = 4 versus the graph-density threshold.
- Labels: every PASS lead is `LEAD` / `OPENNESS_UNCONFIRMED`. None has reached ladder level 1. Nothing here is a result.

## Considered and dropped (not leads)

- GNoME "new materials" novelty/disorder audit: already done at scale. Alexandria 2025 (arXiv:2512.09169) predicts disorder for 59-65% of GNoME ternaries, and arXiv:2606.30967 (June 2026) is a further analysis. Cheetham-Seshadri (Chem. Mater. 2024, doi:10.1021/acs.chemmater.4c00643) sampled 250 + 10 entries. Crowded, so dropped.
- UnitCommitment.jl SCUC benchmarks: instances are routinely solved to MIP tolerance, so there is no clean open-instance target. Dropped.
- Electric VRP (WCCI-2020 CEVRP, 17 instances) and CARP egl-large: heuristic upper-bound races. These belong to Tier-A routing scouts. Dropped here.
- Braess-link detection on TNTP networks: has been studied (e.g., stable dynamic model on Anaheim, 2024) and has low publishability. Dropped.
- Lieb-Oxford constant (bounds 1.4442 <= C_LO <= 1.5765): improving it needs deep analysis with no clear computational lever. Fixed-N existence and monotonicity was just proved (arXiv:2608.17155, Aug 2026). Dropped.
- Rigorous 3D Ising T_c bounds: no current primary source located in this pass. Deferred.
- Binary sphere packing at r = sqrt2 - 1 (Fernique-Pchelina, arXiv:2505.14110, revised June 2026): the upper bound is 0.81254 against a conjectured 0.793. Closing that gap needs a Hales-scale program, so it is folded into TCPE-05 as context and is not a separate lead.

