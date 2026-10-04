# F06 — n=7 degree-(n-2) decisive test and corrected family

## Exhaustive slice
For n=7, fix a nonroot hub h of degree 5=n-2 and require the missing hub edge to be the root edge. This loses no labels within that structural slice. Enumerate all 2^15 choices of edges among the six non-hub vertices; 31,744 are connected.

All 7^(7-2)=16,807 labeled spanning trees were precomputed as bitmasks and sorted by exact unit-demand tree loss, so each graph's exact optimum is the first contained tree. P2 was solved over Q by reduced Laplacian elimination.

## Result
Maximum ratio in this complete slice:
OPT_tree=29,
P2=17,
ratio=29/17 = 1.705882...

A maximizing graph has hub 1 adjacent to vertices 2,3,4,5,6 and root 0 adjacent to 2,3,4. This is exactly H(k,m) with k=2 hub leaves and m=3 parallel two-edge arms.

Therefore the previous H(1,m) conjecture is FALSE at n=7. The broader H(k,m) family survives and explains the counterexample.

## Exact H(k,m) formulas
With k hub leaves and m parallel two-edge arms:
T(k,m)=2k^2+7k+m+4,
R(k,m)=3k+2+m+2(k+1)^2/m,
G=T/R.

For fixed n=k+m+2 and maximum degree n-2 at the hub, optimizing over integer k,m gives:
n=5: k=1,m=2, 15/11
n=6: k=1,m=3, 3/2
n=7: k=2,m=3, 29/17
n=8: k=3,m=3, 69/37
n=9: k=3,m=4, 47/23
n=10: k=4,m=4, 136/61
n=11: k=5,m=4, 31/13
n=12: k=5,m=5, 235/91

Balanced k,m are favored asymptotically. Taking k and m both Theta(n) yields G=Theta(n), consistent with Gupta et al.'s already-known Theta(Delta) general-graph phenomenon.

## Research verdict
The exact n=5,6 and complete n=7 degree-(n-2)-hub slice support a possible exact extremal characterization by optimized H(k,m), but this would require a nontrivial global proof. Because Gupta already establishes the asymptotic order, this is not currently a publication-ready discovery.

PS-L115 should remain Level 2 / exploratory restricted-extremal target, not be promoted. The broad gap route is closed by prior art. Future work is justified only if specifically pursuing the exact fixed-(n,Delta) extremal theorem.
