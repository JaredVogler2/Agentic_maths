# Attaining all 20 real equilibria in the four-node Kuramoto system

## Abstract
We give an exactly certified four-node complete-graph Kuramoto instance with strictly positive couplings for which all 20 complex equilibria allowed by the Baillieul–Byrnes bound are real. The certificate is checked by exact elimination, squarefreeness and Sturm root counting, with independent algebra systems and a standard-library verification path. We also exhibit an integer-parametrized family containing many certified 20-real instances. This settles, for n=4 with nonzero injections, the long-standing attainability question for the complex root bound. The zero-injection specialization is not settled by this result.

## 1. Statement
Fix one phase as reference. For K4 the lossless Kuramoto/power-flow equilibrium equations have generic complex root count at most binom(6,3)=20. There exist strictly positive edge couplings and nonzero injections for which the system has exactly 20 isolated real equilibria.

A concrete certified witness is stored in F05. A second presentation uses the integer family
b_e(N)=N^3+N beta_e, beta=(-7,7,-8,7,-7,8), P=(6,9,-27),
for certified parameter values including N=18,20,30. For N=20 all six couplings are positive.

## 2. Certification strategy
The publication claim is finite and exact. The frozen verification route:
1. eliminate to a univariate representation;
2. verify the representation against all six defining equations exactly;
3. verify the eliminant is squarefree;
4. count its real roots by Sturm sequences;
5. isolate all 20 real roots and verify back-substitution;
6. reproduce selected family members and negative controls independently.

The minimal checker uses only the Python standard library and is independent of the exploratory search code. The publication wrapper additionally checks the frozen manifest, cross-implementation results, negative controls, assumption audit and family stress tests. GitHub CI run 37165915448 is green.

## 3. Scope and prior-art positioning
The result addresses the n=4 attainability question for the general lossless power-flow/Kuramoto equations with nonzero injections. It does **not** prove that 20 real equilibria occur at zero injection. The repository's exact P=0 work instead certifies examples with 18 real equilibria and gives a conic–cubic reduction.

The final paper must retain this distinction. It should not claim to settle Lindberg et al.'s zero-injection question if that question is stated with P=0.

## 4. Integer-family mechanism
The observed family is a perturbative blow-up of the balanced uniform-K4 degeneracy. Computation gives the count decomposition
#real = 5 + n_A + n_B + n_C.
This mechanism is explanatory support, not needed for the finite F05 theorem. Unless the asymptotic blow-up argument is fully proved and hostile-refereed, the submission should state the integer-family result only for the exactly certified N values.

## 5. Reproducibility
Canonical publication artifacts:
- verification/SPEC.md
- verification/minimal_checker.py
- verification/manifest.sha256
- verification/verify_publication.sh
- expert_review/HANDOFF_CHECKLIST.md

## 6. Remaining pre-submission gates
1. Human/specialist bibliography: Baillieul–Byrnes 1982 Q5.1; final IEEE version of Lindberg et al.; MathSciNet/zbMATH and forward citations.
2. Human mathematical review of the statement/scope.
3. Decide whether to submit the minimal finite theorem first or wait for a rigorous asymptotic proof of the integer family.

## Recommended submission shape
A short computational-mathematics note centered on the finite 20-real witness is the lowest-risk publication. The integer family can be a secondary proposition limited to certified values unless its blow-up proof is independently closed.
