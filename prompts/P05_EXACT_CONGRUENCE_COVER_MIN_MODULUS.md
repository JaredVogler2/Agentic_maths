# P05 — Exact Congruence Covers with Minimum Modulus >= 3

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

## Mission
Investigate the question recorded in the computational-open-problems discussion: for every n >= 17, is there an exact cover of [n] by distinct-modulus congruence classes, each class hitting at least two interval elements, with smallest modulus m1 >= 3?

First verify the exact definition and current status.

## Strategy
This target has a universal quantifier, so split it into:
1. computational census for finite n;
2. discovery of recursive extension operations;
3. attempt to convert recurring computational structure into a proof for all sufficiently large n;
4. finite verification of remaining base cases.

Build CP-SAT/exact-cover solvers as in P04. For every n, store canonical lexicographically minimal certificates and structural features.

## Pattern mining
Search solutions for transformations mapping a cover of n to covers of n+c. Look for:
- append/split operations;
- affine transformations of residues/moduli;
- periodic families in n modulo q;
- local replacement gadgets;
- templates parameterized by n.

Have a separate agent infer candidate recurrences/templates from solution data, and another agent aggressively falsify them.

## Proof objective
A complete resolution should ideally be:
- finitely many explicit base covers;
- one or more rigorously proved extension lemmas covering every n>=17.

Do not claim the universal statement from testing many n.

## Secondary output
If a counterexample n is found, prove nonexistence with an exhaustive exact-cover/SAT certificate and independent reproduction.

Seed: MathOverflow "Open problems which might benefit from computational experiments."
