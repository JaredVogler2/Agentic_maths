# PS-L115 — one-source DNR approximation gap

2026 state: 1-DNR with uniform resistances is APX-hard and has a randomized O(sqrt(n)) approximation via convex quadratic splittable-flow relaxation followed by randomized confluent rounding.

## Research attack
Rather than duplicate hardness, study the integrality/rounding gap on exact finite instances.

For a rooted graph with unit demands and uniform resistances, every rooted spanning tree has exact loss sum_e |subtree(e)|^2. This permits integer-exact exhaustive evaluation.

Algorithm:
1. enumerate connected graphs up to isomorphism for small n;
2. enumerate spanning trees (Kirchhoff-guided / reverse search);
3. compute exact OPT;
4. solve the convex splittable electrical-flow relaxation exactly/rationally where possible;
5. compute integrality gap OPT_tree / OPT_split;
6. identify minimal extremal motifs and graph products/compositions preserving them;
7. conjecture a parametric family and prove its asymptotic gap.

Publication target: new explicit lower bound on the relaxation/rounding gap, or improved approximation on a natural restricted graph class. Finite records alone are not sufficient.


## 2026-10-04 top-50 pass 3
Within the exact H(k,m) family, asymptotic optimization gives k/n -> (sqrt(5)-1)/2 and max family gap ratio (5 sqrt(5)-11)n+O(1). Broad linear-gap order remains prior art; this is retained only as an exact family theorem/conjectural template for fixed-(n,Delta) extremality.
