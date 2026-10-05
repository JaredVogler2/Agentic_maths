# Quantum metrology — simultaneous hollowization/QCRB saturation

# PS-L122 — Simultaneous hollowization for multiparameter QCRB saturation

## Source-backed opening
Yang–Imai–Pezzè (arXiv:2601.21801, 2026) reduce single-copy multiparameter QCRB saturation to simultaneous hollowization of a finite set of traceless operators and show previously proposed partial commutativity is not always sufficient.

## Candidate contribution
Classify simultaneous hollowizability for the first unresolved finite dimensions/operator counts, or produce minimal exact counterexamples separating natural sufficient conditions.

## First falsifiable milestone
Reconstruct the paper's criterion exactly; enumerate pairs/triples of traceless Hermitian 3x3 matrices with rational/Gaussian-integer entries; use polynomial constraints for a rank-one POVM/basis to find a minimal counterexample or prove a restricted classification.

## Status
Level 1 — PROVISIONAL_GO. Novelty must be checked against post-Jan-2026 follow-ups before compute.


## 2026-10-04 deep-dive verdict
GO — Level 2 PROOF_IDEA. Surviving target is complex-Hermitian triple simultaneous hollowization in d=3 under POVM completeness; see F01.


## 2026-10-04 full finite attack
Level 2 -> 4 VERIFIED_FINITE_RESULT for the unrestricted matrix subproblem.

F02 proves the exact POVM cone criterion and removes all commuting families (Fourier/complex-Hadamard hollowizer).
F03 gives an exact minimal-cardinality obstruction: the embedded Pauli x,y,z triple in d=3 has only the spectator ray as a common zero ray, so no complete POVM can hollowize it. Since arbitrary pairs are known hollowizable, three operators are minimal for unrestricted Hermitian failure.

Do NOT yet label this a quantum-metrology counterexample. Remaining gate: reconstruct Yang-Imai-Pezze's model-derived operator map and prove or disprove realizability of F03 under those physical constraints. If unrealizable, classify the extra identities and search inside the realizable variety.


## 2026-10-04 top-50 pass 3
Full-rank PCC reduction: PCC implies all SLD commutators vanish for full-rank rho, so a common SLD eigenbasis saturates the QCRB. Any PCC-but-unsaturable target must therefore be rank-deficient. Redirect physical search to d=3, rank 2; the maximally mixed qutrit route is retired as nontrivial-counterexample route.
