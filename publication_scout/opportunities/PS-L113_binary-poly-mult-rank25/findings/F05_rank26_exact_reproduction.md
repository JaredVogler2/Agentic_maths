# F05 — published T8/R8 rank-26 baseline reproduced exactly

**Date:** 2026-10-05
**Disposition:** VERIFIED_BASELINE / gate passed; no rank-25 claim.

The missing rank-26 certificate gate is now closed. The primary NIST paper by Calik, Dworkin, Dykas and Peralta prints the 26x8 matrix T8 and 15x26 matrix R8 for its 8-way split. Those matrices were transcribed directly from the primary paper and independently checked exactly over F2.

For every output k=0,...,14 and every ordered coefficient pair (a,b) in {0,...,7}^2, the check evaluated sum_i R8[k,i] T8[i,a] T8[i,b] and compared it with 1[a+b=k]. All **960 bilinear coefficients agree exactly**. The 26 symmetric products represented by T8 with R8 recombination therefore compute length-8 polynomial convolution over F2.

This resolves the convention risk in F02/F03: the repository target tensor matches the published rank-26 construction. The paper states that its n=8 search did not improve 26 and describes 25 as requiring much more computation or improved search methods. NIST's current Circuit Complexity page still states that it does not know whether a leading coefficient 25 exists.

Primary source: Calik, Dworkin, Dykas, Peralta, section 4.3, T8/R8 and recurrence M(8n) <= 26 M(n) + 147n - 40.
Current source: NIST Circuit Complexity project, recurrence-relations open problem.

**Limitation.** This is baseline reproduction, not evidence that rank 25 exists or is impossible. The source also warns that symmetric optimality is believed rather than proved, so a global rank-25 search must not silently restrict to symmetric forms.

**Next falsifiable step.** Launch a bounded nonsymmetric rank-25 exact search whose candidates emit 25 triples and are checked coefficient-by-coefficient against the same 8x8->15 tensor. A negative bounded search supports only its preregistered restricted class, not a global lower bound.
