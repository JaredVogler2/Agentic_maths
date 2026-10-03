# P02 — Rational Diophantine Septuple

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

## Mission
Construct seven pairwise distinct nonzero rational numbers a1,...,a7 such that for every i<j, ai*aj+1 is a square in Q. Confirm the exact sign/positivity convention in the current authoritative problem statement before search and follow that convention.

As of the seed review in 2026, rational sextuples are known while no genuine septuple is known. Re-check status.

## Verifier
Use Python Fraction / GMP rationals and integer isqrt only. Reduce every rational before equality tests. For each of 21 pairs, reduce p=ai*aj+1 and require p>=0 and both numerator and denominator to be exact integer squares.

Implement a second verifier independently.

## Attack portfolio
### A — compatibility graph
Vertices are rationals; edge (a,b) exists iff ab+1 is a rational square. A septuple is a K7. Generate vertices far beyond the published sextuple corpus. Use maximum-clique algorithms with bitsets and canonicalization.

### B — extend sextuples
For each known sextuple solve the simultaneous conditions ax+1=square for all six a. Convert subsets to elliptic/hyperelliptic constraints where possible. Use modular sieving before exact rational reconstruction.

### C — repair 20/21 near-septuples
Known almost-septuples satisfying 20 of 21 conditions are high-value seeds. Parameterize the failing pair and perturb within algebraic families while preserving as many exact square constraints as possible.

### D — shared-quintuple unions
Generate multiple sextuple extensions of the same quintuple. Search for two extensions x,y such that xy+1 is square.

### E — algebraic parameterization
Derive rational parameterizations for triples/quadruples, then impose additional square conditions as curves. Use Sage/Magma/PARI methods, rational point searches, descent, elliptic curve ranks, and modular restrictions.

### F — distributed height search
Define canonical rational height; shard deterministically; use modular square sieves and exact final checks. Preserve coverage metadata.

## Anti-shortcuts
Repeated rationals, zero, float-square tests, token-level rather than value-level distinctness, and pseudo-septuples are invalid. A 20/21 object is not a solution unless it improves a separately documented record.

## Deliverable
Seven normalized rationals, two independent verifier outputs, all 21 exact square roots, prior-art search, and reproducible search code.

Seed references:
- https://samaritan-research.org/frontiermath/open-problems/diophantine-septuple
- Andrej Dujella's maintained rational Diophantine tuple problem/bibliography pages.
