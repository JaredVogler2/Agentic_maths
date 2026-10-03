"""A3: the full-history method of A1 with EXACT convex hulls instead of boxes.

Reduction: the 00-coordinate of any belief never matters (an eta=1 edge kills state 00 at both ends; eta=0 children
are never processed and carry the prior), so every belief is a point (x, y) = (lo/11, up/11) in the positive
quadrant.  Messages along eta=1 edges are projective maps (convexity- and segment-preserving with positive
denominators), products of beliefs are coordinatewise products (hull(A*B) = hull(extA * extB)), and the final
domination constraints are affine in (x, y).  Hence the convex hull of the reachable beliefs can be propagated
exactly as polygons.

Modes: float iteration from the prior (inner approximations by tree depth) to locate the critical p, and an exact
rational certificate: an outer polygon family P (inner fixed point scaled outward) with step(P) inside P,
checked by exact point-in-convex-polygon tests, then exact domination checks at all vertices.
"""
import sys
from fractions import Fraction as F
from itertools import product
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import eta, prior, upsets, prod_prob

ST = ['10', '01', '11']           # coordinates: x = g(10)/g(11), y = g(01)/g(11)
SLOTS = ['M1', 'M2', 'm1', 'm2']
TYPE = {'M1': 'M', 'M2': 'M', 'm1': 'm', 'm2': 'm'}
UPS3 = upsets(3)
UPS4 = upsets(4)


def opp(t):
    return 'm' if t == 'M' else 'M'


def fac(alpha, beta, st, obs):
    e = eta(alpha, beta) if st == 'M' else eta(beta, alpha)
    return 1 if e == obs else 0


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull(pts, tol=0):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    lower, upper = [], []
    for pt in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], pt) <= tol:
            lower.pop()
        lower.append(pt)
    for pt in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], pt) <= tol:
            upper.pop()
        upper.append(pt)
    return lower[:-1] + upper[:-1]


def inside(poly, pt):
    """pt in closed convex polygon (CCW vertex list from hull)."""
    n = len(poly)
    if n == 1:
        return pt == poly[0]
    if n == 2:
        return cross(poly[0], poly[1], pt) == 0 and min(poly[0][0], poly[1][0]) <= pt[0] <= max(poly[0][0], poly[1][0])
    return all(cross(poly[i], poly[(i + 1) % n], pt) >= 0 for i in range(n))


class PolyModel:
    def __init__(self, p, tol=0):
        self.p = p
        self.tol = tol
        pr = prior(p)
        self.pr = pr
        self.prior_pt = (pr['10'] / pr['11'], pr['01'] / pr['11'])
        self.U = {'M': [self.prior_pt], 'm': [self.prior_pt]}
        self.D = {}
        self.DR = {}
        # eta=0 message from a fresh child in slot type t (child state ~ prior incl. 00)
        self.msg0 = {}
        for t in 'Mm':
            m = [sum(fac(a, b, t, 0) * pr[b] for b in ['00'] + ST) for a in ST]
            self.msg0[t] = (m[0] / m[2], m[1] / m[2])

    def msg1(self, pt, t):
        g = {'10': pt[0], '01': pt[1], '11': 1}
        m = [sum(fac(a, b, t, 1) * g[b] for b in ST) for a in ST]
        return (m[0] / m[2], m[1] / m[2])

    def H(self, pts):
        return hull(pts, self.tol)

    def child_opts(self, t):
        Ux = self.U[opp(t)]
        return self.H([(1, 1), self.msg0[t]] + [self.msg1(v, t) for v in Ux])

    def prodset(self, A, B):
        return self.H([(a[0] * b[0], a[1] * b[1]) for a in A for b in B])

    def others(self, slots):
        S = [(1, 1)]
        for s in slots:
            S = self.prodset(S, self.child_opts(TYPE[s]))
        return S

    def step(self, pure=False):
        U, D, DR = {}, {}, {}
        base = [self.prior_pt]
        for tp in 'Mm':
            psl = 'M1' if tp == 'M' else 'm1'
            img = self.prodset(base, self.others([s for s in SLOTS if s != psl]))
            U[tp] = img if pure else self.H(img + self.U[tp])
        for tp in 'Mm':
            psl = 'M1' if tp == 'M' else 'm1'
            par = []
            for t2 in 'Mm':
                par += self.D.get((t2, opp(tp)), [])
            par += self.DR.get(opp(tp), [])
            if not par:
                continue
            pm = self.H([self.msg1(v, TYPE[psl]) for v in par])
            for tt in 'Mm':
                tsl = [s for s in SLOTS if s != psl and TYPE[s] == tt][0]
                oth = [s for s in SLOTS if s not in (psl, tsl)]
                img = self.prodset(self.prodset(base, pm), self.others(oth))
                D[(tp, tt)] = img if pure else self.H(img + self.D.get((tp, tt), []))
        for tt in 'Mm':
            tsl = 'M1' if tt == 'M' else 'm1'
            img = self.prodset(base, self.others([s for s in SLOTS if s != tsl]))
            DR[tt] = img if pure else self.H(img + self.DR.get(tt, []))
        return U, D, DR

    def iterate(self, n):
        for _ in range(n):
            U, D, DR = self.step()
            self.U, self.D, self.DR = U, D, DR

    def parent_pts(self, tt):
        pts = []
        for t2 in 'Mm':
            pts += self.D.get((t2, tt), [])
        pts += self.DR.get(tt, [])
        return pts

    def check(self):
        """min slack of the domination constraints over all parent-belief vertices, both orientations, + root."""
        p = self.p
        pr = self.pr
        worst = None
        n = 0
        for ct in 'Mm':
            psl = 'M1' if opp(ct) == 'M' else 'm1'
            kids = [s for s in SLOTS if s != psl]
            for h in self.H(self.parent_pts(ct)):
                g = {'10': h[0], '01': h[1], '11': 1}
                w = {b: pr[b] * sum(fac(b, c, TYPE[psl], 1) * g[c] for c in ST) for b in ST}
                Z = sum(w.values())
                law = {}
                for b in ST:
                    probs = [sum(pr[a] * fac(b, a, TYPE[s], 1) for a in ['00'] + ST) for s in kids]
                    for x in product((0, 1), repeat=3):
                        law[x] = law.get(x, 0) + w[b] / Z * prod_prob([x], probs)
                for A in UPS3:
                    n += 1
                    s = sum(law[x] for x in A) - prod_prob(A, [1 - p] * 3)
                    if worst is None or s < worst:
                        worst = s
        # root: eps(0) ~ prior conditioned on != 00, 4 fresh children
        law = {}
        Z = sum(pr[b] for b in ST)
        for b in ST:
            probs = [sum(pr[a] * fac(b, a, TYPE[s], 1) for a in ['00'] + ST) for s in SLOTS]
            for x in product((0, 1), repeat=4):
                law[x] = law.get(x, 0) + pr[b] / Z * prod_prob([x], probs)
        for A in UPS4:
            n += 1
            s = sum(law[x] for x in A) - prod_prob(A, [1 - p] * 4)
            worst = min(worst, s)
        return worst, n


def crit_float(depth, lo=0.43, hi=0.4439170868, iters=30):
    for _ in range(iters):
        mid = (lo + hi) / 2
        m = PolyModel(mid, tol=1e-15)
        m.iterate(depth)
        if m.check()[0] >= 0:
            hi = mid
        else:
            lo = mid
    return hi


if __name__ == '__main__':
    import time
    for depth in [1, 2, 3, 4, 6, 8, 12, 16, 24]:
        t = time.time()
        m = PolyModel(0.4432, tol=1e-15)
        m.iterate(depth)
        sizes = {k: len(v) for k, v in m.D.items()}
        pc = crit_float(depth)
        print(f'depth {depth:2d}: D-polygon sizes {sizes}; inner critical p {pc:.10f} -> bound would be {1 - pc:.10f}'
              f'  ({time.time() - t:.1f}s)', flush=True)
