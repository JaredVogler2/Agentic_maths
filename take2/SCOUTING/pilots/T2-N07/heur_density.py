#!/usr/bin/env python3
"""Heath-Brown-type heuristic for the number of integer solutions N(B) ~ S * c_inf * log B in the box
max(|x|,|y|,|z|) <= B (ordered solutions), for E1/E3/E5 (yz(y+z) = f(x)) and E2.
S = prod_p sigma_p (sigma_p = lim #{F=0 mod p^k}/p^(2k)); c_inf = Leray density of the cubic cone per unit of log B.
This is a HEURISTIC (as used for x^3+y^3+z^3=k by Heath-Brown and Booker-Sutherland); it ignores Brauer-Manin effects."""
import numpy as np, math, sys
from scipy.integrate import quad
from sympy import primerange

EQ = {'E1': (1, 1, 3, -1), 'E3': (3, 1, 1, -1), 'E5': (6, 1, 0, 1)}

def count_mod_yz(coef, m):
    """#{(x,y,z) mod m : yz(y+z) = f(x)} via histogram of g(y,z)."""
    c3, c2, c1, c0 = coef
    y = np.arange(m, dtype=np.int64)
    Y, Z = np.meshgrid(y, y, indexing='ij')
    g = (Y * Y % m * Z + Y * (Z * Z % m)) % m
    hist = np.bincount(g.ravel(), minlength=m)
    x = np.arange(m, dtype=np.int64)
    fx = (((c3 * x + c2) % m * x + c1) % m * x + c0) % m
    return int(hist[fx].sum())

def count_mod_e2(m):
    """#{(x,y,z) mod m : 2x^3+3xy^2+z^3+z^2+1 = 0}."""
    z = np.arange(m, dtype=np.int64)
    hz = np.bincount(((z * z % m) * z + z * z + 1) % m, minlength=m)
    X, Y = np.meshgrid(z, z, indexing='ij')
    a = (2 * (X * X % m) * X + 3 * X * (Y * Y % m)) % m
    return int(hz[(-a) % m].sum())

def sigma(counter, p, kmax):
    vals = []
    for k in range(1, kmax + 1):
        m = p ** k
        vals.append(counter(m) / m ** 2)
    return vals

def singular_series(counter, P, bad):
    S = 1.0; detail = {}
    for p in primerange(2, P):
        if p in bad:
            v = sigma(counter, p, bad[p]); detail[p] = v; S *= v[-1]
        else:
            S *= counter(p) / p ** 2
    return S, detail

def c_inf_yz(c3):
    f = lambda t: abs(math.cos(t) * math.sin(t) * (math.cos(t) + math.sin(t))) ** (-2 / 3)
    pts = [0, math.pi / 2, 3 * math.pi / 4, math.pi, 3 * math.pi / 2, 7 * math.pi / 4, 2 * math.pi]
    K = sum(quad(f, a, b, limit=200)[0] for a, b in zip(pts, pts[1:]))
    return K / (3 * c3 ** (1 / 3)), K

def c_inf_e2():
    f = lambda t: abs(math.cos(t) * (2 * math.cos(t) ** 2 + 3 * math.sin(t) ** 2)) ** (-2 / 3) / 3
    pts = [0, math.pi / 2, 3 * math.pi / 2, 2 * math.pi]
    return sum(quad(f, a, b, limit=200)[0] for a, b in zip(pts, pts[1:]))

if __name__ == '__main__':
    P = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    bad = {2: 7, 3: 5, 5: 3, 7: 3}
    for name, coef in EQ.items():
        cnt = lambda m, coef=coef: count_mod_yz(coef, m)
        S, det = singular_series(cnt, P, bad)
        ci, K = c_inf_yz(coef[0])
        print(f'{name}: sigma_p(k=1..) at bad p: ' + '; '.join(f'p={p}: ' + ', '.join(f'{v:.4f}' for v in vs) for p, vs in det.items()))
        print(f'{name}: S(p<{P}) = {S:.4f}; c_inf = {ci:.4f} (K={K:.4f}); rate S*c_inf = {S*ci:.4f} ordered sols per unit log B;'
              f' predicted ordered solutions with max<=4.5e8: {S*ci*math.log(4.5e8):.2f}, <=1e6: {S*ci*math.log(1e6):.2f}')
    S, det = singular_series(count_mod_e2, P, bad)
    ci = c_inf_e2()
    print('E2: sigma_p at bad p: ' + '; '.join(f'p={p}: ' + ', '.join(f'{v:.4f}' for v in vs) for p, vs in det.items()))
    print(f'E2: S(p<{P}) = {S:.4f}; c_inf = {ci:.4f}; rate = {S*ci:.4f} per unit log B (solutions counted with y and -y);'
          f' predicted with max<=3e5: {S*ci*math.log(3e5):.2f}')
