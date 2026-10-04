# F01 — rank-25 symmetric-form pilot

Encoding:
- inputs a,b each length 8 over F2;
- each symmetric bilinear form indexed by nonzero v in F2^8 is (v.a)(v.b), represented by the 8x8 outer product vv^T as a 64-bit vector;
- target convolution coefficient c_k is the anti-diagonal indicator i+j=k, k=0..14.

A candidate rank-25 ambient subspace is span(T plus 10 selected symmetric rank-one tensors), where T is the 15-dimensional target space. Following the NIST/Barbulescu logic, all 255 symmetric rank-one tensors lying in the candidate subspace are enumerated and their span is tested for containment of T.

Pilot executed:
- 30,000 independent random 10-form seeds;
- 30 restarts x 3,000 one-form local-search mutations;
- deterministic seeds 20261004 and 7.

Result: no rank-25 symmetric solution found. Best 25-dimensional candidate recovered 10/15 target directions; this is NOT an impossibility certificate.

Interpretation: encoding/search baseline works, but naive symmetric local search is inadequate. Next implementation should use orbit canonicalization/substitution/backtracking from Wang 2026 and permit nonsymmetric factors. A publishable negative result requires a complete proof certificate, not this heuristic.
