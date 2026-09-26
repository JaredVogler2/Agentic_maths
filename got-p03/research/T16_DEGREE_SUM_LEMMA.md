# P03 t=16: independent-triple criticality and degree-sum obstruction

## Setting
Assume the unresolved global t=16 branch from research/P03_SMALL_ORDER_NOTES.md.

Then G = K1 join J, where:
- |V(J)| = 18;
- J is 9-critical;
- e(J) <= 84;
- G is K9-free, hence omega(J) <= 7;
- under the global-minimum convention, for every independent triple T in G, every 9-critical subgraph of G-T spans G-T.

## Lemma 1 — hereditary criticality
For every independent triple T subset V(J), J-T is 8-critical.

### Proof
T is also independent in G. By the global t=16 convention, a 9-critical subgraph Q of G-T must span all 16 vertices of G-T. The universal apex z remains universal, so Q = K1 join (J-T).

A join K1 join H is 9-critical only if H is 8-critical: chi(K1 join H)=1+chi(H), giving chi(H)=8; deleting any vertex of H from Q lowers chromatic number to at most 8, hence deleting that vertex from H lowers chromatic number to at most 7. Deleting the apex gives H itself, which is 8-chromatic. Therefore H=J-T is 8-critical.

## Lemma 2 — degree-sum obstruction
For every independent triple T={x,y,z} in J,

    d_J(x)+d_J(y)+d_J(z) <= 29.

### Proof
T is independent, so deleting T removes exactly the sum of its three J-degrees:

    e(J-T) = e(J) - sum_{v in T} d_J(v).

By Lemma 1, J-T is an 8-critical graph on 15 vertices. Gallai's bound in the range k+2 <= n <= 2k-1 gives

    e(J-T) >= C(15,2) - (15-8)^2 - 1 = 105 - 49 - 1 = 55.

Since e(J) <= 84,

    sum d_J(v) = e(J)-e(J-T) <= 84-55 = 29.

## Immediate consequences
1. No independent triple contains three vertices all of degree >=10.
2. More generally, any three pairwise nonadjacent vertices with degree sum >=30 eliminate the global t=16 branch immediately.
3. Since J is 9-critical, delta(J)>=8. Thus the only possible degree triples on an independent triple have total 24..29.
4. In the complement H=bar(J), every triangle abc satisfies

    d_H(a)+d_H(b)+d_H(c) >= 22,

because d_H(v)=17-d_J(v).

This is a useful generator/SAT constraint: forbid every independent triple whose J-degree thresholds force sum >=30. It is substantially cheaper than a coloring or thickness test.

## Claim status
Derived lemma. It follows from the existing global t=16 convention plus standard critical-graph edge bounds. It does not by itself close t=16 and no novelty claim is made.
