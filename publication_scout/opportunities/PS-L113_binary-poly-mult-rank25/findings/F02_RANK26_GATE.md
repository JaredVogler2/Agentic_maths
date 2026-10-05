# F02 — rank-26 reproduction gate
The rank-25 question is meaningful only relative to an exactly reproduced rank-26 bilinear algorithm for P8. The current repository has the tensor encoding and a negative symmetric heuristic pilot, but not the published T8/R8 factor matrices/certificate. A rank-25 search without verifying the 26-product convention risks optimizing a mismatched tensor or counting convention.

Decision: keep ACTIVE level 2 but block large rank-25 compute until the primary rank-26 matrices are imported and all 15 convolution coordinates are verified identically over F2. Once present, canonicalize that decomposition and launch nonsymmetric rank-25 SAT/CP search with a machine-checkable decomposition certificate. Negative heuristic results remain non-evidence.
