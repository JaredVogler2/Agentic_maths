> **SUPERSEDED HISTORICAL DRAFT.** This F01/FPT manuscript predates the canonical F04 NP-completeness result. It is retained for provenance only. Use `manuscript/MANUSCRIPT.md` for review or publication work.\n\n# Singleton witnesses and fixed-parameter tractability of subset-atomic chemical reaction networks

## Abstract
Subset atomicity asks whether a chemical reaction network admits conserved integer compositions whose atoms are themselves species. Doty and Zhu proved membership in NP and strong NP-completeness when the atom set is prescribed, while leaving the unrestricted complexity open. We prove that every subset-atomic witness collapses to every nonempty subset of its atom set and hence to a singleton atom. This yields an exact characterization by |Lambda| affine integer-kernel feasibility systems. As a complexity consequence, unrestricted SUBSET-ATOMIC is fixed-parameter tractable when parameterized by the number of species: each candidate atom produces an ILP with at most |Lambda|-1 integer variables, solvable by fixed-dimensional ILP algorithms. The result removes atom-subset selection as a source of complexity while leaving the classical NP-hardness question open.

## Theorem 1 — atom-set collapse
Let C=(Lambda,R) be subset atomic with respect to atom set Delta. For every nonempty Delta' subseteq Delta, C is subset atomic with respect to Delta'.

### Proof
Choose A0 in Delta'. Map each retained atom A in Delta' to itself and every omitted atom B in Delta\Delta' to two copies of A0. Apply this nonnegative integer linear map to every species composition. Reaction conservation is preserved by linearity. Retained atom species remain unit vectors; omitted atom species become molecules of size two; old molecules remain of size at least two; and every retained atom still appears in a nonatom molecular species because its coordinate is unchanged. Hence all subset-atomic axioms hold for Delta'. QED.

## Corollary 2 — singleton characterization
C is subset atomic iff there is A in Lambda and d in Z_{>=0}^Lambda such that M d=0, d_A=1, and d_S>=2 for every S != A.

## Theorem 3 — parameterized tractability
SUBSET-ATOMIC is fixed-parameter tractable parameterized by s=|Lambda|.

### Proof
For each A in Lambda substitute d_A=1 and d_S=2+y_S for S != A. Conservation becomes
M_{-A} y = -M_A - 2 sum_{S != A} M_S, with y>=0 integer.
This is integer linear feasibility in at most s-1 variables, with a number and bit-length of constraints polynomial in the input encoding. Fixed-dimensional ILP is solvable in f(s) poly(L) time. Trying s possible A changes only f. QED.

## Scope
The theorem does not establish polynomial-time solvability when s is unbounded and does not settle the Doty-Zhu conjecture that unrestricted SUBSET-ATOMIC is NP-complete. Instead it proves that any hardness must exploit growth in the number of species, not combinatorial selection among exponentially many atom subsets.

## Verification status
The collapse proof has survived independent reproduction and red-team review. The FPT consequence has survived a separate hostile parameter/encoding audit. Remaining publication gate: specialist forward-citation search for the singleton-collapse observation and parameterized-complexity consequence.
