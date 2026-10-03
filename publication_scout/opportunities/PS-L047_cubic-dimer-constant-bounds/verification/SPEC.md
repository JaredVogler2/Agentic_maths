# PS-L047 verification spec

Object: β~(a,b) = ρ(B~(a,b)), B~[S,T] = [S∩T=∅]·#PM(T(a,b)∖(S∪T)), T(m) the m-cycle (m = 2: two parallel edges).
Claims checked: (i) certified intervals [lower, upper] ∋ β~(a,b) (torus_rho); (ii) FP 2005 Table 4 values;
(iii) FP Theorem 6.6 evaluations (fp_bound.py, arb).

`check_transfer.py` is independent of the search code: Python, explicit matrices built from the definition by a
recursive perfect-matching counter (the C code never forms a matrix entry), exact integer characteristic polynomials
(flint) for the spectral radius, and a separate 3D-torus perfect-matching counter for the trace identity.
Each stage prints and asserts its count. Negative controls: N1 wrong T(2) convention, N2 shifted interval,
N3 perturbed entry — each must be rejected. Run: `python3 verification/check_transfer.py` (≈ 1–3 min).
`manifest.sha256` hashes the committed code and run outputs.
