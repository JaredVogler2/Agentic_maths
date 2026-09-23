# P06 Research Dossier — Gog–Magog bijection
Status: longstanding open bijective-proof challenge; important restricted cases are solved.

## Core target
Find an explicit uniform bijection between Gog and Magog objects (equivalently, in the classical formulation, illuminate the equinumeracy connecting alternating-sign matrices and totally symmetric self-complementary plane partitions). The computational target is rule discovery, not matching objects by arbitrary indexing.

## Known partial results
Biane & Cheballah reformulated/studied the problem through Gog/GOGAm triangles and trapezoids and gave explicit bijections for restricted one- and two-diagonal cases. Bettinelli (2015) gave a simpler explicit bijection for (n,2) Gog and Magog trapezoids. Therefore an agent must not "rediscover" k=2 and claim the general problem.

MathOverflow explicitly recommends this as a challenge for automated bijection search: compute refined statistics/features, look for equidistributions, and experiment with transformations that make the two object families structurally closer.

## Agent strategy
Generate both families exactly for small n; verify enumeration counts. Compute local/refined statistics and identify distribution matches. Build a small DSL of invertible local moves, growth-diagram/path operations, recursive decompositions and piecewise transforms. Synthesize low-description-length maps on training n; require an explicit inverse; falsify on unseen n. Once a stable rule exists, extract a conventional proof.

## Sources
- MathOverflow computational-experiments discussion: https://mathoverflow.net/questions/462981/open-problems-which-might-benefit-from-computational-experiments
- Biane & Cheballah, "Inversions and the Gog-Magog problem", arXiv:1401.6516: https://arxiv.org/abs/1401.6516
- Biane & Cheballah, "Gog, Magog and Schützenberger II: Left trapezoids", arXiv:1209.4799: https://arxiv.org/abs/1209.4799
- Bettinelli, "A simple explicit bijection between (n,2) Gog and Magog trapezoids", arXiv:1512.03305: https://arxiv.org/abs/1512.03305
