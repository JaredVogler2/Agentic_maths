#!/usr/bin/env python3
"""R3 step 2: compositions of explicit (n,2) maps, tested for (s,t) preservation.
Maps Magog -> Gog of the form  w o B  with w a word in the Gog self-bijections
    gamma = B o C   (C = Cheballah-Biane Gog -> Magog, src/p06/synth/r1/cb12.py; B = Bettinelli
                     Magog -> Gog, src/p06/synth/r2/f1.py),  gamma^-1,
    tau   = ASM transpose on the maximal completions of Gog(n,2) (src/p06/explore/asm_symmetry_check.py)
Word length <= LMAX; permutations are deduplicated.  Reports the best (s,t)-agreement.
Usage: python3 compose.py NMIN NMAX LMAX
"""
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit('/src/', 1)[0]
sys.path.insert(0, os.path.join(ROOT, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'src/p06/synth/r1'))
sys.path.insert(0, os.path.join(ROOT, 'src/p06/synth/r2'))
sys.path.insert(0, os.path.join(ROOT, 'src/p06/explore'))
sys.path.insert(0, HERE)
from p06 import gogmagog as gm  # noqa
import f1  # noqa
import cb12  # noqa
import common as C  # noqa

import importlib.util
spec = importlib.util.spec_from_file_location('asmsym', os.path.join(ROOT, 'src/p06/explore/asm_symmetry_check.py'))
# the module runs a check at import; re-implement the few helpers instead
def tri_to_asm(a, n):
    sets = [set(a[n - r]) for r in range(1, n + 1)]
    A = []
    prev = set()
    for r in range(n):
        A.append([(1 if j + 1 in sets[r] else 0) - (1 if j + 1 in prev else 0) for j in range(n)])
        prev = sets[r]
    return A


def asm_to_tri(A, n):
    rows = []
    s = [0] * n
    for r in range(n):
        s = [s[j] + A[r][j] for j in range(n)]
        rows.append(tuple(j + 1 for j in range(n) if s[j] == 1))
    return tuple(rows[n - i] for i in range(1, n + 1))


def maxcomp(d, n, k):
    return tuple(tuple(list(d[i - 1]) + [i + j - 1 for j in range(k + 1, n + 2 - i)]) for i in range(1, n + 1))


def transpose_gog(d, n, k=2):
    c = maxcomp(d, n, k)
    A = tri_to_asm(c, n)
    T = [list(r) for r in zip(*A)]
    t = asm_to_tri(T, n)
    return tuple(tuple(row[:min(k, len(row))]) for row in t)


def stG(d, n):
    return C.st('G', f1.gog_to_f1(d, n, 2))


def stM(c):
    return C.st('M', tuple(tuple(r) for r in c))


def main():
    nmin, nmax, lmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    for n in range(nmin, nmax + 1):
        G = [tuple(tuple(r) for r in d) for d in gm.iter_gog_trapezoids(n, 2)]
        M = [tuple(tuple(r) for r in c) for c in gm.iter_magog_trapezoids(n, 2)]
        gi = {d: i for i, d in enumerate(G)}
        Bm = np.array([gi[tuple(tuple(r) for r in f1.bett_magog_to_gog(n, 2, c))] for c in M])   # M index -> G index
        mi = {c: i for i, c in enumerate(M)}
        Cg = np.array([mi[tuple(tuple(r) for r in cb12.gog_to_magog(n, 2, d))] for d in G])      # G -> M
        tau = np.array([gi[transpose_gog(d, n)] for d in G])
        assert (tau[tau] == np.arange(len(G))).all()
        gamma = Bm[Cg]                     # G -> G : d -> B(C(d))
        ginv = np.argsort(gamma)
        gens = {'g': gamma, 'G': ginv, 't': tau}
        SG = np.array([stG(d, n) for d in G])
        SM = np.array([stM(c) for c in M])
        # words w (G -> G), map = w o B : M -> G
        seen = {}
        frontier = [('', np.arange(len(G)))]
        best = []
        for L in range(lmax + 1):
            new = []
            for w, P in frontier:
                key = P.tobytes()
                if key in seen:
                    continue
                seen[key] = w
                img = P[Bm]
                agree = int(((SG[img] == SM).all(axis=1)).sum())
                best.append((agree, w))
                for gname, g in gens.items():
                    new.append((w + gname, g[P]))
            frontier = new
        best.sort(reverse=True)
        print(f"n={n} |M|={len(M)} distinct maps tested={len(seen)}; best (s,t)-agreement: "
              f"{best[:5]}", flush=True)


if __name__ == "__main__":
    main()
