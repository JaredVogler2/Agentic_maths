#!/usr/bin/env python3
"""R3: min-cost matching Gog -> Mo inside (s,t,u1,u2)-classes with cost = L1 distance between
beta(x) (row-wise Deutsch/bubbling image, a pair of Mo rows) and y.  Measures how far an
(s,t,u1,u2)-preserving bijection must deviate from the product map beta.  EXPERIMENTAL.
"""
import sys
from collections import Counter, defaultdict
from ortools.graph.python import linear_sum_assignment
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W
from wbubble import bubble_row


def st4(R):
    A, B = R
    s, t = W.st_w(R)
    nonup = lambda row: sum(1 for i in range(len(row) - 1) if row[i + 1] <= row[i])
    return (s, t, nonup(A), nonup(B))


def main():
    n = int(sys.argv[1])
    cls = defaultdict(lambda: ([], []))
    for R in W.gen_gog_w(n, 2):
        cls[st4(R)][0].append(R)
    for R in W.gen_mo_w(n, 2):
        cls[st4(R)][1].append(R)
    dist = Counter()
    total = 0
    for k, (g, m) in cls.items():
        bg = [tuple(bubble_row(r) for r in R) for R in g]
        assert all(st4(x) == k for x in bg)
        L = len(g)
        a = linear_sum_assignment.SimpleLinearSumAssignment()
        for i in range(L):
            for j in range(L):
                a.add_arc_with_cost(i, j, sum(abs(x - y) for r1, r2 in zip(bg[i], m[j]) for x, y in zip(r1, r2)))
        a.solve()
        total += a.optimal_cost()
        for i in range(L):
            dist[a.cost(i)] += 1 if False else 0
            j = a.right_mate(i)
            dist[sum(abs(x - y) for r1, r2 in zip(bg[i], m[j]) for x, y in zip(r1, r2))] += 1
    print(f"n={n}: min total L1(beta(x), y) = {total}; distribution {sorted(dist.items())}")


if __name__ == "__main__":
    main()
