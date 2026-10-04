# Independent adversarial audit of F02 gap-2 family

## Algebraic reproduction
For G_k, all k pendant edges are bridges and each carries unit flow in every feasible tree and in the splittable relaxation.

Collapse those fixed contributions. The remaining core is K_{2,2} with root 0, opposite vertex 1 having aggregate demand k+1, and side vertices 2,3 each demand 1.

### Tree optimum
Any spanning tree of K_{2,2} deletes one of its four edges. By symmetry there are two objective types. If an edge incident to vertex 1 is deleted, one branch carries k+1 into vertex 1 and the corresponding root edge carries k+2; the other root edge carries 1. Core energy=(k+1)^2+(k+2)^2+1. Deleting a root edge instead forces the demand of that side vertex through vertex 1 and produces a strictly larger routing for k>=0 (equal only at k=0 under symmetry). Direct enumeration of the four deleted-edge cases confirms the stated minimum. Adding k pendant loss gives (k+2)(2k+3).

### Splittable optimum
Orient core edges away from root and let x be flow 2->1; then k+1-x is flow 3->1. Conservation gives root flows x+1 and k+2-x. Core energy
F(x)=x^2+(k+1-x)^2+(x+1)^2+(k+2-x)^2.
This strictly convex quadratic has F'(x)=8x-4(k+1), hence unique minimizer x=(k+1)/2. Substitution plus pendant loss k gives k^2+5k+5.

### Limit and monotonicity
g_k=(2k^2+7k+6)/(k^2+5k+5).
2-g_k=(3k+4)/(k^2+5k+5)>0, so g_k<2.
A direct difference calculation gives
g_{k+1}-g_k=(3k^2+11k+9)/((k^2+5k+5)(k^2+7k+11))>0.
Therefore g_k increases strictly to 2.

## Audit verdict
PASS. The proof does not rely on the search program. The only remaining publication gate for F02 is novelty/source comparison, not mathematical correctness.

## Literature status 2026-10-04
Targeted searches for DNR + integrality gap + splittable/electrical/confluent flow did not locate this K2,2-plus-pendants family. Wallisch et al. 2026 establish APX-hardness and O(sqrt(n)) approximation for 1-DNR, but search-visible text does not establish priority for this explicit relaxation-gap theorem. This is not sufficient for a novelty claim: full-paper theorem/proof inspection remains mandatory.
