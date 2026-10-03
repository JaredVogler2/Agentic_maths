# RED TEAM report: PS-L046 deep dive (task key L046-dive), 2026-10-03, run v8tfe7

Target claim: F01, the bound p_c^site(Z^2) ≥ 0.556788 (certified at p = 443212/10^6), labelled PROOF_DRAFT. Also
reviewed: F02 (vdBE reproduction), F03 (method ceilings), the literature audit, and the GO decision.
Stance (brief §9.4): I assumed F01 was false and tried to break it. The authors' checkers were not reused. All red-team
code is in this folder and shares no code with `work/` or `verification/`.

## Verdict: SURVIVES_WITH_FIXES

I found no mathematical flaw in the reduction and no implementation bug in the certificate. The bound reproduces
independently, to the 6th digit. All the fixes below are about write-up, packaging, or literature. None of them
changes the number. Kill criterion K1 is **not** triggered. K2 is not triggered by anything I found, but the
forward-citation check is still incomplete (item 5).

## What I checked (with counts)

1. **The reduction, re-derived from scratch (pen and paper).**
   - **Exploration.** An accepted vertex, when processed, examines all of its still-unexamined S-neighbours. Each
     vertex is examined exactly once, so each examined vertex carries exactly one observed edge, η(examiner, vertex).
     The observed-edge graph is therefore a tree (each new vertex attaches to an earlier accepted one).
   - **History is a tree of edge observations.** The processing rule is a deterministic, or independently
     randomised, function of past observations. So the event "this history occurred" equals the intersection of
     {η(e) = observed value} over the tested edges. The posterior of ε(b2) is therefore exact tree belief
     propagation.
   - **Children are fresh.** An unexamined neighbour x of b2 touches no observed edge. Every processed neighbour of x
     would already have examined x. So ε(x) is independent of the history and of ε(b2).
   - **Fewer than 3 children.** Absent children (neighbours examined earlier by another vertex) do not change b2's
     posterior. Marginals of a law that dominates the product measure dominate the product marginals. So checking
     {0,1}^3 covers 0, 1, 2 or 3 actual children.
   - **Coupling.** I worked through the sequential Strassen coupling with ω on examined vertices, fresh coins
     elsewhere and root forced open on {ε(0) ≠ 00}. It gives: ω-open cluster ⊆ accepted set ⊆ η-cluster, provided
     every accepted vertex is eventually processed (fair order).
   - **Conclusion.** θ_S(1−p) > 0 ⇒ θ_L(p) > 0 ⇒ θ_{S*}(p) > 0. Then p_c(S) + p_c(S*) = 1 gives p_c(S) ≥ 1 − p by
     contradiction. The identity p_c(S) + p_c(S*) = 1 is Russo 1981 (Z. Wahrsch. 56:229–237; UNVERIFIED_FROM_MEMORY
     for the page numbers).
   - **No gap found.** The authors' "new observation" is correct. It also explains why vdBE lose: they take the worst
     case over a point mass ε(d) ∈ {lo, up, 11}, while the true belief of d stays inside a box strictly within the
     simplex.
2. **L embeds in S*.** `rt_embedding_check.py`: the explicit map φ(x,y,0) = (x−y, x+y), φ(x,y,1) = (x−y, x+y+1) is
   injective onto Z^2 and sends every L-edge to an S*-adjacent pair. Checked: 1152 vertices and 4032 edges, with 0 bad
   edges. Open copies of one S-vertex are joined by the vertical edge, so η-clusters are exactly the projections of
   L-clusters. The η formula in `common.py` matches the L edge list.
3. **Independent exact certificate.** `rt_independent_certifier.py` → `rt_independent_certifier.out`.
   - **Own code throughout:** η table, up-set enumeration (18 for k = 3, 166 for k = 4, asserted), box messages
     (corner enumeration, valid because the ratios are linear-fractional), and outward-rounded exact Fractions.
   - **No symmetry reduction.** It uses all 4 explicit directions: 4 U-boxes, 12 D-boxes and 4 DR-boxes, so 24
     containments. Each of the 16 parent boxes is checked separately (not their hull), giving 1318 domination
     inequalities.
   - **Results:**

     | 1 − p | min slack | certified |
     |---|---|---|
     | 0.556700 | 1.717e-4 | yes |
     | 0.556780 | 1.576e-5 | yes |
     | 0.556785 | 6.01e-6 | yes |
     | **0.556788** | **1.626e-7** | **yes** |
     | 0.556789 | −1.79e-6 | no |
     | 0.556800 | −2.32e-5 | no |

     The root slack is 1.4646e-2 in each case. These match the authors' A2 output to about 6 significant digits.
     This also confirms the authors' e1↔e2 slot-type reduction.
   - **My own bug along the way.** My first version used uniform relative ε-inflation, which never reached a
     post-fixed point: the ratio bounds depend on the other coordinates' endpoints, so the inflation was not aligned
     with the Jacobian. Excess-based widening (the same idea as the authors' `widen`) fixed it in 1 round. This was a
     bug in my harness, not a defect in the claim.
4. **Real Z^2 histories.**
   - **(a) Large histories.** `rt_large_histories.py` → `rt_large_histories.out`. Up to 300 examined vertices, with
     random, BFS-like and DFS-like processing orders and 7 biased ε samplers. My own BP was validated against
     brute-force enumeration on 400 small histories (max deviation 1.9e-15). At p = 0.443212: 60026 steps checked;
     60026/60026 parent beliefs fell inside the independently certified boxes; min domination slack 6.15e-4.
   - **(b) Adversarial search.** `rt_adversarial_histories.py` → `rt_adv_04432.out`. Beam search (width 25, up to 10
     examined vertices) over processing order and outcomes, with posteriors by full brute-force enumeration (no BP).
     It evaluated 478 histories at p = 0.4432. The minimum slack was 7.15e-4 and still falling with depth. That is
     above the abstract model's minimum (−2.3e-5), as it must be.
   - **Weakness of this check:** the depth reachable by brute force is too small to approach the worst case, so it
     is only a consistency check.
5. **Literature (WebSearch, 4 queries plus 2 fetches).** No rigorous lower bound above 0.556 was found. One
   method-adjacent omission is item 4 in the issues list.
6. **Manifest.** `verification/manifest.sha256` verifies, with every file OK, when run from the opportunity root.

## Issues (itemised, most important first)

1. **[Write-up, required before any external use] The reduction lemma is still a sketch.** A written lemma must state:
   - (i) the filtration and adaptivity: the processing rule is a function of past observations and independent
     randomness, so history = {η(e) on tested edges};
   - (ii) a fair processing order (every accepted vertex processed eventually), which the containment ω-cluster ⊆
     accepted set needs;
   - (iii) the marginalisation argument for absent children;
   - (iv) the root conditioning ε(0) ≠ 00 and the resulting comparison with θ_S(1−p)/(1−p).

   All four hold (§1 above), but none is written in F01.
2. **[Write-up] Misnamed key input.** F01 step 1 says "Fisher's inequality gives p_c(S) ≥ 1−p". The fact actually
   used is the matching-pair identity p_c^site(Z^2) + p_c^site(Z^2 matching lattice) = 1 (Russo 1981), together with
   L ⊆ S*. The embedding should be stated explicitly; the map in §2 above can be used. Fisher's inequality plays a
   different role.
3. **[Certificate packaging] The certified boxes are never written to disk.** A2 rebuilds them from a float fixed
   point every run. Fix: dump the exact Fraction boxes, at both 443212/10^6 and 44322/10^5, to a certificate file. Then
   write a minimal stand-alone checker that only verifies containment and domination from that file. A referee should
   not have to trust the float iteration (it is only a heuristic, so this is not a soundness bug).
4. **[Literature] Method-adjacent prior art is not cited.** Yu & Wierman, "An upper bound for the bond percolation
   threshold of the cubic lattice by a growth process approach" (J. Appl. Probab., 2021; I fetched the abstract page
   only) cites vdBE. It uses a Markov-process / growth-process projection with stochastic ordering, as do Wierman &
   Yu on stacked lattices (FAU conference abstract, read) and G. Yu's 2018 JHU thesis (title only). None of these
   gives a Z^2 site lower bound, so there is no collision. But the claim that the JHU group "works on upper bounds"
   should note that they hold the closest growth-process machinery. They are the most likely independent discoverers
   and the natural expert reviewers.
5. **[Literature] The forward-citation list of vdBE is still unobtained.** OpenAlex and Semantic Scholar were not
   retried here. K2 cannot be closed until a citing-works list (Google Scholar "cited by" or zbMATH) is read. The
   openness label is reasonable but provisional.
6. **[Robustness / presentation] The headline slack is razor thin.** At 0.556788 the slack is 1.6e-7. It is exact and
   independently reproduced, so it is valid. Still, presenting 0.55678 (slack 1.6e-5) as the headline, with 0.556788
   as "the method's limit, also certified", reads more robustly. The gain over vdBE's true value is +0.0007 either
   way.
7. **[Verification evidence is weaker than stated]** `verification/check_histories_bruteforce.py` has four
   limitations:
   - it runs at p = 0.4433, not at the headline p;
   - it tests membership against float fixed-point boxes (tolerance 1e-9), not the exact certified boxes;
   - it uses only histories of up to 9 vertices;
   - its random histories reach a min slack of 3.2e-3, about 20× the certificate's worst case at that p.

   So it confirms the conventions but not the extremal regime. My checks in §4 have the same depth limitation.
   Describe it as a consistency check.
8. **[F03 wording] "Optimum" means the optimum of the abstract tree model.** F03.1 says the single-parent method's
   optimum is 0.5567880904. That is a float computation for the abstract model, which may over-approximate Z^2
   (geometric collisions of deep branching trees). It is not a proven ceiling even for single-parent schemes on Z^2.
   It is labelled OBSERVED_PATTERN, which is acceptable, but "used up / most it can give" in the summary overstates
   it.
9. **[Minor] Root step.** Root slack 1.46e-2, independently confirmed. No issue.

## Not checked by this red team
- F02's 13-entry table match against the vdBE scan. I did not re-read vdBE; my statements about vdBE's window
  structure (d, c, b1, b2, b3 and b2's 3 children) come from the authors' F02 text.
- The Monte Carlo ceilings in F03.2 and F03.3.
- The hexagonal-lattice part of the lead.

## Files written by this red team (all in red_team/)
- `rt_independent_certifier.py` and `.out`: the independent exact certificate.
- `rt_embedding_check.py` and `.out`: the L ⊆ S* embedding check.
- `rt_large_histories.py` and `.out`: large real-Z^2 histories, with my own BP validated against brute force.
- `rt_adversarial_histories.py` and `rt_adv_04432.out`: the brute-force adversarial beam search.

Compute: about 25 CPU-minutes, at most 2 cores. No git commands, no contact with anyone, nothing posted.
