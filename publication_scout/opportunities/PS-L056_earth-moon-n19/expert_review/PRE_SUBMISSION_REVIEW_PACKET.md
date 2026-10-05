# PS-L056 pre-submission review packet — order 19 Earth–Moon bound

Status: **assembled conditional proof draft; not yet independently verified.**

## Proposed theorem if all dependencies survive

Every biplanar graph on 19 vertices is 9-colourable. Equivalently, the minimum order (N_{10}) of a 10-chromatic biplanar graph satisfies (N_{10}ge20).

## Read this first

1. `manuscript/N19_CHAIN_DRAFT.md` — complete dependency graph and argument.
2. `manuscript/T12_T15_PROOF_v2.md` — repaired analytic leaves.
3. F02 leaf-11 finding and verification artifacts.
4. F01 leaf-16 finding and `research/P03_LEAF16_REFEREE_2026-10-02.md`.
5. `literature/SZEIDER_RECHECK_2026-10-05.md`.

## What the reviewer should attack

### Upstream reduction
1. Is the n<=18 input sufficient to let us take a 19-vertex counterexample to be 10-critical on all 19 vertices?
2. Are the edge/K9/minimum-degree consequences of biplanarity and criticality used correctly?
3. For alpha>=3, does deleting an independent triple and choosing a 9-critical core exhaustively reduce to t=11..16?
4. Are t=13 and t=14 excluded by the displayed edge lower bounds without a hidden hypothesis?

### Analytic leaves
5. Is the t=12 degree-9 diamond argument valid after the list-colouring repair in v2?
6. Is the t=15 Gallai decomposition exhaustive, and are every singleton-colouring/blocking subcase and external critical-graph theorem used under the correct hypotheses?

### Leaf 11 computation
7. Does the 299-orbit classification exhaust every possible outside graph?
8. Do the static SAT and CEGAR encodings express non-9-colourability, degree, edge-budget and K9-freeness correctly?
9. Are the symmetry breaks valid?
10. Do the positive/negative controls meaningfully test modelling mistakes, not just solver correctness?

### Leaf 16 computation
11. Is the universal-apex reduction valid?
12. Are the 1,522 alpha=2 bases and 500,000 12-vertex cores exhaustive under the stated constraints?
13. Are the attachment clauses exactly equivalent to the needed chromatic-number conditions?

### External sources
14. Does the EpsilonPhoenix n<=18 result merit use as an external input, or should it be independently reproduced before submission?
15. Does Szeider's full theorem/Lean statement exactly match “every biplanar graph with independence number at most 2 is 9-colourable”?
16. Are all Gallai / Kostochka–Yancey / thickness(K9) citations and formulations correct?

## Current evidence strength

- t=12/t=15: agent referee + repaired manuscript + finite checks, but no human proof audit.
- leaf 11: 299/299 UNSAT in two distinct code bases; 299/299 DRAT proofs for the primary CNFs; orbit and control checks.
- leaf 16: two independent core-enumeration routes; independently reimplemented attachment logic; hostile referee found no blocking issue.
- alpha<=2: exact public statement of Szeider's current preprint rechecked.
- n<=18: still the largest upstream dependency.

The correct review strategy is to attack the **reduction and modelling equivalences**, not simply rerun SAT solvers.

## Requested verdict

For each of the five components — upstream reduction, t=12, t=15, leaf 11, leaf 16 — give:
- SURVIVES;
- SURVIVES_WITH_FIXES;
- MAJOR_GAP;
- INVALID.

Then give separate assessments for the external n<=18 and Szeider dependencies.

No public “N10>=20 proved” wording should be used until all components survive independent human review.
