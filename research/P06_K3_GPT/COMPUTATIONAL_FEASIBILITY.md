# P06 k=3 — computational feasibility checkpoint

## Verdict
The problem is computationally feasible for **structured discovery**, but not for unconstrained synthesis of a bijection.

At n=7 the residual boundary class already has 71,643 objects. An arbitrary bijection search has 71,643! possibilities and is meaningless mathematically even if a matching were produced.

## What remains feasible
- exact enumeration and validation for n=5,6,7;
- statistic-distribution mining across all residual objects;
- testing low-description-length piecewise/local transformations;
- explicit forward/inverse round-trip checks;
- training on n=5,6 with n=7 held out;
- recursive use of the confirmed value-2 boundary peel.

## Search discipline
A candidate transformation must:
1. be defined uniformly in n;
2. use local/structural information, not rank;
3. produce a valid target object;
4. have an explicit inverse recoverable from the image;
5. pass full-set tests on training n;
6. pass a withheld n without modification.

## Current discovery
The exact recursive boundary stratum remains the strongest structural result:
d_(2,1)=2 on Gog and c_(3,2)=2 on Magog each reduce bijectively to the full (n-1,3) family.

Thus the only new transformation needed at each induction step is the residual d_(2,1)=1 <-> c_(3,2)=1 map.

## Current obstacle
The published k=2 box-moving map cannot simply be iterated with a third layer; Bettinelli explicitly reports that a third row can make the slide break the defining inequalities. A successful k=3 map therefore needs either:
- a reversible correction to that slide;
- a different intermediate object;
- or a deeper recursive partition of the residual class.

## New experiment
`experiments/p06_k3_gpt/feature_search.py` searches exact cross-family distributions of low-complexity cell, difference, equality and threshold statistics simultaneously across n=5,6,7. Its purpose is to find candidate observable states for further recursive partitioning while suppressing finite-size coincidences.

## Stop condition
Do not escalate to arbitrary SAT/permutation matching over 71,643 objects. If low-description-length recursive/local transformations and natural intermediate-object routes fail, classify the current attack as conceptually—not computationally—blocked and hand the evidence to another agent.
