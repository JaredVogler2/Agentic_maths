# P01 — Find a Baillie–PSW Pseudoprime

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

## Mission
Find an odd **composite** integer that passes the standard Baillie–PSW probable-prime test: strong Miller–Rabin base 2 plus the strong Lucas probable-prime test using Selfridge Method A.

Current seed source: FrontierMath/Open Problems lists this as unresolved. Re-check status before running.

## Why this target
A positive result is a single integer plus a nontrivial factorization: exceptionally cheap to verify, mathematically meaningful, and computationally searchable. No candidate below 2^64 is known according to the seed problem statement.

## Required first work
1. Implement two independent exact BPSW verifiers from the definition. Do not merely call one library's `is_prime`.
2. Cross-check against SageMath/PARI or another trusted implementation and published pseudoprime sequences.
3. Unit-test Selfridge D selection, Jacobi symbol, Lucas sequence fast doubling/binary evaluation, gcd edge cases, perfect squares, and strong MR.
4. Run the openness gate.

## Research program
Do NOT brute-force consecutive integers.

Develop structured candidate generators exploiting necessary conditions for simultaneous base-2 strong pseudoprimality and strong Lucas pseudoprimality.

Pursue independently:
A. semiprime and multiprime constructions constrained by orders modulo prime factors;
B. Chinese-remainder/Carmichael-style constructions;
C. search over prime-factor tuples satisfying strong pseudoprime congruence compatibility;
D. Lucas sequence rank-of-apparition constraints;
E. SAT/SMT/CP formulations over modular residue/order conditions where useful;
F. literature-derived constructions for strong Lucas pseudoprimes, then filter/engineer base-2 compatibility;
G. reverse search: generate strong base-2 pseudoprimes from factor constraints and optimize Lucas failure distance.

Use modular prefilters aggressively before arbitrary-precision verification. Parallelize by structural family, not overlapping numeric ranges.

## Fitness for heuristic search
If using evolutionary/local search, define diagnostic scores from exact modular conditions but never confuse a score with acceptance. Track which component fails and by what algebraic condition.

## Deliverable
A candidate is valid only when:
- factor1 > 1, factor2 > 1;
- n=factor1*factor2 is odd;
- both independent implementations accept the BPSW conditions.

Store candidate and factorization in machine-readable JSON, independent verification logs, and a mathematical explanation of how it was found.

Seed reference: https://samaritan-research.org/frontiermath/open-problems/baillie-psw
