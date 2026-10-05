# F03 — OEP operator-theorem architecture
The finite-basis pathology points to a standard Galerkin stability structure. Let chi be the continuum static KS response operator on potentials modulo constants and chi_n its orbital/potential Galerkin discretization. A sufficient convergence architecture is:
(1) continuum injectivity modulo constants;
(2) closed range/coercivity or an inf-sup bound on the chosen potential space;
(3) uniform discrete inf-sup stability for nested spaces;
(4) consistency/density of Galerkin projections.
Then standard operator/Galerkin arguments yield stability and convergence of discrete OEP solutions.
The open difficulty is not writing this implication but proving (2) for the exchange-only KS response in the physically relevant infinite-dimensional potential space, and then constructing spaces satisfying (3). This identifies the precise theorem bottleneck: continuum response coercivity/closed-range modulo constants. A proof of only (3) in finite bases would not settle the problem.