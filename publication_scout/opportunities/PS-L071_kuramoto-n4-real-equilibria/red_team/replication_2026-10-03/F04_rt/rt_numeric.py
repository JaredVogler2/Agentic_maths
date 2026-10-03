#!/usr/bin/env python3
"""Method 3 (independent of polynomial algebra): angle-space multistart Newton (real and complex
angles), then mpmath interval Krawczyk certification of each real root (unique root in a box), and
pairwise disjointness of the boxes on the torus. Reference node 4 (th4 = 0).
Usage: rt_numeric.py params.json [nstarts]"""
import sys, json
import numpy as np
from fractions import Fraction as Fr
import mpmath
from mpmath import iv

def load(path):
    d = json.load(open(path))
    B = np.zeros((4, 4)); BF = {}
    for k, v in d['b'].items():
        i, j = int(k[0]) - 1, int(k[1]) - 1
        B[i, j] = B[j, i] = float(Fr(v)); BF[(i, j)] = BF[(j, i)] = Fr(v)
    P = [Fr(p) for p in d['P']]
    return B, BF, P

def F(th, B, P):  # th: 3 angles (real or complex), node 4 angle 0
    t = np.concatenate([th, [0]])
    return np.array([sum(B[i, k] * np.sin(t[i] - t[k]) for k in range(4) if k != i) - P[i] for i in range(3)])

def J(th, B):
    t = np.concatenate([th, [0]])
    M = np.zeros((3, 3), dtype=complex if np.iscomplexobj(th) else float)
    for i in range(3):
        for k in range(4):
            if k == i: continue
            c = B[i, k] * np.cos(t[i] - t[k])
            M[i, i] += c
            if k < 3: M[i, k] -= c
    return M

def newton(th, B, P, it=60):
    for _ in range(it):
        f = F(th, B, P)
        try: d = np.linalg.solve(J(th, B), f)
        except np.linalg.LinAlgError: return None
        th = th - d
        if np.max(np.abs(d)) < 1e-14: return th
        if np.max(np.abs(th)) > 50: return None
    return th if np.max(np.abs(F(th, B, P))) < 1e-10 else None

def wrap(x):  # real parts into (-pi, pi]
    r = np.real(x); r = (r + np.pi) % (2 * np.pi) - np.pi
    return r + 1j * np.imag(x) if np.iscomplexobj(x) else r

def dedupe(sols, tol=1e-7):
    out = []
    for s in sols:
        if not any(np.max(np.abs(np.exp(1j * s) - np.exp(1j * o))) < tol for o in out):
            out.append(s)
    return out

def krawczyk(th, BF, P, r=1e-8):
    mpmath.iv.dps = 40
    Bi = {k: iv.mpf([v.numerator, v.numerator]) / v.denominator for k, v in BF.items()}
    Pi = [iv.mpf(p.numerator) / p.denominator for p in P]
    c = [iv.mpf(mpmath.mpf(float(x))) for x in th]
    X = [iv.mpf([float(x) - r, float(x) + r]) for x in th]
    def f(t):
        t = list(t) + [iv.mpf(0)]
        return [sum(Bi[(i, k)] * iv.sin(t[i] - t[k]) for k in range(4) if k != i) - Pi[i] for i in range(3)]
    def jac(t):
        t = list(t) + [iv.mpf(0)]
        M = [[iv.mpf(0)] * 3 for _ in range(3)]
        for i in range(3):
            for k in range(4):
                if k == i: continue
                cc = Bi[(i, k)] * iv.cos(t[i] - t[k])
                M[i][i] += cc
                if k < 3: M[i][k] -= cc
        return M
    Bf = {k: float(v) for k, v in BF.items()}
    Bm = np.zeros((4, 4))
    for (i, k), v in Bf.items(): Bm[i, k] = v
    Y = np.linalg.inv(J(np.array([float(x) for x in th]), Bm))
    fc = f(c); JX = jac(X)
    K = []
    for i in range(3):
        s = c[i] - sum(iv.mpf(Y[i, j]) * fc[j] for j in range(3))
        for j in range(3):
            m = (iv.mpf(1) if i == j else iv.mpf(0)) - sum(iv.mpf(Y[i, l]) * JX[l][j] for l in range(3))
            s += m * (X[j] - c[j])
        K.append(s)
    ok = all(K[i].a > X[i].a and K[i].b < X[i].b for i in range(3))
    return ok

def main(path, n=3000, seed=12345):
    B, BF, P = load(path)
    Pf = np.array([float(p) for p in P])
    rng = np.random.default_rng(seed)
    real, cplx = [], []
    for _ in range(n):
        s = newton(rng.uniform(-np.pi, np.pi, 3), B, Pf)
        if s is not None: real.append(wrap(s))
        z = rng.uniform(-np.pi, np.pi, 3) + 1j * rng.normal(0, 1.0, 3)
        s = newton(z, B, Pf)
        if s is not None:
            (real if np.max(np.abs(np.imag(s))) < 1e-9 else cplx).append(wrap(np.real(s)) if np.max(np.abs(np.imag(s))) < 1e-9 else wrap(s))
    R = dedupe(real); C = dedupe(cplx)
    cert = [krawczyk(s, BF, P) for s in R]
    # pairwise box disjointness (boxes have radius 1e-8, centres are > tol apart)
    mind = min((np.max(np.abs(np.angle(np.exp(1j * (a - b))))) for a in R for b in R if a is not b), default=np.inf)
    out = {'params': path, 'n_real_found': len(R), 'n_real_krawczyk_certified': sum(cert),
           'n_nonreal_found': len(C), 'total_found': len(R) + len(C), 'min_sep_real': float(mind),
           'min_abs_imag_nonreal': float(min((np.max(np.abs(np.imag(c))) for c in C), default=np.nan)),
           'starts': 2 * n}
    print(json.dumps(out))
    return out, R, C

if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3000)
