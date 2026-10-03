# A2 certified local uniqueness box around the PBP

`convexity_radius.py` evaluates exact second-order jets with every gauge-chart variable an arb ball [-r, r] (11
variables: p0 fixed at the north pole, p1 an equator point moving only along its north tangent, the other five points
free). An interval LDL^T with all pivots > 0 certifies E strictly convex on the box, so the PBP is the unique critical
point and minimiser there (in that slice).

Result (`convexity_radius_result.json`): r = 1.22e-5 (sup norm in tangent coordinates), strong-convexity modulus >=
9.8e-4 on the box, so E - E(PBP) >= 7.3e-14 on the box boundary. Naive interval jets overestimate badly
(dependency effect) and the soft k = 2 ring mode (eigenvalue 0.0092) leaves little room. A mean-value or
Taylor-model Hessian enclosure would enlarge r, but the competing Lean proof (S4) already contains an exact
second-order local minimality theorem, so this was not pursued.
