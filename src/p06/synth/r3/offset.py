#!/usr/bin/env python3
"""R3: offset families in the height picture (statlib.py).  EXPERIMENTAL.
  Gog^(d)(n) = {(p,q): p in Dyck_{n-1}, q in Dyck_n, p_i <= d + min(q_i, q_{i+1})}
  Mo^(d)(n)  = {(b,a): b in Dyck_{n-1}, a in Dyck_n, a_i <= d + b_i (i <= n-1)}
(d = 0: Gog(n,2), Mo(n,2)).  Dyck = height sequences h_1 = 0, 0 <= h_{i+1} <= h_i + 1.
Stats: Gog (ret p, fph q); Mo (fph b, ret a).
"""
import sys
from collections import Counter


def dyck(L):
    out = []

    def rec(h):
        if len(h) == L:
            out.append(tuple(h))
            return
        for v in range(0, h[-1] + 2):
            h.append(v)
            rec(h)
            h.pop()
    if L == 0:
        return [()]
    rec([0])
    return out


def ret(h):
    return sum(1 for v in h if v == 0)


def fph(h):
    k = 0
    for i, v in enumerate(h):
        if v == i:
            k = i + 1
        else:
            break
    return k


def gog_d(n, d):
    P = dyck(n - 1)
    Q = dyck(n)
    for q in Q:
        m = [d + min(q[i], q[i + 1]) for i in range(n - 1)]
        for p in P:
            if all(p[i] <= m[i] for i in range(n - 1)):
                yield p, q


def mo_d(n, d):
    B = dyck(n - 1)
    A = dyck(n)
    for a in A:
        for b in B:
            if all(a[i] <= b[i] + d for i in range(n - 1)):
                yield b, a


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    for d in range(0, 4):
        for n in range(2, N + 1):
            cg = Counter((ret(p), fph(q)) for p, q in gog_d(n, d))
            cm = Counter((fph(b), ret(a)) for b, a in mo_d(n, d))
            print(f"d={d} n={n} |Gog^d|={sum(cg.values())} |Mo^d|={sum(cm.values())} (s,t) equal: {cg == cm}",
                  flush=True)
