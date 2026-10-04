# F02 — explicit asymptotic gap-2 family for the splittable electrical-flow relaxation

Let G_k have vertices {0,1,2,3} plus k leaves l_1,...,l_k, root/source 0, unit demand at every nonroot vertex, unit resistances, edges
(0,2),(0,3),(1,2),(1,3), and (1,l_i) for every i.
Thus the core is K_{2,2}, with all k extra leaves attached to the nonroot vertex 1.

## Exact integer optimum
Every leaf edge is forced and carries one unit, contributing k. To connect vertex 1 and its k leaves to root through a spanning tree, exactly one of the two symmetric arms 0-2-1 or 0-3-1 is used (the other core-side vertex attaches directly to 0). The edge incident to vertex 1 on that chosen arm carries k+1 units; the root-side edge on that arm carries k+2 units; the unused root spoke carries one unit. Hence
OPT_tree(k)=k+(k+1)^2+(k+2)^2+1=(k+2)(2k+3).

## Exact splittable relaxation
The k leaf edges remain forced and contribute k. By symmetry the aggregate load k+1 at vertex 1 splits equally across the two length-2 parallel arms. Each of the two 1-to-{2,3} edges carries (k+1)/2. Each root spoke additionally serves its local unit demand, so carries (k+3)/2. Therefore
OPT_split(k)=k+2((k+1)/2)^2+2((k+3)/2)^2=k^2+5k+5.

Thus the exact integrality gap is
g_k=((k+2)(2k+3))/(k^2+5k+5),
which tends monotonically to 2 from below.

Exact checks for k=0..8 reproduce:
6/5, 15/11, 28/19, 45/29, 66/41, 91/55, 120/71, 153/89, 190/109.

## Significance
This is a genuine infinite-family lower bound of 2-o(1) for the specific splittable quadratic/electrical-flow relaxation used in PS-L115. It is stronger than the previous cycle control and was discovered by exact small-graph mining. Novelty relative to the 2026 DNR approximation paper must still be checked carefully: if their analysis already states a factor-2 lower-bound family for this relaxation, this becomes reproduction rather than a new result.

No claim is made about the approximation ratio of their full randomized rounding algorithm.
