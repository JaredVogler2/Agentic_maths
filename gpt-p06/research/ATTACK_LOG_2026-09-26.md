# P06 k=3 independent attack log — 2026-09-26

## Scope
Independent branch only. Primary P06 files are read-only.

## Confirmed structural reduction
The value-2 boundary stratum from RECURSIVE_BOUNDARY_DISCOVERY.md gives an exact recursive copy of (n-1,3) on each side. Consequently a uniform k=3 bijection can be built inductively if one constructs a compatible bijection between the residual strata d_(2,1)=1 and c_(3,2)=1.

Residual sizes:
n=4: 35
n=5: 345
n=6: 4475
n=7: 71643.

This converts the target from an unconstrained bijection of all objects to a boundary-preserving recursive problem.

## Literature falsification
Fresh searches using the candidate's own structural keywords found Bettinelli's 2016 statement that his k=2 operation cannot be naively extended to k=3 because sliding two consecutive rows in the presence of a third row can break the defining rules. No source found in these searches states the d21/c32 recursive boundary reduction. Absence from this search is NOT a novelty proof.

## Working construction hypothesis
Treat the recursive boundary peel as the outer case of a piecewise bijection. On the residual case:
1. convert to the two-layer data used by the known k=2 map;
2. apply the k=2 box move;
3. detect the first inequality broken by the third layer;
4. repair only the minimal interval needed to restore interlacing;
5. record enough local information in the image to make the repair reversible.

The key design constraint is reversibility. A rule is rejected unless its inverse can identify the same repair interval from the image alone.

## Computational stopping criterion
Blind permutation search on the residual sets is not reasonable: already n=7 has 71,643 residual objects. The feasible search is over low-description-length local transformations / recursive decompositions, trained on n=5,6 and falsified on n=7.

## Secondary experimental lead
Within residual strata for n=5,6,7, a 7-object sub-stratum appears on both sides:
Gog: d_(n-2),3 = 3.
Magog: c_(3,3) = c_(1,n).
This requires structural interpretation before use; it is not a claim.

## Current assessment
P06 remains computationally reasonable only as structured rule discovery, not arbitrary matching. The boundary recursion is concrete progress because it supplies an induction scaffold and removes an exact copy of the preceding problem at every n.
