# PS-L127 — symmetry-preserving compression for quantum nuclear shell-model eigensolvers

**Field:** nuclear physics / quantum computation
**Status:** KEEP_SCOUTING, executable benchmark candidate
**Safety:** PASS — nuclear-structure computation only.

A July 2026 nuclear-shell-model study reports ADAPT-SSVQE calculations with exact/near-exact low-lying spectra but identifies circuit depth as the immediate obstacle (reported thousands of CNOTs in the demonstrated three-nucleon case), and leaves proton-neutron/multishell extensions untested.

## Falsifiable agent-sized question
For the published small JUN45 shell-model benchmark, can a symmetry-filtered operator pool reproduce the reported low-lying spectrum to the same energy tolerance with a provably smaller entangling-gate count than the reported ADAPT construction?

## Work plan
1. reconstruct the exact small Hamiltonian and classical eigenvalues from the primary paper/supplement;
2. reproduce the authors' two- and three-nucleon energies before changing the ansatz;
3. generate operator pools quotienting particle-number, M, time-reversal and obvious commutation redundancies;
4. use exact state-vector simulation to search Pareto frontier (spectral error, CNOT count);
5. independently compile and verify any improved circuit;
6. novelty gate against 2026 SQD/nuclear-VQE papers before publication claim.

A smaller circuit alone is not enough unless the comparison is faithful and the reduction is structurally explained. A reusable symmetry-reduction theorem or a clearly superior benchmark frontier would be the publication target.
