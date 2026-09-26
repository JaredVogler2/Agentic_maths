#!/usr/bin/env python3
"""R2 (resumed run): size of the "end case" (no Bettinelli bug) in Magog(n,k), k = 2, 3.

k = 2: Bettinelli's cases 2 + 3 = Magog objects without a bug (b_{j+1} > a_j + 1, j = 1..n-2).
k = 3: objects without a bug in either adjacent pair (the doubly bug-free class used by
endrule_csp.py), and the conflict class K = Kend = n-2 of the laminar scheme
(pred (1,1,0): bugs counted only at t <= n-3).
Output: one line per (k, n) with counts and fractions.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    for n in range(4, nmax + 1):
        tot = nob = 0
        for a, b in f1.gen_f1(n, 2, 'M'):
            tot += 1
            nob += all(b[j + 1] <= a[j] + 1 for j in range(n - 2))
        print(f"k=2 n={n}: {tot} objects, no bug (Bettinelli cases 2+3) {nob} = {nob / tot:.3f}", flush=True)
    for n in range(5, nmax + 1):
        tot = free = kend = 0
        for a, b, c in f1.gen_f1(n, 3, 'M'):
            tot += 1
            b01 = [j for j in range(n - 2) if b[j + 1] > a[j] + 1]      # 0-based j <-> bug position t = j+1
            b12 = [j for j in range(n - 3) if c[j + 1] > b[j] + 1]
            free += not b01 and not b12
            kend += all(j + 1 > n - 3 for j in b01 + b12)                 # no conflict at t <= n-3
        print(f"k=3 n={n}: {tot} objects, doubly bug-free {free} = {free / tot:.3f}, "
              f"laminar end class K=n-2 {kend} = {kend / tot:.3f}", flush=True)


if __name__ == "__main__":
    main()
