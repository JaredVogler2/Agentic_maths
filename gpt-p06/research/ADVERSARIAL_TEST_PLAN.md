# P06 k=3 adversarial test gate

A candidate is NOT a solution until all gates below pass.

## A. Definition correctness
- Validate every input/output with independent definition-level validators.
- Verify shape conventions against Zeilberger coordinates.
- Test smallest nontrivial n separately.

## B. Totality and bijectivity
For every enumerated object at each feasible n:
- forward map returns exactly one valid target;
- inverse map returns exactly one valid source;
- inverse(forward(x)) == x;
- forward(inverse(y)) == y;
- image cardinality equals family cardinality;
- no collisions.

## C. Holdout
Rule-development sizes: n=5,6.
n=7 is held out: no branch/case/constants may be changed after observing n=7 failures.
If n=7 passes, test random/structured samples at larger n where generation is feasible.

## D. Mutation/fault injection
Deliberately perturb:
- boundary case detector;
- repair interval endpoints;
- +/-1 corrections;
- equality tie handling.
The harness must detect failures, demonstrating tests are not vacuous.

## E. Independent implementation
Reimplement the final rule from its mathematical specification without importing the discovery implementation; compare outputs.

## F. Recursive consistency
On d21=2 / c32=2, verify exact commutation with reduction to n-1 and expansion back to n.

## G. Prior art / novelty
Only after a correct candidate exists:
- search the candidate's exact operations/keywords;
- check Bettinelli, Biane-Cheballah, Fischer and later citations;
- distinguish correctness from novelty.

## Current status
No full candidate exists yet. The recursive boundary case passes the relevant local parts of A/B/F, but the residual map is unresolved.
