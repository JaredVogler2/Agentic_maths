#!/usr/bin/env python3
"""Independent P06 k=3 recursive-stratum experiment."""
from p06 import gogmagog as gm

def reduce_gog(x):
    return tuple(tuple(v - 1 for v in row) for row in x[1:])

def expand_gog(y):
    return ((1, 2, 3),) + tuple(tuple(v + 1 for v in row) for row in y)

def reduce_magog(x):
    return tuple(tuple(v - 1 for v in row[1:]) for row in x)

def expand_magog(y):
    return tuple((1,) + tuple(v + 1 for v in row) for row in y)

def check(n):
    G = list(gm.iter_gog_trapezoids(n, 3))
    M = list(gm.iter_magog_trapezoids(n, 3))
    G2 = [x for x in G if x[1][0] == 2]
    M2 = [x for x in M if x[2][1] == 2]
    Gprev = set(gm.iter_gog_trapezoids(n - 1, 3))
    Mprev = set(gm.iter_magog_trapezoids(n - 1, 3))
    assert {reduce_gog(x) for x in G2} == Gprev
    assert {reduce_magog(x) for x in M2} == Mprev
    assert all(expand_gog(reduce_gog(x)) == x for x in G2)
    assert all(expand_magog(reduce_magog(x)) == x for x in M2)
    return n, len(G), len(G2), len(M2), len(G)-len(G2)

if __name__ == "__main__":
    print("n,total,gog_value2,magog_value2,residual")
    for n in range(4, 8):
        print(",".join(map(str, check(n))))
