#!/usr/bin/env python3
"""Red team (PS-L074, 2026-10-04): pure-Python exact (fractions.Fraction) re-check of selected leaves of a certificate.
Replays the preorder bisection stream with integer endpoints (scale 2^-56) and, for every leaf whose byte position is
in the 'tight' file (from `rt check`), plus a random sample (rate p, seed), evaluates the SPEC bound exactly:
W(s) = (1 - 2 s^3)/s^6 at the minimising endpoint, all sums exact, compared with T exactly. Also re-tests 254 leaves.
usage: exact_sample.py N D T L1 L2 cert tightfile p seed
"""
import sys, random
from fractions import Fraction as F

SC = 56
def main():
    N, D = int(sys.argv[1]), int(sys.argv[2])
    T, L1, L2 = F(sys.argv[3]), F(sys.argv[4]), F(sys.argv[5])
    data = open(sys.argv[6], 'rb').read()
    tight = set()
    for line in open(sys.argv[7]):
        tight.add(int(line.split()[0]))
    p = float(sys.argv[8]); rng = random.Random(int(sys.argv[9]))
    NV = 3 * N - 6
    lo = [-(D << SC)] * NV; hi = [D << SC] * NV
    lo[0] = 0; lo[2] = 0; lo[5] = 0
    stack = [(lo, hi)]; pos = 0; checked = {254: 0, 255: 0}; bad = 0; minmarg = None; tight_seen = 0
    one = F(1)
    while stack:
        c = data[pos]; pos += 1
        lo, hi = stack.pop()
        if c < NV:
            mid = (lo[c] + hi[c]) // 2
            assert (lo[c] + hi[c]) % 2 == 0
            l2 = list(lo); l2[c] = mid; h1 = list(hi); h1[c] = mid
            stack.append((l2, hi)); stack.append((lo, h1))
            continue
        assert c in (254, 255), c
        if not ((pos - 1) in tight or rng.random() < p):
            continue
        if (pos - 1) in tight: tight_seen += 1
        sc = F(1, 1 << SC)
        def at(a):
            z = (F(0), F(0))
            if a == 0: return [z, z, z]
            if a == 1: return [(lo[0] * sc, hi[0] * sc), z, z]
            if a == 2: return [(lo[1] * sc, hi[1] * sc), (lo[2] * sc, hi[2] * sc), z]
            v = 3 * (a - 2); return [(lo[v + k] * sc, hi[v + k] * sc) for k in range(3)]
        A = [at(a) for a in range(N)]
        def rng2(i, j):
            if (i, j) == (0, 1): return (A[1][0][0] ** 2, A[1][0][1] ** 2)
            L = Hh = F(0)
            for k in range(3):
                (al, ah), (bl, bh) = A[i][k], A[j][k]
                # exact min/max of (u - v)^2 over u in [al,ah], v in [bl,bh] via the difference interval
                dl, dh = al - bh, ah - bl
                L += F(0) if dl <= 0 <= dh else min(dl * dl, dh * dh)
                Hh += max(dl * dl, dh * dh)
            return (L, Hh)
        S = {(i, j): rng2(i, j) for i in range(N) for j in range(i + 1, N)}
        a2 = A[1][0][0] ** 2
        if c == 254:
            ok = any((i, j) != (0, 1) and S[(i, j)][1] < a2 for (i, j) in S) or any(S[k][0] > D * D for k in S) \
                 or any(S[(0, 2)][0] > S[(0, k)][1] for k in range(3, N)) \
                 or any(A[k][0][0] > A[k + 1][0][1] for k in range(3, N - 1))
            checked[254] += 1
        else:
            m = {}
            for (i, j), (l, h) in S.items():
                if (i, j) != (0, 1): l = max(l, a2)
                if l <= one <= h: v = F(-1)
                else:
                    s = h if h < one else l
                    v = (1 - 2 * s ** 3) / s ** 6
                m[(i, j)] = m[(j, i)] = v
            cands = [sum(m[k] for k in S)]
            for i in range(N):
                cands.append(L1 + sum(m[(i, j)] for j in range(N) if j != i))
            for i in range(N):
                for j in range(i + 1, N):
                    cands.append(L2 + sum(m[(a, b)] for (a, b) in S if a in (i, j) or b in (i, j)))
            best = max(cands)
            ok = best >= T
            mg = best - T
            if minmarg is None or mg < minmarg: minmarg = mg
            checked[255] += 1
        if not ok:
            bad += 1; print('FAIL leaf at byte', pos - 1, 'kind', c)
    assert pos == len(data)
    print(f'exact_sample: replayed {pos} bytes; exactly checked {checked[255]} bound leaves ({tight_seen} from the tight list) '
          f'and {checked[254]} infeasible leaves; failures={bad}; min exact margin={float(minmarg) if minmarg is not None else None:.6e}')
    print('PASS' if bad == 0 else 'FAIL'); sys.exit(1 if bad else 0)

main()
