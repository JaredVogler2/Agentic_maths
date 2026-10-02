# P04 — Exact Congruence Cover with Every Class Used at Least Three Times

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

## Mission
Investigate the open computational question recorded on MathOverflow: does there exist n and a finite collection of congruences x ≡ ai (mod mi), with distinct increasing moduli, that partitions {1,...,n} exactly once and for which **every congruence is satisfied by at least three integers in the interval**?

Re-check whether this question remains open. A related "all moduli divisible by 4" question was computationally solved in August 2026; do not waste effort on that retired target.

## Model
For fixed n, each candidate congruence class corresponds to a subset S(m,a) of [n]. Retain only classes with |S|>=3. Choose exactly one residue class for each selected distinct modulus and require the selected subsets to form an exact partition of [n].

This is exact cover + all-different modulus.

## Solvers
Implement at least:
1. CP-SAT;
2. Algorithm X / dancing links specialized to modulus groups;
3. SAT or MILP as independent confirmation.

## Search improvements
- derive arithmetic feasibility conditions from class sizes and reciprocals of moduli;
- symmetry break by forcing the class covering 1 into canonical form;
- bound possible moduli from the >=3-hit requirement;
- prioritize moduli producing near-uniform 3/4-sized blocks;
- learn no-good cores from infeasible n;
- incremental solve n -> n+1;
- use residue signatures to deduplicate equivalent branches;
- analyze the successful 344-point divisible-by-4 construction for transferable structure without targeting the already-solved question.

## Outcomes
Best: explicit certificate (n; ordered (ai,mi) pairs) independently verified to partition [n] exactly once with each class hit >=3.

Also valuable: rigorous exclusion of a previously unchecked finite interval of n, with exhaustive-search certificate and explanation of completeness.

Seed discussion: MathOverflow question "Open problems which might benefit from computational experiments", exact-cover answer and 2026 update.
