#!/usr/bin/env python3
"""
Scans with the closed form (cross-validated against brute force and DP in
rt_run_checks.py).  Exact integers throughout.

  python3 rt_scan.py kmin kmax [extra] [floor|ceil]
For each k: smallest n at which (2.34) fails, the witness pairs at that n,
and the list of n in [n_min, n_min + extra] at which (2.34) does NOT fail.
k = 2 is scanned up to n = 4000 (expect no violation).
"""
import sys
import math
from rt_bi import N_table, has_violation_fast, violations_234


def scan_k(k, nmax, extra, half="floor"):
    N = N_table(k, nmax + extra + 2)
    nmin = None
    n = 1
    while n <= nmax:
        if has_violation_fast(n, k, N, half):
            nmin = n
            break
        n += 1
    if nmin is None:
        return None, None, None
    v = violations_234(nmin, k, N, half=half)
    holes = [m for m in range(nmin + 1, nmin + extra + 1) if not has_violation_fast(m, k, N, half)]
    return nmin, v, holes


if __name__ == "__main__":
    kmin = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    kmax = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    extra = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    half = sys.argv[4] if len(sys.argv) > 4 else "floor"
    print(f"first-half convention: {half}")
    if kmin <= 2:
        N = N_table(2, 4001)
        bad = [n for n in range(1, 4001) if has_violation_fast(n, 2, N, half)]
        print(f"k=2: n=1..4000, n with a violation: {bad}")
        kmin = 3
    for k in range(kmin, kmax + 1):
        nmin, v, holes = scan_k(k, 20000, extra, half)
        if nmin is None:
            print(f"k={k}: no violation found up to n=20000")
            continue
        pairs = [(t, j, i) for (t, j, i, Dj, Di) in v]
        t, j, i, Dj, Di = v[0]
        rel = math.log10(Dj - Di) - math.log10(Dj) if Dj != Di else float('-inf')
        print(f"k={k}: n_min={nmin}; violating (t,j,i) at n_min: {pairs}; "
              f"log10 rel gap of first = {rel:.2f}; non-failing n in (n_min, n_min+{extra}]: {holes}",
              flush=True)
