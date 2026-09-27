# Scout S5 — Tier C: Other Computationally Tractable Sciences

Scout run date: 2026-09-27. Scope (Tier C): (1) celestial mechanics and dynamical systems with computer-assisted proofs; (2) computational physics with rigorous numerics (percolation, connective constants, lattice-model constants, exact enumeration); (3) computational chemistry / chemical graph theory / materials with exact enumeration; (4) systems biology outside mass-action multistationarity/oscillation classification (Boolean networks, identifiability, ACR); (5) epidemiological, ecological, transportation and energy systems with exact models or public data.

Excluded by instruction (earlier repositories): three-body statistical outcomes (Stone–Leigh), chemical reaction network multistationarity/Hopf classification, dual phosphorylation, Hadwiger–Nelson, Tammes problem, tetrahedron kissing number.

Inspection levels: `full_text` (opened and read the relevant part of the paper/page), `abstract` (opened the abstract page), `metadata` (bibliographic page only), `snippet` (search-result snippet only). `UNVERIFIED_FROM_MEMORY` marks recollections not confirmed by a source opened or seen in this run; these are never counted as sources.

Machine-readable companion: `scout_tierC_sciences.jsonl` (one JSON object per lead, keys as specified by the scouting brief).

---

## Leads

### S5-01 — Rigorous full listing of central configurations of 8 equal masses in the plane (or 7 in space)

- **Field / subfield:** Celestial mechanics / Central configurations; interval Krawczyk computer-assisted proofs (tier C)
- **Status:** `LEAD`; confidence open: **high**; promise: **3/5**
- **Question / gap:** Give a computer-assisted proof of the complete list (count up to similarity/symmetry) of central configurations (CCs) of the planar Newtonian n-body problem with n = 8 equal masses (and/or the spatial problem with n = 7 equal masses). Weaker unit: the complete rigorous list of reflection-symmetric planar CCs for n = 8, 9, 10.
- **Strongest known result:** Planar equal masses: rigorous complete listing for n = 5, 6, 7 (all have a reflection symmetry); for n = 8, 9, 10 only existence of asymmetric CCs is proved. Spatial equal masses: complete listing for n = 5, 6. Non-rigorous listings exist (Moeckel n <= 8, Ferrario n <= 10, per search snippets).
- **Why maybe unresolved:** Authors state the exclusion search is infeasible for n = 8 with their method: each extra body multiplies the number of boxes by about 4*10^4, and n = 7 already took about 100 single-thread hours. A follow-up search (2023-2026) found no n = 8 planar or n = 7 spatial listing; the group's 2026 work moved to unequal five-body masses.
- **Minimal publishable improvement:** (i) Full rigorous planar n = 8 listing via a new exclusion strategy (e.g., a priori mutual-distance bounds, working in reduced symmetric coordinates, or Morse/degree counting to certify that the found CCs are all), or (ii) the complete rigorous list of CCs with a reflection symmetry for n = 8..10 (dimension roughly halved), plus Krawczyk certification of all numerically known CCs. Either is a CMDA/SIADS-type paper.
- **Public data / benchmarks:** No data needed; numerical lists of Moeckel/Ferrario serve as targets. Moczurad–Zgliczynski published code accompanies their papers (UNVERIFIED_FROM_MEMORY that code is public).
- **Independent verification:** Yes. Existence/uniqueness boxes are interval-Krawczyk certificates re-checkable with any interval library (arb/flint, CAPD, mpmath.iv); exclusion part is a box tree that can be re-run.
- **Tools:** Interval arithmetic (python-flint arb or CAPD in C++), Krawczyk operator, branch-and-bound over configuration space, symmetry reduction; optionally homotopy continuation for candidate generation.
- **Compute scale:** Naive extension is ~10^6 CPU-hours (infeasible); requires an algorithmic improvement. The symmetric-only listing is plausibly days on 4 CPUs.
- **Literature saturation:** Moderate: a small, expert group owns the line; methods are published.
- **Competition 2024–2026:** Medium-high: Moczurad and Zgliczynski published related work in Jan/Jul 2026 and are the natural people to do n = 8.
- **Likely publication type:** Journal article (Celestial Mech. Dyn. Astron., SIAM J. Appl. Dyn. Syst., J. Nonlinear Sci.).
- **Reasons to reject quickly:** Full n = 8 needs a genuine algorithmic breakthrough; incumbent group may scoop; symmetric-only result is a weaker unit.
- **Sources:**
  - M. Moczurad, P. Zgliczynski (2019). *Central configurations in planar n-body problem with equal masses for n = 5, 6, 7*. Celestial Mechanics and Dynamical Astronomy (arXiv v2). arXiv:1812.07279; doi:10.1007/s10569-019-9920-6. <https://arxiv.org/html/1812.07279> — inspection: `full_text`; peer-reviewed: True; accessed 2026-09-27. Relevance: Establishes the n=5,6,7 planar listing; states n=8 was not achievable and why (box-count blow-up).
  - M. Moczurad, P. Zgliczynski (2020). *Central configurations in spatial n-body problem for n = 5, 6 with equal masses*. Celestial Mechanics and Dynamical Astronomy 132:56. arXiv:2006.06768; doi:10.1007/s10569-020-09993-1. <https://arxiv.org/abs/2006.06768> — inspection: `abstract`; peer-reviewed: True; accessed 2026-09-27. Relevance: Spatial n=5,6 done, so the first open spatial case is n=7.
  - M. Moczurad, P. Zgliczynski (2026). *Central Configurations with Unequal Masses: Finiteness in Several Exceptional Cases of Five Bodies*. arXiv preprint (v2 July 2026). arXiv:2601.01165. <https://arxiv.org/abs/2601.01165> — inspection: `abstract`; peer-reviewed: False; accessed 2026-09-27. Relevance: Shows the same group is active in 2026 (competition signal); no n=8 equal-mass listing reported.
- **Quotes:**
  - Moczurad–Zgliczynski (arXiv:1812.07279 abstract): "We give a computer assisted proof of the full listing of central configuration for n-body problem for Newtonian potential on the plane for n=5,6,7 with equal masses. We show all these central configurations have a reflective symmetry with respect to some line. For n=8,9,10 we establish the existence of central configurations without any reflectional symmetry."
  - Same paper (full text): "For this reason we were not able to obtain a rigorous listing of CCs for n=8."
  - Same paper (full text): "adding a new body in [−1,1]×[−1,1] multiplies the number of boxes to be examined by (2/10−2)²=4⋅10⁴"
  - Same paper (full text): "for n=5 the computations were done in 24 seconds, for n=6 it took about one hour to get the result, while for n=7 we needed almost a hundred hours"
  - arXiv:2006.06768 abstract: "We present a computer assisted proof of the full listing of central configurations for spatial n-body problem for n = 5 and 6, with equal masses."

### S5-02 — Complete rigorous list of relative equilibria of N = 5, 6 (7) identical point vortices; settle Kim's five-vortex stability conjecture

- **Field / subfield:** Celestial mechanics / dynamical systems / Planar N-vortex problem (logarithmic-potential relative equilibria); interval Krawczyk CAPs; Morse index (tier C)
- **Status:** `LEAD`; confidence open: **medium**; promise: **4/5**
- **Question / gap:** For N = 5 identical point vortices in the plane, list all relative equilibria up to rotation, scaling and relabelling, with a computer-assisted proof of completeness, and determine which are (nonlinearly) stable. In particular, prove or refute Kim's Remark 1.5 conjecture that the two configurations found by Mayer (floating magnets) are the only stable five-vortex configurations. Extend to N = 6 and 7.
- **Strongest known result:** N = 4 identical vortices: exactly three relative equilibria (square, collinear, equilateral triangle with centre), Gröbner-based (Hampton–Roberts–Santoprete 2014) and analytic (Kim 2026). N >= 5: no complete rigorous classification found; only special symmetric families (rings, (1+N) problems, crown configurations) and sphere ring branches (CMP 2024).
- **Why maybe unresolved:** The Sept 2026 paper on N = 4 explicitly poses the five-vortex stability statement as a conjecture (Remark 1.5), which indicates no complete N = 5 classification exists. The central-configuration CAP machinery (Moczurad–Zgliczynski) has, as far as the searches show, not been applied to the vortex (log) potential.
- **Minimal publishable improvement:** Computer-assisted proof of the complete list of relative equilibria for N = 5 identical vortices (count up to symmetry, each certified by Krawczyk), with rigorous eigenvalue enclosures proving which are linearly/nonlinearly stable; this proves or refutes Kim's conjecture. N = 6 (and 7 if feasible) as extensions.
- **Public data / benchmarks:** None needed; numerical 'vortex crystal' catalogues (Aref et al. 2003, Campbell–Ziff 1978, UNVERIFIED_FROM_MEMORY) serve as cross-checks.
- **Independent verification:** Yes: Krawczyk boxes and exclusion trees are re-checkable in any interval library; Hessian/eigenvalue enclosures certify Morse indices.
- **Tools:** Interval arithmetic (python-flint arb, mpmath.iv, or CAPD), Krawczyk operator, branch-and-bound with symmetry reduction (fix centre of vorticity, rotation, scale), rigorous eigenvalue enclosure.
- **Compute scale:** N = 5: minutes to hours; N = 6: hours; N = 7: plausibly days on 4 CPUs (by analogy with the Newtonian timings).
- **Literature saturation:** Low for complete listings of identical-vortex relative equilibria; high for special families.
- **Competition 2024–2026:** Medium: Kim (Sept 2026) works analytically on N = 4 and flags N = 5; the sphere CAP group (CMP 2024) and Moczurad–Zgliczynski could extend. No planar N = 5 listing found.
- **Likely publication type:** Journal article (J. Nonlinear Sci., SIAM J. Appl. Dyn. Syst., Physica D, Nonlinearity).
- **Reasons to reject quickly:** If an older complete numeric-plus-rigorous N = 5 list exists in the vortex literature (e.g., in Aref's reviews) the novelty reduces to the stability conjecture; logarithmic potential near-collision exclusion needs care (though Roberts 2018 shows no accumulation on collisions for positive circulations).
- **Sources:**
  - Woojin Kim (2026). *Classification of Stationary Configurations of Four Identical Point Vortices*. arXiv preprint (Sept 2026). arXiv:2609.15090. <https://arxiv.org/html/2609.15090> — inspection: `full_text`; peer-reviewed: False; accessed 2026-09-27. Relevance: States the five-vortex stability conjecture (Remark 1.5); N = 4 identical case is only just being given an analytical classification.
  - G. E. Roberts (2018). *Morse Theory and Relative Equilibria in the Planar n-Vortex Problem*. Archive for Rational Mechanics and Analysis 228(1), 209-236. arXiv:1709.01242. <https://arxiv.org/abs/1709.01242> — inspection: `abstract`; peer-reviewed: True; accessed 2026-09-27. Relevance: For positive circulations, Morse index of the restricted Hamiltonian equals the number of pairs of real eigenvalues: gives a checkable stability criterion for every certified relative equilibrium.
  - M. Moczurad, P. Zgliczynski (2019). *Central configurations in planar n-body problem with equal masses for n = 5, 6, 7*. Celestial Mechanics and Dynamical Astronomy. arXiv:1812.07279. <https://arxiv.org/html/1812.07279> — inspection: `full_text`; peer-reviewed: True; accessed 2026-09-27. Relevance: Template method (Krawczyk + exclusion) that transfers directly to the logarithmic potential; n = 5 took 24 s, n = 7 about 100 h single thread for the Newtonian case.
  - (authors not recorded; CMP 2024) (2024). *Determination of stable branches of relative equilibria of the N-vortex problem on the sphere*. Communications in Mathematical Physics. arXiv:2309.04320; doi:10.1007/s00220-024-05220-2. <https://arxiv.org/pdf/2309.04320> — inspection: `snippet`; peer-reviewed: True; accessed 2026-09-27. Relevance: Closest CAP competitor: interval-arithmetic enclosures and stability of ring-type branches on the sphere for 5 <= N <= 12, not a complete planar listing.
  - M. Hampton, G. E. Roberts, M. Santoprete (2014). *Relative Equilibria in the Four-Vortex Problem with Two Pairs of Equal Vorticities*. Journal of Nonlinear Science 24, 39-. doi:10.1007/s00332-013-9184-3. <https://link.springer.com/article/10.1007/s00332-013-9184-3> — inspection: `snippet`; peer-reviewed: True; accessed 2026-09-27. Relevance: Gröbner-basis classification for N = 4 (includes four identical vortices: exactly three configurations, per Kim 2026).
- **Quotes:**
  - Kim 2026 (arXiv:2609.15090 abstract): "We find and classify every stationary configuration of the system of four identical point vortices in the plane. Up to the natural symmetries of the system, there are exactly three configurations, which are relative equilibria: a square, a collinear configuration, and an equilateral triangle with a central vortex."
  - Kim 2026, Remark 1.5 'Conjecture on five-vortex system' (full text): "It is natural to expect that the two configurations that Mayer found on five magnets are the only stable configurations in the five-vortex system."
  - Kim 2026 (full text): "The specific case of four identical vorticities was previously analyzed as a subcase within a broader study by Hampton, Roberts, and Santoprete."
  - Roberts 2018 abstract: "For the case of positive circulations, we prove that the Morse index of a critical point of the Hamiltonian restricted to a level surface of the angular impulse is equal to the number of pairs of real eigenvalues of the corresponding relative equilibrium periodic solution."

### S5-03 — Tighten the rigorous upper bound on the self-avoiding-walk connective constant of the simple cubic lattice (4.73871, unchanged since 2000) with a certified Perron-root bound

- **Field / subfield:** Computational physics (rigorous numerics) / Self-avoiding walks; connective constants; transfer-matrix / automaton upper bounds (tier C)
- **Status:** `LEAD`; confidence open: **medium**; promise: **3/5**
- **Question / gap:** Improve the rigorous upper bound mu(Z^3) <= 4.73871 (Pönitz–Tittmann 2000) for the SAW connective constant on the simple cubic lattice (numerical estimate about 4.684) by transplanting Couronné's 2022 modified Pönitz–Tittmann automaton (which lowered the Z^2 bound from 2.679192 to 2.662343) or Alm's matrix method to Z^3 (and similarly for the triangular lattice), and publish the bound with an exactly checkable Perron-root certificate.
- **Strongest known result:** Z^3: 4.57213 <= mu <= 4.73871 (lower: Hara–Slade–Sokal-type bridge bound 1993; upper: Pönitz–Tittmann 2000), per search snippet. Z^2: 2.62002 <= mu <= 2.662343 (Couronné 2022 upper), estimate 2.63815853. He (2025) validates Alm-type bounds for Z^3 but reports no improvement of unweighted bounds.
- **Why maybe unresolved:** Couronné's improvement was only for Z^2; He's 2025 tool reproduces Alm (1993) tables; Kim–Pinna 2025 treat other walk models. No post-2000 improvement of the Z^3 SAW upper bound surfaced in two searches.
- **Minimal publishable improvement:** A new rigorous upper bound for mu(Z^3) below 4.73871 (and/or for the triangular lattice) with a released automaton and a positive Perron vector v such that (A v)_i <= lambda v_i holds in exact/rational arithmetic. A short J. Phys. A / J. Stat. Phys. / Electron. J. Combin. note.
- **Public data / benchmarks:** Open-source Alm-type code (github qhe28/weighted_connective_constant); Pönitz–Tittmann and Couronné automaton descriptions.
- **Independent verification:** Yes, and cheaply: given the (sparse) transfer matrix/automaton and a positive vector, the Collatz–Wielandt inequality certifies the Perron root bound; checking is linear in the matrix size.
- **Tools:** C/Rust for automaton construction (loops-avoiding walks up to length L), sparse power iteration, exact rational or interval check of the Collatz–Wielandt certificate.
- **Compute scale:** Memory-bound; Z^3 automata grow fast with loop length, so the reachable L on 4 CPUs/tens of GB decides the size of the improvement. Hours to days.
- **Literature saturation:** Medium: a classical topic with few recent rigorous-bound papers.
- **Competition 2024–2026:** Medium: Couronné (2022), He (2025), Kim–Pinna (2025) have the tooling and could do Z^3 next.
- **Likely publication type:** Short journal article (J. Phys. A, J. Stat. Phys., Electron. J. Combin.).
- **Reasons to reject quickly:** Improvement may be small (third decimal); if Couronné or He has already posted a Z^3 or triangular extension the unit disappears; incremental-bound papers are modest-venue.
- **Sources:**
  - Olivier Couronné (2022). *New upper bound for the connective constant for square-lattice self-avoiding walks*. arXiv preprint (math.CO). arXiv:2211.16146. <https://arxiv.org/abs/2211.16146> — inspection: `abstract`; peer-reviewed: unknown; accessed 2026-09-27. Relevance: Shows the automaton method still has slack: Z^2 upper bound improved after 22 years by using loops up to length 26.
  - Qidong He (2025). *Upper bounds for the connective constant of weighted self-avoiding walks*. arXiv preprint. arXiv:2508.01993. <https://arxiv.org/html/2508.01993v2> — inspection: `full_text`; peer-reviewed: unknown; accessed 2026-09-27. Relevance: Public Alm-type software (github qhe28/weighted_connective_constant) for square/triangular/cubic; does NOT improve unweighted bounds (validates against Alm 1993).
  - Sun Woo P. Kim, Gabriele Pinna (2025). *Existence and bounds of growth constants for restricted walks, surfaces, and generalisations*. arXiv preprint. arXiv:2509.04568. <https://arxiv.org/html/2509.04568> — inspection: `abstract`; peer-reviewed: unknown; accessed 2026-09-27. Relevance: Related 2025 activity (self-osculating walks, self-avoiding surfaces); does not improve SAW bounds.
  - (search-result snippet; attributes lower bound to Hara et al. 1993 and upper bound to Pönitz & Tittmann 2000) (2025). *Snippet: 'The connective constant for self-avoiding walks on the cubic lattice is bounded as 4.57213 <= mu <= 4.73871'*. search result (arXiv 2509.04568 PDF / related). arXiv:2509.04568. <https://arxiv.org/pdf/2509.04568> — inspection: `snippet`; peer-reviewed: unknown; accessed 2026-09-27. Relevance: Current rigorous interval for Z^3.
- **Quotes:**
  - Couronné 2022 abstract (as rendered): by "modifying the automaton used by Pönitz and Tittman, and considering loops of length up to 26," the author obtains "2.662343 as an upper bound for the connective constant in the lattice Z²".
  - Search snippet: "The connective constant for self-avoiding walks on the cubic lattice is bounded as 4.57213 ≤ μ ≤ 4.73871" (attributed to Hara et al. 1993 and Pönitz and Tittmann 2000).
  - He 2025 (full text): "The closed-form expressions in Tables 1, 2, and 3 indeed agree in this sense with the bounds given in [1], Tables 3, 4, and 9."
  - He 2025 (full text): "in contrast to the unweighted case, there does not appear to be a concerted effort dedicated to the study of weighted SAWs and connective constants."

### S5-04 — First improvement since 1996 of the rigorous lower bound 0.556 for square-lattice site percolation (and tighter hexagonal/Archimedean site bounds) by exact finite computations

- **Field / subfield:** Computational physics (rigorous numerics) / Percolation thresholds; substitution method; 1-independent/finite-box criteria; exact polynomial comparisons (tier C)
- **Status:** `LEAD`; confidence open: **high**; promise: **3/5**
- **Question / gap:** Raise the rigorous lower bound p_c^site(Z^2) >= 0.556 (van den Berg–Ermakov 1996; numerical value 0.592746) or lower the upper bound 0.666894 (Wierman–Oberly 2024); similarly narrow 0.656246 < p_c^site(hexagonal) < 0.739695 (Wierman 2022). Any certified improvement with exact (rational/polynomial) verification counts.
- **Strongest known result:** Square site: 0.556 <= p_c <= 0.666894 (lower 1996; upper 2024, first improvement since 1995). Hexagonal site: 0.656246 < p_c < 0.739695 (2022). Numerical values 0.592746 and 0.697040 (UNVERIFIED_FROM_MEMORY for the numerical values).
- **Why maybe unresolved:** Lower bound unchanged for three decades; the only active rigorous program (Wierman et al.) targets upper bounds via substitution. Follow-up search (2023-2026) found only Monte Carlo threshold studies, no new rigorous lower bound.
- **Minimal publishable improvement:** Any certified new bound, e.g. p_c^site(Z^2) > 0.556 + delta. Candidate routes: (a) matching-lattice duality p_c^site(Z^2) + p_c^site(Z^2 with diagonals) = 1, so an upper bound for the 8-neighbour matching lattice gives a lower bound for Z^2 (route UNVERIFIED_FROM_MEMORY; check applicability of the substitution method to non-planar matching lattices); (b) exact transfer-matrix evaluation of finite-box crossing polynomials fed into 1-independent comparison criteria (Balister–Bollobás–Walters style) instead of Monte Carlo; (c) larger substitution bases with more compute for hexagonal or Archimedean site models.
- **Public data / benchmarks:** None needed; high-precision numerical thresholds (Jacobsen, Newman–Ziff) give targets.
- **Independent verification:** Yes: bounds reduce to finite stochastic-ordering checks or polynomial inequalities on [0,1] with rational coefficients, verifiable by exact arithmetic/Sturm sequences.
- **Tools:** Exact polynomial arithmetic (python-flint fmpq_poly), transfer matrices for crossing probabilities, LP/network-flow for stochastic domination, Sturm/interval root isolation.
- **Compute scale:** Hours to days on 4 CPUs for moderate bases; state space of transfer matrices is the limiting factor.
- **Literature saturation:** Low-medium: few groups work on rigorous bounds; most activity is numerical.
- **Competition 2024–2026:** Low-medium: essentially Wierman's group (upper bounds).
- **Likely publication type:** Journal article (J. Phys. A, Combin. Probab. Comput., Electron. J. Probab. for a method paper) or proceedings (Congressus Numerantium level for small improvements).
- **Reasons to reject quickly:** Lower-bound methods are more delicate than upper-bound substitution; improvements may be tiny; the matching-lattice route needs a theory check before any compute.
- **Sources:**
  - J. C. Wierman, S. P. Oberly (2024). *A New Upper Bound for the Site Percolation Threshold of the Square Lattice*. Combinatorics, Graph Theory and Computing (SEICCGTC 2022), Springer Proc. Math. Stat. 462. doi:10.1007/978-3-031-62166-6_9. <https://link.springer.com/chapter/10.1007/978-3-031-62166-6_9> — inspection: `snippet`; peer-reviewed: True; accessed 2026-09-27. Relevance: Current best upper bound 0.666894; method = substitution method with computational reductions; shows the program is alive but in modest venues.
  - J. C. Wierman (2022). *New bounds for the site percolation threshold of the hexagonal lattice*. Journal of Physics A: Mathematical and Theoretical 55(22). doi:10.1088/1751-8121/ac6916. <https://iopscience.iop.org/article/10.1088/1751-8121/ac6916> — inspection: `abstract`; peer-reviewed: True; accessed 2026-09-27. Relevance: Hexagonal site bounds 0.656246 < p_c < 0.739695 via substitution method with graph-welding, symmetry, non-crossing partitions and network flows.
  - J. van den Berg, A. Ermakov (1996). *A new lower bound for the critical probability of site percolation on the square lattice*. Random Structures & Algorithms (CWI repository record). CWI pub 4915. <https://ir.cwi.nl/pub/4915> — inspection: `snippet`; peer-reviewed: True; accessed 2026-09-27. Relevance: Source of the 0.556 lower bound (modified Menshikov–Pelikh method).
  - K. Malarz et al. (2025). *Lower limit of percolation threshold on a square lattice with complex neighborhoods*. Entropy 27(4):361 / arXiv:2503.16703. arXiv:2503.16703. <https://arxiv.org/abs/2503.16703> — inspection: `snippet`; peer-reviewed: True; accessed 2026-09-27. Relevance: Follow-up search result: 2023-2025 activity is Monte Carlo (non-rigorous), not rigorous bounds.
- **Quotes:**
  - Wierman–Oberly 2024 (search snippet of abstract): the paper reduces "the upper bound for the site percolation threshold of the square lattice from 0.679492 to 0.666894, providing the first improvement since 1995"; "The bound is obtained by using the substitution method with new computational reductions which make calculations for site models more efficient."
  - Wierman 2022 abstract: "The site percolation threshold of the hexagonal lattice satisfies 0.656 246 < pc < 0.739 695."
  - Wierman 2022 abstract (as rendered): the method uses "computational reductions involving graph-welding, symmetry, non-crossing partitions, and network flow computations".
  - Search snippet (CPC substitution-method paper): "The rigorous bounds for site percolation on the square lattice are pc ≥ 0.556, due to van den Berg and Ermakov, and pc ≤ 0.679492, due to Wierman."

### S5-05 — 3D dimer constant: rigorous bounds [0.441075, 0.452130] vs conflicting numerical estimates (0.446 / 0.44715 / 0.44988) — certify a bound that discriminates

- **Field / subfield:** Computational physics (rigorous numerics) / Dimer model on Z^3; transfer-matrix Perron-root bounds; permanents of regular bipartite graphs (tier C)
- **Status:** `LEAD`; confidence open: **high**; promise: **4/5**
- **Question / gap:** Improve the rigorous bounds on the cubic-lattice dimer constant l_3 (per-site entropy of perfect matchings of Z^3): lower bound 0.441075 (Csikvári 2016, first improvement since Minc 1983) and upper bound 0.452130 (He, July 2026). Target: a rigorous upper bound below 0.44988 (refuting the 2018 tensor-network estimate) or a rigorous lower bound above 0.44715 (refuting the 2022 TRG estimate), or any certified improvement of the stagnant lower bound.
- **Strongest known result:** 0.441075 <= l_3 <= 0.452130 (lower: Csikvári 2016, = (1/2)log(5^5/6^4) + 0.001 per He's text; upper: He 2026). Non-rigorous: Nagle 1966 l_3 ~ 0.446; Vanderstraeten–Vanhecke–Verstraete 2018 l_3 ~ 0.44988452; Otsuka–Akutsu 2022 l_3 ~ 0.44715.
- **Why maybe unresolved:** Lower bound has moved only 0.001 above the Minc/Schrijver bound in 43 years; He (2026) states further upscaling of earlier transfer-matrix approaches is computationally prohibitive and does not claim to separate the numerical estimates. The numerical literature disagrees at the third decimal, so any certified bound in (0.44715, 0.44988) settles a real disagreement.
- **Minimal publishable improvement:** (a) A certified lower bound l_3 >= 0.4420+ via transfer matrices on periodic slabs with Friedland-type symmetric-matrix inequalities (lambda(T^{p+2r})/lambda(T^{2r})) and exact/interval Perron-root lower bounds; or (b) an upper bound below 0.44988 using He's diagonal transfer layers with larger cross-sections. Either is a J. Stat. Phys./Electron. J. Combin./Annales IHP D paper, strongest if it rules out one numerical estimate.
- **Public data / benchmarks:** None needed; numerical estimates above as targets.
- **Independent verification:** Yes: Perron-root bounds of explicit nonnegative (symmetric) matrices are certified by Collatz–Wielandt vectors or Rayleigh quotients in rational/interval arithmetic.
- **Tools:** Sparse transfer matrices for dimer coverings of k x l x infinity slabs (C/Rust), power/Lanczos iteration, python-flint arb for certified eigenvalue bounds, symmetry reduction.
- **Compute scale:** Transfer-matrix state space 2^{kl} per layer; cross-sections up to about 6x6 (2^36 states, with symmetry reduction) are at the edge of 4 CPUs; days.
- **Literature saturation:** Low-medium; the lower-bound side is nearly untouched.
- **Competition 2024–2026:** Medium-high for the upper bound (He, July–Aug 2026, same author as 2025 weighted-SAW bounds); low for the lower bound.
- **Likely publication type:** Journal article (J. Stat. Phys., Electron. J. Combin., Combin. Probab. Comput.).
- **Reasons to reject quickly:** Transfer-matrix lower bounds in 3D may converge too slowly to beat 0.441075 at feasible sizes; He may already be extending his upper bound.
- **Sources:**
  - Qidong He (2026). *A new upper bound on the dimer constant of Z^3*. arXiv preprint (v2 Aug 2026). arXiv:2607.28810. <https://arxiv.org/html/2607.28810> — inspection: `full_text`; peer-reviewed: False; accessed 2026-09-27. Relevance: Current upper bound 0.452130 (previous 0.457547, Lundow 2001); lists lower bound and the three conflicting numerical estimates.
  - S. Friedland et al. (search results on monomer-dimer entropy) (2011). *Monomer-dimer entropy bounds in d = 3 (Friedland–Peled; later improvements to [0.78595, 0.78599])*. various (search snippets). n/a. <http://homepages.math.uic.edu/~friedlan/colhu.pdf> — inspection: `snippet`; peer-reviewed: unknown; accessed 2026-09-27. Relevance: Shows the monomer-dimer (not pure dimer) 3D entropy is already pinned to 4 digits, so the pure dimer constant is the loose one.
- **Quotes:**
  - He 2026 abstract: "We prove that the dimer constant of the cubic lattice is bounded above by 0.452130, improving the previous best upper bound of 0.457547 obtained by Lundow (2001) using the transfer-matrix method of Ciucu (1998)."
  - He 2026 (full text): "The lower bound was obtained by Csikvári [5] in 2016 and constituted the first improvement since 1983 over the original bound of Minc [16], which followed from Schrijver's theorem [19]"
  - He 2026 (full text): "In 2018, Vanderstraeten–Vanhecke–Verstraete [23] reported the estimate ℓ3≈0.44988452 based on tensor-network methods."
  - He 2026 (full text): "in 2022, Otsuka–Akutsu [18] estimated ℓ3≈0.44715 using tensor renormalization group techniques."
  - He 2026 (full text): "Further upscaling remains computationally prohibitive" (about earlier transfer-matrix approaches).

### S5-06 — Klarner's constant (polyomino growth): push the rigorous upper bound 4.5238 down (true value about 4.06)

- **Field / subfield:** Computational physics (rigorous numerics) / lattice animals / Polyomino growth constant; Klarner–Rivest twig method; convolution recurrences (tier C)
- **Status:** `LEAD`; confidence open: **high**; promise: **2/5**
- **Question / gap:** Lower the rigorous upper bound on Klarner's constant lambda (growth rate of polyominoes), currently 4.5238 (Bui 2025/2026, improving Barequet–Shalah's 4.5252), towards the estimated 4.06, by combining Bui's convolution-recurrence framework with deeper Klarner–Rivest-type local-neighbourhood enumeration.
- **Strongest known result:** Lower bound about 4.0025 (Barequet–Rote–Shalah 2016; UNVERIFIED_FROM_MEMORY value) and upper bound 4.5238 (Bui); numerical estimate about 4.06.
- **Why maybe unresolved:** Upper bound gap ~0.46 is huge relative to the lower-bound gap; Bui's abstract stresses the method replaces 'trillions of configurations' with a concise system, suggesting room when combined with more computation.
- **Minimal publishable improvement:** A certified upper bound below about 4.50 (clearly beyond Bui) with an exactly checkable certificate (root of an explicit generating-function inequality).
- **Public data / benchmarks:** Polyomino counts (OEIS A001168, Jensen's enumeration to n = 56+; UNVERIFIED_FROM_MEMORY) for sanity checks.
- **Independent verification:** Yes: bounds reduce to the radius of convergence of an explicit rational/algebraic generating function; checkable with exact arithmetic.
- **Tools:** Enumeration of local neighbourhoods/twigs (C/Rust), generating-function manipulation (sympy/flint), certified root isolation.
- **Compute scale:** Barequet–Shalah needed very large computations; Bui's approach is light. Days on 4 CPUs for a combined approach (uncertain).
- **Literature saturation:** Medium: long-studied constant; recent concentrated activity by Bui and Barequet–Shalah.
- **Competition 2024–2026:** High: Bui posted two papers (Dec 2024, Nov 2025, revised May 2026) on exactly this bound.
- **Likely publication type:** Journal/conference (Electron. J. Combin., European J. Combin., LATIN/ANALCO).
- **Reasons to reject quickly:** Active single-author program likely to continue; improvements are incremental; method novelty needed.
- **Sources:**
  - Vuong Bui (2025). *A convolutional approach to bounding the number of polyominoes*. arXiv preprint (v2 May 2026). arXiv:2511.00461. <https://arxiv.org/abs/2511.00461> — inspection: `abstract`; peer-reviewed: False; accessed 2026-09-27. Relevance: Current upper bound 4.5238 via a one-page recurrence system.
  - Vuong Bui (2024). *Bounding Klarner's constant from above using a simple recurrence*. arXiv preprint. arXiv:2412.20143. <https://arxiv.org/abs/2412.20143> — inspection: `abstract`; peer-reviewed: False; accessed 2026-09-27. Relevance: Earlier 2+2*sqrt(2) < 4.83 bound; shows Bui's program is active.
  - G. Barequet, G. Shalah (2019). *Improved Upper Bounds on the Growth Constants of Polyominoes and Polycubes*. LATIN 2020 / arXiv:1906.11447. arXiv:1906.11447. <https://arxiv.org/abs/1906.11447> — inspection: `snippet`; peer-reviewed: True; accessed 2026-09-27. Relevance: Previous bound 4.5252 (first improvement in almost 50 years), via massive computation extending Klarner–Rivest.
- **Quotes:**
  - Bui 2024 abstract (as rendered): Klarner's constant "is at most 2+2√2<4.83".
  - Bui 2025 abstract (as rendered): "lower bounds for the growth rate λ of polyominoes...are already close to the empirically estimated value 4.06"; the approach replaces "trillions of configurations with a concise one-page system of recurrences".
  - Search snippet (Barequet–Shalah): "we prove that λ₂ ≤ 4.5252. This is the first improvement of the upper bound on λ₂ in almost half a century."

