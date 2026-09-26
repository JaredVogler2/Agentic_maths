#!/usr/bin/env python3
"""R2: constructive second code path for the prefix-feasibility frontier (prefixfeas.py).

Allowed sets N(X) = {Gog Y : crossed prefix of Y at level K(X) equals that of X} form a laminar
family, so a deepest-first greedy assignment (objects with the largest K first, any free Gog
object in N(X)) succeeds iff condition (*) holds (Hall's theorem for laminar families).
This builds that *table* bijection (a lookup table, NOT a uniform rule) and optionally certifies
it with both project checkers.  It is independent of prefixfeas.feasible().
Usage: python3 laminar_match.py N d1 d2 eps2 ex ey ez dk [--cert]
"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402

OFF = None


def conflict(X, n, d1, d2, eps2, kend):
    a, b, c = X
    for t in range(1, kend + 1):
        if t >= kend:
            break
        if d1 is not OFF and t + 1 <= len(b) and b[t] > a[t - 1] + d1:
            return t
        u = t + eps2
        if d2 is not OFF and 1 <= u and u + 1 <= len(c) and c[u] > b[u - 1] + d2:
            return t
    return kend


def build(n, d1, d2, eps2, offs, dk):
    kend = n + dk
    M = list(f1.gen_f1(n, 3, 'M'))
    G = list(f1.gen_f1(n, 3, 'G'))
    rowlen = (n, n - 1, n - 2)

    def lens(kappa):
        return tuple(max(0, min(rowlen[r], kappa + offs[r])) for r in range(3))

    # index Gog objects by (lens, prefix)
    index = {}
    for kappa in range(1, kend + 1):
        L = lens(kappa)
        if L in index:
            continue
        d = defaultdict(list)
        for gi, Y in enumerate(G):
            d[tuple(Y[r][:L[r]] for r in range(3))].append(gi)
        index[L] = d
    used = [False] * len(G)
    ptr = {}
    order = sorted(range(len(M)), key=lambda i: -conflict(M[i], n, d1, d2, eps2, kend))
    phi = {}
    for i in order:
        X = M[i]
        K = conflict(X, n, d1, d2, eps2, kend)
        L = lens(K)
        key = tuple(X[2 - r][:L[r]] for r in range(3))     # crossed: x<-c, y<-b, z<-a
        lst = index[L].get(key, [])
        p = ptr.get((L, key), 0)
        while p < len(lst) and used[lst[p]]:
            p += 1
        ptr[(L, key)] = p
        if p == len(lst):
            return None, (X, K)
        used[lst[p]] = True
        phi[X] = G[lst[p]]
    return phi, None


def main():
    n = int(sys.argv[1])
    d1, d2, eps2 = [None if v == 'None' else int(v) for v in sys.argv[2:5]]
    offs = tuple(int(v) for v in sys.argv[5:8])
    dk = int(sys.argv[8])
    phi, fail = build(n, d1, d2, eps2, offs, dk)
    if phi is None:
        print(f"n={n} pred=({d1},{d2},{eps2}) offsets={offs} Kend=n{dk:+d}: greedy FAILS (no free Gog object for {fail})")
        return
    assert len(set(phi.values())) == len(phi)
    print(f"n={n} pred=({d1},{d2},{eps2}) offsets={offs} Kend=n{dk:+d}: greedy builds a prefix-respecting bijection "
          f"on {len(phi)} objects")
    if "--cert" in sys.argv:
        import verify_prog
        scr = os.environ.get("R2_SCRATCH", "/tmp")
        table = dict(phi)
        inv = {v: k for k, v in table.items()}
        verify_prog.verify(lambda X, nn: table[X], lambda Y, nn: inv[Y], 3, [n],
                           os.path.join(scr, f"laminar_table_n{n}.json"), os.path.join(scr, "certs"),
                           f"laminar_table_TABLE_ONLY_n{n}")


if __name__ == "__main__":
    main()
