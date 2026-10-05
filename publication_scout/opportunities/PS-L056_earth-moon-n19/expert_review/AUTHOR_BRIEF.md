# PS-L056 author brief

## Target result
Every biplanar graph on 19 vertices is 9-colourable, implying (N_{10}ge20).

## Current internal state
Every finite order-19 leaf is closed. The complete argument is now assembled in `manuscript/N19_CHAIN_DRAFT.md`.

## Strongest evidence
- t=13,14 excluded analytically by edge counting.
- t=12 and t=15 have repaired proof drafts that survived an agent referee with only repairable gaps.
- leaf 11: 299/299 cases UNSAT in two different encodings, plus verified DRAT for all primary CNFs.
- leaf 16: independent finite enumerations and independently reimplemented attachment checks.

## Actual remaining blockers
1. n<=18 external input/reproduction;
2. human audit of t=12/t=15;
3. full-source confirmation of the Szeider alpha<=2 theorem;
4. human review of leaf-11 encoding logic;
5. whole-chain specialist sign-off.

Additional blind search over the already closed finite leaves is lower value than resolving these dependencies.
