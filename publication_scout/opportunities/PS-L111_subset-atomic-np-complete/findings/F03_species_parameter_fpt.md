# F03 — parameterized-complexity consequence of singleton collapse

Let a CRN have species set Lambda, |Lambda|=s, and stoichiometric matrix M. By F01, unrestricted SUBSET-ATOMIC is YES iff there exists a candidate species A such that a singleton decomposition exists.

For fixed A, write d_A=1 and d_S=2+y_S for S != A, with y_S nonnegative integers. Conservation is

M_{-A} y = -M_A - 2 sum_{S != A} M_S,  y >= 0 integer.

Thus each candidate is integer linear feasibility in at most s-1 integer variables. Fixed-dimensional ILP is solvable in f(s)*poly(L) time by Lenstra/Kannan-type algorithms, where L is binary input length. Trying all s candidates preserves FPT.

THEOREM (conditional only on the already-verified singleton-collapse theorem): SUBSET-ATOMIC is fixed-parameter tractable parameterized by the number of species.

This does not settle ordinary polynomial-time complexity and does not prove or refute the Doty-Zhu NP-completeness conjecture. It is a new structural complexity upper bound if absent from the forward literature.

Novelty gate: targeted searches found the 2018 conjecture and later atomic-CRN literature but no explicit parameterized-complexity treatment or singleton-species reduction. Specialist bibliography review remains required before publication claim.
