# F05 — fixed-(n,Delta) exact extremal audit

## Method
Every connected labeled simple graph through n=6 was enumerated. For each graph, the rooted unit-demand/unit-resistance DNR tree optimum was computed by exhaustive spanning-tree enumeration, and Gupta P2 was computed exactly over the rationals from the reduced Laplacian. Records were grouped by maximum degree Delta. Root is vertex 0.

Hand unit tests:
- star: P2 = tree = n-1;
- complete graph K_n: P2 = tree = n-1 (star is optimal);
- trees: P2 = tree identically.
These reconcile the solver normalization.

## Exact record ratios
n=3:
- Delta 2: 1.

n=4:
- Delta 2: 6/5.
- Delta 3: 6/5.

n=5:
- Delta 2: 1.
- Delta 3: 15/11.
- Delta 4: 21/17.

n=6 (all 26,704 connected labeled graphs):
- Delta 2: 38/35.
- Delta 3: 31/22.
- Delta 4: 3/2.
- Delta 5: 16/13.

These records immediately falsify simple monotonicity in Delta: at n=6 the maximum occurs at Delta=4, not Delta=5. Complete graphs are not bad instances; K_n has ratio 1.

## Structural signal
The n=5,Delta=3 record is exactly the previously discovered K2,2-plus-one-leaf motif (15/11). At n=6,Delta=4 the record 3/2 is a related two-layer graph: root adjacent to three intermediates, a high-demand hub adjacent to those three plus one leaf. This is H(k,m) with k=1,m=3. Its exact formula from direct conservation/symmetry gives tree=16 and P2=32/3, ratio=3/2, matching exhaustive enumeration.

Thus the parallel-arm family is genuinely small-instance extremal for at least (n,Delta)=(5,3) and (6,4), but not globally for all Delta.

## Candidate restricted conjecture
For the slice n=m+3, Delta=m+1 (equivalently H(1,m): m parallel two-edge arms plus one hub leaf), H(1,m) may maximize OPT_tree/P2 among rooted unit-demand/unit-resistance simple graphs with those parameters.

For H(1,m):
T = m+13,
R = m+5+8/m,
ratio = (m+13)/(m+5+8/m).
Verified extremal only at m=2 (n=5,Delta=3) and m=3 (n=6,Delta=4). This is a conjecture, not a theorem.

## Novelty/priority warning
Gupta et al. already establish broad general-graph lower-bound/approximation phenomena for P2. No publication claim should be based merely on another asymptotic bad family. A fixed-(n,Delta) exact extremal theorem would be materially different, but requires n>=7 computational evidence and a proof.

## Next decisive gate
Use isomorphism-reduced enumeration/branch-and-bound for n=7 on the slice Delta=5, then attempt a symmetrization/compression proof for H(1,m). If n=7 falsifies the pattern, PARK this restricted route.
