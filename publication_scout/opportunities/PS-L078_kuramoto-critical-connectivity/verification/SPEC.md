# PS-L078 verification spec

Two definition-level verifiers, written separately from the search code in `work/A1_template/` (no shared module):

1. `verify_graph.py` — finite simple graph G (edge list) + approximate phases. Certifies (rigorously, arb balls + an
   a posteriori floating Cholesky bound [Higham, Accuracy and Stability of Numerical Algorithms, Thm 10.3;
   recalled, UNVERIFIED_FROM_MEMORY for the exact constant, a 1e-10 relative slack is added] + Kantorovich) that a true
   equilibrium exists within 2η of the input, that the Hessian of E_G is positive definite on 1-perp there, and that
   it is not in phase. Computes δ/(n−1) and (δ+1)/n exactly. Dense: practical up to n ≈ 1000.
   Controls: `run_controls.py` (14 cases: 7 positive, 7 negative; all pass) -> `controls_result.json`.
   Note: the Lipschitz constant L = 4·maxdeg is crude; inputs must be accurate equilibria (residual ≲ 1e-9 for n≈100).
2. `verify_template.py` — weighted template (exact rational masses and densities, approximate phases). Newton
   refinement in mpmath (80 digits), then arb (256 bits) Kantorovich certificate for the template equilibrium, an arb
   LDL^T certificate of positive definiteness of the class Hessian on 1-perp, and interval positivity of the
   transverse diagonal λ_u. Computes µ = min_u Σ_v p_v W_uv exactly.
   Controls: `run_template_controls.py` (5 controlled cases, all pass; 3 informational mutations) -> `template_controls_result.json`.

What a certified template does and does not give: it certifies the step-graphon (template) problem. A finite
unweighted graph needs a blow-up whose transverse (within-class zero-sum) modes are controlled; for quasi-random
cross blocks the transverse condition is λ_u > o(1), for structured blocks it is stronger (S2 Thm 2 proof; S7
biregular bound). Our verifiers do not certify any graph with µ above 11/16.

Run everything: `bash verify_all.sh` (about 1-2 minutes).
