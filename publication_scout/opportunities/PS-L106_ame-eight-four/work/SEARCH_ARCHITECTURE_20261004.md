# AME(8,4) exact search architecture

Fresh September 2026 QIQCOP audit confirms AME(8,4) remains unsolved and is equivalent to a rank-8 perfect tensor / [[8,0,5]]_4 pure QMDS code / ((7,4,4))_4 code.

Known exclusions now incorporated:
- no minimal-support realization (classical MDS/Bush obstruction);
- no F4-linear stabilizer realization (2026 exhaustive additive search);
- related linear/Hermitian routes are exhausted.

Therefore search must be nonadditive and non-minimal-support.

## Constraint representation
Amplitude tensor psi[x1,...,x8], xi in {0,1,2,3}. For each of the 35 four-subsets S, reshape to U_S in C^{256x256}. AME iff U_S U_S^* = I/256 for all S after normalization.

## Two-stage search
A. Support incidence filter. For a proposed support H subset [4]^8, every pair of rows in every flattening must either have disjoint column support or admit phase cancellation. Purely combinatorial necessary conditions can be encoded before phases.
B. Phase/amplitude solve. On surviving supports, solve multiunitarity with orbit-reduced amplitudes; numerical solutions are only candidate generators. Exact algebraic reconstruction and all-35 marginal checks are mandatory.

The immediate publishable partial target is a certified lower bound on support size strictly above 256 for a stated symmetry/support class, provided literature audit confirms it is new.
