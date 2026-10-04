# PS-L106 — AME(8,4), first remaining homogeneous AME existence case

**Track:** P · **status:** active · **level:** 1 · **label:** OPEN_CONFIRMED_AS_OF_20261004

## Corrected scope
The initial scout bundled AME(8,4) and AME(7,6). That was stale: Shi–Zhang–Zhao–Li (2026) settle AME(7,d) for every d≥3, hence AME(7,6) exists. AME(8,4) remains the first homogeneous open existence case.

Equivalent coding target: construct an ((7,4,4))_4 quantum MDS code / AME(8,4), or prove none exists.

## Prior-art exclusions
Do not repeat:
- minimal-support / classical MDS construction (excluded);
- F4-linear stabilizer construction (exhausted);
- canonical Z4 graph-state construction (excluded);
- obvious linear/Hermitian self-dual MDS searches.

Therefore a successful state must be genuinely non-minimal-support and non-stabilizer.

## New search architecture
Use the AME marginal equations as a tensor-isometry feasibility problem rather than a code-over-a-field problem.

Preregister a symmetry-reduced ansatz with amplitudes grouped into orbits of a small ququart permutation/phase group. For each 4|4 bipartition, the reshaped 256×256 amplitude matrix must be proportional to a unitary. Search the intersection of these multiunitarity constraints by alternating polar projections only to generate candidates; every candidate must then be converted to exact algebraic amplitudes and checked on all 35 four-party reductions.

A second route is a sparse-support escalation: start immediately above the forbidden 256-term minimal support and SAT/CP-SAT search supports satisfying the necessary orthogonality incidence constraints before optimizing phases. This targets the combinatorial obstruction before nonlinear amplitudes.

## First falsifiable milestone
For support sizes 257..K (K chosen by tractable pilot), either:
1. produce a support satisfying all necessary row/column incidence constraints for every 4|4 flattening, or
2. produce a machine-checkable UNSAT certificate for that support interval.

This would be novel only after confirming no published support lower bound already exceeds K.

No existence claim yet.
