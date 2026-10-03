#!/usr/bin/env python3
"""Red team L041-proof (v8tfe7): independent check of the helix theorem, written from the textual rule only.
(1) rebuild S_k from the rule, compare with findings/F06 instance files (k=1..9);
(2) enumerate ALL stable matchings by backtracking with blocking-pair pruning (no rotation theory);
(3) count ideals of H(2k^2;k,k+1) by independent brute recursion; build M_I by applying swaps; compare sets;
(4) rotation poset via Birkhoff: join-irreducibles of the man-dominance lattice, ordered by dominance,
    compared with H (relation t-k, t-k-1 transitive closure)."""
import sys, os, itertools, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
F06 = os.path.join(HERE, "..", "..", "findings", "F06_helix-family-odd-orders")

def build(k):
    n = 2*k+1; R = 2*k*k
    init = [(i, i) for i in range(n)]; p = 0
    T0, T1 = {}, {}; swaps = []
    mseq = [[i] for i in range(n)]; wseq = [[i] for i in range(n)]
    for t in range(R):
        if t-k >= 0: X = T0[t-k]
        else: X = init[p]; p += 1
        if t-k-1 >= 0: Y = T1[t-k-1]
        else: Y = init[p]; p += 1
        (a, w), (b, w2) = X, Y
        T0[t] = (a, w2); T1[t] = (b, w)
        swaps.append((X, Y))
        mseq[a].append(w2); wseq[w2].append(a); mseq[b].append(w); wseq[w].append(b)
    assert p == n
    for s in mseq + wseq: assert len(set(s)) == len(s), "repeat couple"
    MP = [s + [x for x in range(n) if x not in s] for s in mseq]
    WP = [s[::-1] + [x for x in range(n) if x not in s] for s in wseq]
    return MP, WP, swaps

def read_inst(fn):
    L = [l.split() for l in open(fn) if l.strip() and not l.startswith('#')]
    n = int(L[0][0]); rows = [[int(x)-1 for x in r] for r in L[1:1+2*n]]
    return rows[:n], rows[n:]

def stable_all(MP, WP):
    n = len(MP)
    mr = [[0]*n for _ in range(n)]; wr = [[0]*n for _ in range(n)]
    for m in range(n):
        for i, w in enumerate(MP[m]): mr[m][w] = i
    for w in range(n):
        for i, m in enumerate(WP[w]): wr[w][m] = i
    out = []; wm = [-1]*n; mw = [-1]*n
    def rec(m):
        if m == n: out.append(tuple(mw)); return
        for w in range(n):
            if wm[w] != -1: continue
            ok = True
            for m2 in range(m):
                w2 = mw[m2]
                if (mr[m][w2] < mr[m][w] and wr[w2][m] < wr[w2][m2]) or (mr[m2][w] < mr[m2][w2] and wr[w][m2] < wr[w][m]):
                    ok = False; break
            if ok:
                wm[w] = m; mw[m] = w; rec(m+1); wm[w] = -1; mw[m] = -1
    rec(0)
    return out, mr

def ideals(k, R):
    res = []
    def rec(t, I):
        if t == R: res.append(frozenset(I)); return
        rec(t+1, I)
        if (t-k < 0 or t-k in I) and (t-k-1 < 0 or t-k-1 in I):
            I.add(t); rec(t+1, I); I.discard(t)
    rec(0, set()); return res

def M_of(I, n, swaps):
    M = {i: i for i in range(n)}
    for t in sorted(I):  # increasing order is a linear extension
        (a, w), (b, w2) = swaps[t]
        assert M[a] == w and M[b] == w2, "swap input not present"
        M[a] = w2; M[b] = w
    return tuple(M[m] for m in range(n))

def H_less(k, R):
    less = [set() for _ in range(R)]
    for t in range(R):
        for d in (k, k+1):
            if t-d >= 0: less[t] |= {t-d} | less[t-d]
    return less

def main(kmax):
    tot_match = tot_ideal = tot_ji = 0
    for k in range(1, 10):
        MP, WP, _ = build(k); fn = os.path.join(F06, f"instance_helix_n{2*k+1}.txt")
        if os.path.exists(fn):
            same = read_inst(fn) == (MP, WP)
            print(f"k={k}: rebuilt instance == {os.path.basename(fn)}: {same}"); assert same
    for k in range(1, kmax+1):
        t0 = time.time(); n = 2*k+1; R = 2*k*k
        MP, WP, swaps = build(k)
        S, mr = stable_all(MP, WP)
        Ids = ideals(k, R)
        MI = {}
        for I in Ids: MI[M_of(I, n, swaps)] = I
        assert len(MI) == len(Ids), "I->M_I not injective"
        eq = set(S) == set(MI)
        # Birkhoff: lattice order, man-dominance. A <= B iff every man weakly prefers A.
        Sl = list(S); N = len(Sl)
        rk = np.array([[mr[m][M[m]] for m in range(n)] for M in Sl], dtype=np.int16)
        leq = np.zeros((N, N), dtype=bool)
        for i0 in range(0, N, 512):
            leq[i0:i0+512] = (rk[i0:i0+512, None, :] <= rk[None, :, :]).all(axis=2)
        # lower covers: y < x with no z strictly between
        lt = leq & ~np.eye(N, dtype=bool)
        ltf = lt.astype(np.float32)
        two = (ltf @ ltf) > 0          # y < z < x for some z
        cov = lt & ~two                # cov[y, x]: x covers y
        ji = [int(x) for x in np.nonzero(cov.sum(axis=0) == 1)[0]]
        # label join-irreducible x by its ideal; must be principal ideal of some u
        less = H_less(k, R); lab = {}
        for x in ji:
            I = MI[Sl[x]]; mx = max(I)
            assert I == frozenset(less[mx] | {mx}), "join-irreducible not principal"
            lab[x] = mx
        assert sorted(lab.values()) == list(range(R)), "join-irreducibles != R rotations"
        poset_ok = all((leq[x, y] and x != y) == (lab[x] in less[lab[y]]) for x in ji for y in ji)
        print(f"k={k} n={n} R={R}: stable(backtrack)={N} ideals(H)={len(Ids)} set-equal={eq} "
              f"join-irreducibles={len(ji)} poset==H: {poset_ok} ({time.time()-t0:.1f}s)", flush=True)
        assert eq and poset_ok
        tot_match += N; tot_ideal += len(Ids); tot_ji += len(ji)
    print(f"ALL PASS k=1..{kmax}: checked {tot_match} stable matchings, {tot_ideal} ideals, {tot_ji} join-irreducibles/rotations, all join-irreducible order pairs compared with H")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
