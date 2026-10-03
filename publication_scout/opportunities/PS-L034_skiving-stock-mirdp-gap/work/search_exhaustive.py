"""Exhaustive search over SSP instances given as multisets of item lengths.
Region R(L, n): target L, n items (counted with multiplicity), every length in [1, L-1].
For each instance: if l.b/L - (heuristic lower bound on z_IP) <= THR, the gap is <= THR (since z_LP <= l.b/L) and the
instance is skipped soundly; otherwise z_IP and z_LP are computed exactly. Records max gap per (L, n) and all instances
with gap > THR.
usage: python3 search_exhaustive.py Lmin Lmax nmin nmax THR out.json
"""
import sys, json, time
from fractions import Fraction as F
from itertools import combinations_with_replacement
from collections import Counter
from ssp_core import solve_lp, solve_ip


def heur_lb(items, L):
    """Feasible bin-covering count (valid lower bound on z_IP). items sorted descending."""
    best = 0
    # H1: largest item + fill with smallest items
    it = list(items)
    cnt = 0
    while it and sum(it) >= L:
        s = it.pop(0)
        while s < L and it:
            s += it.pop()
        if s >= L: cnt += 1
    best = max(best, cnt)
    # H2: next-fit decreasing
    s = 0; cnt = 0
    for v in items:
        s += v
        if s >= L: cnt += 1; s = 0
    best = max(best, cnt)
    # H3: best-fit style: add largest item that does not overshoot most; else smallest that completes
    it = list(items); cnt = 0
    while sum(it) >= L:
        s = 0
        while s < L:
            need = L - s
            cand = [v for v in it if v >= need]
            if cand:
                v = min(cand)
            else:
                v = max(it)
            it.remove(v); s += v
        cnt += 1
    best = max(best, cnt)
    return best


def main():
    Lmin, Lmax, nmin, nmax = map(int, sys.argv[1:5]); THR = F(sys.argv[5]); out = sys.argv[6]
    res = {"region": f"L in [{Lmin},{Lmax}], n in [{nmin},{nmax}], lengths in [1,L-1]", "thr": str(THR),
           "cells": [], "hits": []}
    t0 = time.time()
    for L in range(Lmin, Lmax + 1):
        for n in range(nmin, nmax + 1):
            cnt = 0; nexact = 0; gmax = F(-1); arg = None
            for comb in combinations_with_replacement(range(L - 1, 0, -1), n):
                cnt += 1
                tot = sum(comb)
                if F(tot, L) - heur_lb(comb, L) <= THR:
                    continue
                c = Counter(comb); l = tuple(sorted(c, reverse=True)); b = tuple(c[v] for v in l)
                zi, _ = solve_ip(l, L, b)
                if F(tot, L) - zi <= THR:
                    continue
                nexact += 1
                z = solve_lp(l, L, b)[0]
                g = z - zi
                if g > gmax:
                    gmax, arg = g, (l, b)
                if g > THR:
                    res["hits"].append({"L": L, "l": l, "b": b, "zLP": str(z), "zIP": zi, "gap": str(g)})
            res["cells"].append({"L": L, "n": n, "instances": cnt, "exact_evaluated": nexact,
                                 "max_gap_among_exact_if_gt_thr": str(gmax) if gmax > THR else f"<= {THR}",
                                 "argmax": arg if gmax > THR else None})
            print(L, n, cnt, nexact, gmax if gmax > THR else f"<={THR}", arg if gmax > THR else "", f"{time.time()-t0:.0f}s", flush=True)
            json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
