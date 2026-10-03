# PS-L047 reproduction: Friedland–Peled 2005 Table 4 and Theorem 6.6 dimer bounds

**Source.** S. Friedland, U. N. Peled, *Theory of computation of multidimensional entropy with an application to the
monomer-dimer problem*, Adv. Appl. Math. 34 (2005) 486–522, arXiv:math/0402009 (v1 read in full, 2026-10-03).
Table 4 lists log β~(m1,m2) for torus cross-sections up to (6,4) (the (6,4) entry taken from Lundow 2001); §8 states the
derived dimer bounds 0.3794013885 ≤ h~3 ≤ 0.4575469308 from Theorem 6.6.

**Object.** β~(a,b) = spectral radius of the symmetric matrix B~(a,b) indexed by subsets of the a×b torus T(a,b),
B~[S,T] = [S∩T=∅]·#(perfect matchings of T(a,b) \ (S∪T)), T(2) being the 2-cycle with two parallel edges (this is
the convention forced by tr B~^L = #dimer covers of T(a)×T(b)×T(L); checked in V1 and negative control N1).

**Implementation.** `work/A1_fp_transfer/torus_rho.c` (C, OpenMP, 2 threads). Matrix-free product
B~x = ∏_e (I+E_e) x' (x'_W = x_{V\W}); power iteration with per-invariant-class normalisation (classes: |black−white|
of S when a,b are even, else parity of |S|) and a positive shift; final certification by recomputing B~x with
FE_DOWNWARD / FE_UPWARD rounding (gcc -frounding-math) and Collatz–Wielandt / subinvariance:
min_S (B~x)_S/x_S ≤ β~ ≤ max_S (B~x)_S/x_S, x > 0. All operations are sums of nonnegative doubles, so directed rounding
gives one-sided bounds on each entry; the min/max ratios are formed with the matching rounding direction.
Bounds are printed exactly (C99 hex floats) and turned into logarithms in arb (python-flint 0.9.0, 200 bits) by
`work/A1_fp_transfer/fp_bound.py`.

**Hardware / versions.** 4-core shared Linux VM (2 cores used), gcc 13.3.0, Python 3, python-flint 0.9.0,
mpmath 1.3.0. No randomness (deterministic start vector of ones). Tolerance: power iteration stops when the
best-class relative gap < 1e-12 (gaps reached ~1e-13 relative) and every other class's upper bound is below the best
class's lower bound.

**Result.** All 12 Table-4 values log β~(m1,m2) reproduced to every published digit (verification V3), including the
two largest, (6,3) = 7.97716207 and Lundow's (6,4) = 10.98112634; the upper bound 0.4575469308 = log β~(6,4)/24 and
the Theorem 6.6 lower bound for (p,q,u,s,v) = (2,1,2,2,3) reproduced as the arb ball
[0.379401388100 ± 3.3e-13], against the published 0.3794013885 (difference 4e-10, consistent with the published
10-digit rounding of the Table-4 inputs; our inputs are certified to ~1e-13 relative).

**Runtime.** All 20 tori with ≤ 24 sites: 2 min 38 s wall (2 threads); (5,5) 70 s; (2,13) 226 s; (3,9) 282 s; (4,7) 994 s (4.2 GB).

**Discrepancies.** None.

**Trust.** Strong enough to build on: the identity tr B~^L = #PM(3D torus) is checked against an independent
bitmask-recursion perfect-matching counter (9 cases), and the certified intervals contain the spectral radius
computed from the exact integer characteristic polynomial for all tori with ≤ 9 sites
(`verification/check_transfer.py`, output `verification/check_transfer.out`).
