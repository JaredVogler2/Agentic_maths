# P06 — Computational Discovery of a Gog–Magog Bijection

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

## Mission
Search for an explicit, comprehensible bijection between the relevant Gog and Magog trapezoid families underlying equinumeracy phenomena in alternating-sign-matrix / plane-partition combinatorics.

This is not merely "match objects by index." The target is a uniform mathematical rule with an inverse and ideally preservation/explanation of meaningful statistics. Freeze the precise variant from current literature before coding.

## Phase 1 — exact generators
Implement independent generators for both object classes for small n. Verify known enumeration counts from primary literature.

## Phase 2 — feature algebra
For each object compute rich local/global features: row/column sums, inversion-like statistics, boundary paths, height functions, monotone triangle data, local patterns, symmetry statistics, generating-function weights.

Identify statistics whose distributions match exactly across both classes for n through the feasible range.

## Phase 3 — bijection synthesis
Represent transformations using a DSL of local moves:
- path toggles;
- jeu-de-taquin-like moves;
- row/column local rewrites;
- growth-diagram rules;
- piecewise affine transformations on encodings;
- recursive decomposition and reassembly.

Use program synthesis / e-graphs / genetic programming / constraint solving to search for low-description-length invertible maps that fit all enumerated cases.

## Phase 4 — falsification
Test candidate rules on n not used for synthesis. Search exhaustively for the smallest failure. Require an explicit inverse.

## Phase 5 — proof extraction
Once a compact rule survives, derive termination, well-definedness, image membership, injectivity/surjectivity, and statistic preservation. Formalize key lemmas where feasible.

## Deliverable
Code, datasets, transformation rule, inverse, exhaustive validation range, smallest known stress tests, and proof draft.

Seed: MathOverflow's computational-open-problems discussion citing the Gog/Magog trapezoid bijection challenge and Richard Stanley/Igor Pak references.
