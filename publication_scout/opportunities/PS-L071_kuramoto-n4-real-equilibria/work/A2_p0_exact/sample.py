#!/usr/bin/env python3
"""Float screening (NOT a certificate) of the P=0 reduced problem: distribution of
(N_c admissible real pairs, N_h hyperbolic real pairs) over random signed couplings b ~ N(0,1)^6."""
import numpy as np, sys, collections
P = np.polynomial.polynomial
def counts(b):
    b12,b13,b14,b23,b24,b34 = b
    A,B,C = 1/(b12*b34), 1/(b13*b24), 1/(b14*b23)
    al = np.array([0, -(B-C)]); ga = np.array([A-C, A-B]); be = P.polymul([0,1], ga)
    al = np.pad(al,(0,1)); ga = np.pad(ga,(0,1))
    f = {12: al, 13: be, 23: ga, 14: -(al+be), 24: al-ga, 34: be+ga}
    bb = dict(zip((12,13,14,23,24,34), b))
    p = {e: f[e]/bb[e] for e in f}
    mul = lambda *xs: __import__('functools').reduce(P.polymul, xs)
    U = P.polysub(P.polyadd(mul(p[12],p[13],p[23]), mul(p[13],p[14],p[34])), P.polyadd(mul(p[12],p[14],p[24]), mul(p[23],p[24],p[34])))
    r = P.polyroots(U)
    sc = np.max(np.abs(r))+1
    real = r[np.abs(r.imag) < 1e-7*sc].real
    nc = nh = 0
    for x in real:
        a,b_,c = (P.polyval(x,p[12]), P.polyval(x,p[13]), P.polyval(x,p[23]))
        H = 2*a*a*b_*b_+2*a*a*c*c+2*b_*b_*c*c-a**4-b_**4-c**4
        if H > 0: nc += 1
        else: nh += 1
    return nc, nh
def frustr(b):
    b12,b13,b14,b23,b24,b34 = b
    tri = [b12*b13*b23, b12*b14*b24, b13*b14*b34, b23*b24*b34]
    return sum(t < 0 for t in tri)
if __name__ == '__main__':
    seed, n = int(sys.argv[1]), int(sys.argv[2])
    rng = np.random.default_rng(seed)
    tally = collections.Counter()
    for _ in range(n):
        b = rng.standard_normal(6)
        tally[(frustr(b),) + counts(b)] += 1
    for k in sorted(tally): print('neg_triangles=%d N_c=%d N_h=%d : %d' % (k + (tally[k],)))
    print('objects checked:', n)
