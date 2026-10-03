"""Enumerate all spanning trees of the 33-bus (37-branch) graph by testing every 5-subset of open branches,
and cross-check the count with Kirchhoff's matrix-tree theorem (exact integer Bareiss determinant)."""
import sys, itertools, json
sys.path.insert(0, '../common'); sys.path.insert(0, 'common')
import os
from mpcase import load

def is_spanning_tree(n, edges):
    p = list(range(n))
    def f(a):
        while p[a] != a:
            p[a] = p[p[a]]; a = p[a]
        return a
    for (u, v) in edges:
        ru, rv = f(u), f(v)
        if ru == rv:
            return False
        p[ru] = rv
    return len(edges) == n - 1

def bareiss_det(M):
    M = [row[:] for row in M]; n = len(M); sign = 1; prev = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            for i in range(k + 1, n):
                if M[i][k] != 0:
                    M[k], M[i] = M[i], M[k]; sign = -sign; break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]

def matrix_tree_count(n, edges):
    L = [[0] * n for _ in range(n)]
    for (u, v) in edges:
        L[u][u] += 1; L[v][v] += 1; L[u][v] -= 1; L[v][u] -= 1
    return bareiss_det([row[1:] for row in L[1:]])

if __name__ == '__main__':
    case = sys.argv[1]; out = sys.argv[2]
    d = load(case); n = d['n']; E = [(b[0], b[1]) for b in d['branches']]; m = len(E)
    k = m - (n - 1)
    trees = []; checked = 0
    for opens in itertools.combinations(range(m), k):
        checked += 1
        s = set(opens)
        if is_spanning_tree(n, [E[i] for i in range(m) if i not in s]):
            trees.append([i + 1 for i in opens])
    mt = matrix_tree_count(n, E)
    print('n', n, 'm', m, 'open per tree', k, 'subsets checked', checked, 'spanning trees enumerated', len(trees),
          'matrix-tree count', mt, 'AGREE' if mt == len(trees) else 'DISAGREE')
    json.dump(trees, open(out, 'w'))
