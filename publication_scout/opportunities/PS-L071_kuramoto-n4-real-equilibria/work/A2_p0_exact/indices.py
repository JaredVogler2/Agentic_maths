#!/usr/bin/env python3
"""Float exploration (NOT a certificate): Morse indices of the real non-trivial points (circular and hyperbolic)
and of the 8 trivial equilibria, to look for an identity bounding N_c - N_h."""
import numpy as np, sys, collections, itertools
from sample import counts, frustr
P = np.polynomial.polynomial
E = (12,13,14,23,24,34)
def points(b):
    b12,b13,b14,b23,b24,b34 = b
    A,B,C = 1/(b12*b34), 1/(b13*b24), 1/(b14*b23)
    bb = dict(zip(E,b))
    U_roots = []
    import functools
    al = np.array([0, -(B-C),0]); ga = np.array([A-C, A-B,0]); be = P.polymul([0,1], ga[:2])
    f = {12: al, 13: be, 23: ga, 14: -(al+be), 24: al-ga, 34: be+ga}
    p = {e: f[e]/bb[e] for e in f}
    mul = lambda *xs: functools.reduce(P.polymul, xs)
    U = P.polysub(P.polyadd(mul(p[12],p[13],p[23]), mul(p[13],p[14],p[34])), P.polyadd(mul(p[12],p[14],p[24]), mul(p[23],p[24],p[34])))
    r = P.polyroots(U); sc = np.max(np.abs(r))+1
    out = []
    for x in r[np.abs(r.imag) < 1e-7*sc].real:
        q = {e: P.polyval(x, p[e]) for e in p}
        n = [np.array([1,0.]), np.array([0,q[12]]), np.array([-q[23]/q[12], q[13]]), np.array([-q[24]/q[12], q[14]])]
        Mx = np.array([[v[0]**2, 2*v[0]*v[1], v[1]**2] for v in n[:3]])
        s = np.linalg.solve(Mx, np.ones(3)); S = np.array([[s[0],s[1]],[s[1],s[2]]])
        N = np.array(n); G = N@S@N.T
        Bm = np.zeros((4,4))
        for e,v in bb.items(): i,k = e//10-1, e%10-1; Bm[i,k]=Bm[k,i]=v
        lam = (Bm*G).sum(1)
        Hs = np.diag(lam) - Bm*G
        ind = int((np.linalg.eigvalsh(Hs[:3,:3]) < 0).sum())
        # kernel check: (B - Lam) G = 0
        res = np.abs((Bm-np.diag(lam))@G).max()/ (np.abs(Bm).max()*np.abs(G).max())
        out.append(('c' if np.linalg.det(S) > 0 else 'h', ind, res))
    triv = []
    for eps in itertools.product([1,-1], repeat=3):
        e4 = np.array(list(eps)+[1])
        Bm = np.zeros((4,4))
        for e,v in bb.items(): i,k = e//10-1, e%10-1; Bm[i,k]=Bm[k,i]=v
        G = np.outer(e4,e4); lam = (Bm*G).sum(1); Hs = np.diag(lam)-Bm*G
        triv.append(int((np.linalg.eigvalsh(Hs[:3,:3]) < 0).sum()))
    return out, triv
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2])
    tally = collections.Counter(); maxres = 0
    for _ in range(n):
        b = rng.standard_normal(6)
        pts, triv = points(b)
        maxres = max([maxres]+[r for _,_,r in pts])
        c = sorted(i for t,i,_ in pts if t=='c'); h = sorted(i for t,i,_ in pts if t=='h')
        tally[(frustr(b), tuple(sorted(triv)), tuple(c), tuple(h))] += 1
    for k in sorted(tally): print(k, tally[k])
    print('max kernel residual', maxres); print('objects checked:', n)
