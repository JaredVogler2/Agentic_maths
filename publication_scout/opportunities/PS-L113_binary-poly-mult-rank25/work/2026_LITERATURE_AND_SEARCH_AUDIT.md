# 2026 literature/search audit

The NIST 8-way question remains explicit: can one use <26 recursive multiplications? The original search used symmetric bilinear forms (sum_{i in S} a_i)(sum_{i in S} b_i), found rank-26 solutions, but stated rank 25 was computationally out of reach.

Important 2026 update: Chengu Wang's automated tensor-rank framework proves R_F2(P_8)>=21 for full length-8 polynomial multiplication. Thus over F2 the exact rank lies in [21,26]; this does not close the NIST rank-25 construction question.

Wang's framework is immediately relevant algorithmically: orbit classification, substitution/backtracking, flip-graph upper-bound search, and machine-checkable certificates should replace a naive SAT-only attack.

Preregistered attack:
1. reproduce NIST's rank-26 T8/R8 decomposition from the published matrices;
2. verify the 15 convolution outputs exactly over F2 and, separately, verify whether the decomposition is ring-valid in the recursive sense;
3. import/reimplement symmetry canonicalization for the P8 tensor;
4. seed rank-25 flip-graph search from multiple inequivalent rank-26 decompositions, allowing nonsymmetric factors (the NIST search was heavily symmetry-restricted);
5. independently verify every candidate decomposition coefficientwise.
