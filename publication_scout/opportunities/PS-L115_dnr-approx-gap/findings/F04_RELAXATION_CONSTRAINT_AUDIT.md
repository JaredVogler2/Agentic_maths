# F04 — constraint-for-constraint relaxation audit (Gupta 2022 / Wallisch 2026)

Date: 2026-10-04

## Verdict
The relaxation implemented by `verification/exact_gap_miner.py` is **exactly Gupta et al.'s flow relaxation P2** for the unit-resistance/unit-demand instances used here. There is no missing capacity, sign, path, tree, integrality, or confluence constraint in P2.

Gupta P0:
min sum_e r_e f_e^2
subject to flow conservation Bf=b and support(f) acyclic.

Gupta P2 (flow relaxation):
min f^T R f
subject only to Bf=b.

Our solver:
- undirected graph represented with arbitrary orientation;
- unit resistances R=I;
- root demand is minus total nonroot demand;
- every nonroot demand is +1;
- solves the reduced Laplacian system L phi=b;
- returns b^T phi, equivalently min{f^T f : Bf=b}.

Thus our `OPT_split` is Gupta's electrical-flow lower bound definition-for-definition.

## Consequence for F02/F03 novelty
Gupta et al. explicitly state that they already construct a general-graph separation of order Theta(Delta) between optimal tree energy and this flow relaxation, where Delta is maximum degree and may be linear in n. Therefore:
- F02's exact gap tending to 2 is mathematically correct but not a new asymptotic gap phenomenon.
- the generalized parallel-arm construction suggesting Omega(n) is also not new in asymptotic order, even if its exact closed form/family differs.
- PS-L115 must NOT claim discovery of a linear integrality gap for Gupta P2.

The only potentially surviving contribution is a sharper exact extremal theorem for a restricted graph class / fixed (n,Delta), if it improves or characterizes Gupta's construction. That requires reading and matching their Section 3 construction before promotion.

## Wallisch 2026 comparison
Wallisch et al. formulate 1-DNR itself as minimum squared-Euclidean-norm **confluent** flow for uniform resistances. Confluence means the routing does not split downstream flow arbitrarily; in the single-source undirected DNR setting it corresponds to the radial/tree routing structure.

Their headline O(sqrt(n)) result is an approximation algorithm for the confluent/tree problem, not a statement that Gupta P2 has O(sqrt(n)) integrality gap on arbitrary general graphs. Hence there is no contradiction between:
1. Gupta P2 having Theta(Delta)=Theta(n) gap on some general graphs, and
2. Wallisch et al. computing an O(sqrt(n))-approximate confluent solution by other structural/rounding arguments.

## Constraint map

| Feature | Gupta P0 | Gupta P2 | our split solver | Wallisch 1-DNR |
|---|---|---|---|---|
| flow conservation | yes | yes | yes | yes |
| quadratic energy | sum r_e f_e^2 | same | same, r=1 | squared Euclidean norm for uniform r |
| acyclic/tree support | yes | **dropped** | dropped | represented as confluence/tree routing |
| splitting allowed | no in feasible tree routing | yes | yes | no (confluent) |
| capacities | none in stated model | none | none | uncapacitated |
| unit resistances required | no | no | yes in our instances | yes for O(sqrt(n)) theorem |
| unit demands required | no | no | yes in our instances | theorem/model permits demand formulation; exact assumptions should be checked per theorem |

## Research decision
Downgrade the broad PS-L115 claim. Preserve F02 as an independently verified exact example, but mark the asymptotic-gap novelty target as PRIOR_ART_COLLISION. Continue only on the narrower question:
**Can one characterize the exact maximum Gupta-P2 integrality gap for a restricted bounded-degree/series-parallel/bipartite family, or improve the known constant/order with an exact extremizer theorem not already in Gupta et al.?**

No publication novelty claim until the original Gupta gap construction is reconstructed side-by-side.
