#!/usr/bin/env python3
"""R3 step 4: inside each class of the 5-statistic refinement (forced.py), find a min-cost perfect matching
Gog -> Mo for a W-frame cost, and report how structured it is.  EXPERIMENTAL (a table, not a rule).
Cost: L1 distance of the W-arrays (height picture converted back to W rows).
"""
import sys
from collections import Counter
from ortools.graph.python import linear_sum_assignment
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from forced import classes


def to_w_gog(p, q):
    A = tuple(i + 1 - v for i, v in enumerate(q))
    B = tuple(i + 1 - v for i, v in enumerate(p))
    return A, B


def to_w_mo(b, a):
    return tuple(v + 1 for v in a), tuple(v + 1 for v in b)


def cost(G, M):
    return sum(abs(x - y) for r1, r2 in zip(G, M) for x, y in zip(r1, r2))


def main():
    n = int(sys.argv[1])
    cls = classes(n)
    total = 0
    pairs = []
    uniq = 0
    for k, (g, m) in cls.items():
        assert len(g) == len(m)
        Gw = [to_w_gog(*x) for x in g]
        Mw = [to_w_mo(*y) for y in m]
        L = len(g)
        a = linear_sum_assignment.SimpleLinearSumAssignment()
        for i in range(L):
            for j in range(L):
                a.add_arc_with_cost(i, j, cost(Gw[i], Mw[j]))
        assert a.solve() == a.OPTIMAL
        total += a.optimal_cost()
        for i in range(L):
            pairs.append((k, Gw[i], Mw[a.right_mate(i)]))
    print(f"n={n}: total W-L1 cost {total}, mean per object {total / len(pairs):.3f}")
    same = sum(1 for k, G, M in pairs if G == M)
    print(f"  identity pairs: {same}")
    dist = Counter(cost(G, M) for k, G, M in pairs)
    print("  cost distribution:", sorted(dist.items()))
    if n <= 5:
        for k, G, M in sorted(pairs):
            if G != M:
                print("   ", k, ''.join(map(str, G[0])) + '/' + ''.join(map(str, G[1])), '->',
                      ''.join(map(str, M[0])) + '/' + ''.join(map(str, M[1])))


if __name__ == "__main__":
    main()
