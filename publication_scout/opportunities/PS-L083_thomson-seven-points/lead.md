# PS-L083 lead record

Copied from `publication_scout/raw_leads.json` (lead_id PS-L083, scout id TCPE-13) on 2026-10-03.

**title:** Thomson problem for N = 7 electrons: computer-assisted proof that the pentagonal bipyramid is the global Coulomb-energy minimizer (rigorous results stop at N = 5, 6, 12)

**field:** Mathematical physics / physical chemistry (point-charge energy minimization)

**subfield:** Energy minimization on the sphere; interval branch-and-bound; Smale's 7th problem context

**question:** Prove rigorously (with a checkable certificate) that the pentagonal bipyramid uniquely minimizes the Coulomb (1/r) energy of 7 points on the unit sphere.

**strongest_known_result:** Rigorous: N = 2, 3, 4, 6, 12 (classical / LP-bound and universal-optimality arguments), N = 5 (Schwartz, computer-assisted, 2013 and 2023+ revisions). N = 7: numerically certain, unproven (to the scout's knowledge).

**why_maybe_unresolved:** N = 7 is not universally optimal so LP/SDP bounds do not close it; configuration space after symmetry is 11-dimensional (vs 7 for N = 5), and Schwartz's N = 5 proof already needed heavy, carefully engineered interval computations.

**agent_advantage:** Patterns 1/3: the computation stopped at N = 5. A divide-and-conquer interval B&B with energy lower bounds over configuration boxes, symmetry normalization, and local uniqueness via Hessian positivity is mechanical but huge; GitHub Actions sharding could supply the volume Schwartz obtained via distributed computing. Certificates (box lists + bounds) are re-checkable.

**minimal_publishable_improvement:** A complete certified proof for N = 7 (Coulomb), or a certified reduction (e.g., excluding all configurations outside an explicit neighborhood of the bipyramid) as a partial result.

**verification_route:** Independent re-evaluation of every leaf box in a second interval library; uniqueness via Krawczyk + Hessian PD; mutation tests.

**compute_scale:** High and uncertain (possibly 1e11+ boxes); pilot on N = 5 reproduction first.

**literature_saturation:** Low (essentially one mathematician on the rigorous side), but the problem is well known.

**competition_2024_2026:** Schwartz revised the N = 5 work in Sep 2026 (arXiv versions) - checked 2026-10-02; no N = 7 activity found.

**reasons_to_reject_quickly:** Compute requirements may be orders of magnitude beyond budget; needs a genuinely clever reduction (Schwartz-type symmetrization) rather than brute force; overlaps in toolkit with TCPE-04 (do at most one of the two first).

**scout_promise:** 2

## Comparative-advantage paragraph (§5), revised 2026-10-03 after the novelty gate

The scout assumed that N = 7 was untouched ("no N = 7 activity found", 2026-10-02) and that the route was a
Schwartz-style sharded interval branch and bound. Both assumptions fail. A public Lean 4 proof of the exact question
appeared on 2026-09-27 (S4, ten Claude Sonnet 5.5 agents). It uses the three-point SDP method of the N = 8 paper
(S3, 2026-09-18). Our cost probe (F03) puts brute B&B for N = 7 at 2e13 boxes or more. No comparative advantage
remains, so the lead is killed.
