"""Certified optimum + dome test, in arb ball arithmetic (python-flint).

For one instance (n, wW, wI, wO, T) and a float starting point:
 1. active set A = {i : x_i == 0 at the float optimum (x_i < 1e-7 and dF/dx_i > 0)}; free set = the rest;
 2. Newton refinement of the free gaps at 200-bit precision (exact gradient/Hessian via hyper-dual numbers);
 3. Krawczyk test on a box B = x_hat +/- r (free coordinates):  K(B) subset of int(B) proves that grad_free F has
    exactly one zero in B;
 4. KKT for the active coordinates: dF/dx_i > 0 on B (ball enclosure), i in A;
 5. convexity of F (pathwise Lindley argument, deep_dive.md Sec. 2) => that KKT point is the unique global minimiser
    over x >= 0 (unique: the minimiser set is convex and its intersection with B is a single point);
 6. dome test on the enclosures: certified DOME iff for every i < j, d_i >= 0 or d_j <= 0 is certified
    (d_i = x_{i+1} - x_i; d_i = 0 exactly when both gaps are active); certified VALLEY iff some i < j has
    d_i < 0 and d_j > 0 certified; otherwise UNDECIDED.
"""
import sys, os, json
import flint
from flint import arb, arb_mat
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'A1_poisson_chain'))
from chain import objective

flint.ctx.prec = 240


class HD:
    """Hyper-dual number a + b e1 + c e2 + d e1e2 (e1^2 = e2^2 = 0) over arb."""
    __slots__ = ('a', 'b', 'c', 'd')

    def __init__(self, a, b=0, c=0, d=0):
        self.a, self.b, self.c, self.d = arb(a), arb(b), arb(c), arb(d)

    def _w(self, o):
        return o if isinstance(o, HD) else HD(o)

    def __add__(self, o):
        o = self._w(o); return HD(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)
    __radd__ = __add__

    def __sub__(self, o):
        o = self._w(o); return HD(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __rsub__(self, o):
        return self._w(o) - self

    def __neg__(self):
        return HD(-self.a, -self.b, -self.c, -self.d)

    def __mul__(self, o):
        if not isinstance(o, HD):
            o = arb(o); return HD(self.a * o, self.b * o, self.c * o, self.d * o)
        return HD(self.a * o.a, self.a * o.b + self.b * o.a, self.a * o.c + self.c * o.a,
                  self.a * o.d + self.b * o.c + self.c * o.b + self.d * o.a)
    __rmul__ = __mul__

    def __truediv__(self, k):
        assert not isinstance(k, HD)
        k = arb(k); return HD(self.a / k, self.b / k, self.c / k, self.d / k)


def hd_exp(z):
    e = z.a.exp()
    return HD(e, e * z.b, e * z.c, e * (z.d + z.b * z.c))


def F_arb(x, inst):
    n, wW, wI, wO, T = inst
    return objective(list(x), n, arb(wW), arb(wI), arb(wO) if wO else 0, arb(T) if T is not None else None,
                     exp=lambda z: z.exp(), one=arb(1))


def grad_hess(x, inst, free, need_hess=True):
    """x: list of arb (balls allowed). Returns gradient (all coords) and Hessian on free coords."""
    n, wW, wI, wO, T = inst
    d = len(x)
    f = lambda xs: objective(xs, n, arb(wW), arb(wI), arb(wO) if wO else 0, arb(T) if T is not None else None,
                             exp=hd_exp, one=HD(1))
    g = []
    for i in range(d):
        xs = [HD(x[k], 1 if k == i else 0, 0, 0) for k in range(d)]
        g.append(f(xs).b)
    H = None
    if need_hess:
        m = len(free)
        H = [[None] * m for _ in range(m)]
        for a in range(m):
            for b in range(a, m):
                i, j = free[a], free[b]
                xs = [HD(x[k], 1 if k == i else 0, 1 if k == j else 0, 0) for k in range(d)]
                v = f(xs).d
                H[a][b] = H[b][a] = v
    return g, H


def certify(inst, x0, r_exp=-40, newton_steps=8):
    n = inst[0]
    d = n - 1
    xf = [float(v) for v in x0]
    # active set from a float gradient
    g0, _ = grad_hess([arb(v) for v in xf], inst, [], need_hess=False)
    active = [i for i in range(d) if xf[i] < 1e-7 and g0[i] > 0]
    free = [i for i in range(d) if i not in active]
    x = [arb(0) if i in active else arb(xf[i]) for i in range(d)]
    # Newton on free coordinates (midpoint arithmetic)
    for it in range(newton_steps):
        g, H = grad_hess(x, inst, free)
        if not free:
            break
        Hm = arb_mat([[H[a][b].mid() for b in range(len(free))] for a in range(len(free))])
        gm = arb_mat([[g[i].mid()] for i in free])
        step = Hm.solve(gm)
        for a, i in enumerate(free):
            x[i] = (x[i] - step[a, 0]).mid()
        res = max(abs(float(g[i].mid())) for i in free)
        if res < 1e-60:
            break
    # Krawczyk on the free block
    r = arb(10) ** r_exp
    box = list(x)
    for i in free:
        box[i] = x[i] + arb(0, r)                 # ball mid x_i, radius r
    ok_kraw = True
    if free:
        gmid, Hmid = grad_hess(x, inst, free)
        m = len(free)
        Hm = arb_mat([[Hmid[a][b].mid() for b in range(m)] for a in range(m)])
        Y = Hm.inv()
        Y = arb_mat([[Y[a, b].mid() for b in range(m)] for a in range(m)])   # exact midpoint matrix
        _, HB = grad_hess(box, inst, free)
        HBm = arb_mat(HB)
        gx = arb_mat([[gmid[i]] for i in free])
        dev = arb_mat([[box[i] - x[i]] for i in free])
        I = arb_mat([[1 if a == b else 0 for b in range(m)] for a in range(m)])
        K = arb_mat([[x[i]] for i in free]) - Y * gx + (I - Y * HBm) * dev
        for a, i in enumerate(free):
            lo_ok = (K[a, 0] - (x[i] - r)) > 0
            hi_ok = ((x[i] + r) - K[a, 0]) > 0
            if not (lo_ok and hi_ok):
                ok_kraw = False
    # KKT on active coordinates over the box
    gB, _ = grad_hess(box, inst, free, need_hess=False)
    ok_active = all(gB[i] > 0 for i in active)
    nonneg = all(box[i] > 0 for i in free)
    # V2: the sign of T - t_n must be constant on the box (the overtime formula has a branch at t_n = T)
    ok_T = True
    if inst[3]:
        tn = sum(box, arb(0))
        dT = arb(inst[4]) - tn
        ok_T = bool(dT > 0 or dT < 0)      # session end not inside the box: the overtime branch is fixed
    # dome test
    diffs = []
    for i in range(d - 1):
        if i in active and (i + 1) in active:
            diffs.append(('zero', arb(0)))
        else:
            diffs.append(('ball', box[i + 1] - box[i]))
    def nonneg_c(t):
        return t[0] == 'zero' or t[1] > 0
    def nonpos_c(t):
        return t[0] == 'zero' or t[1] < 0
    def neg_c(t):
        return t[0] == 'ball' and t[1] < 0
    def pos_c(t):
        return t[0] == 'ball' and t[1] > 0
    pairs = 0
    dome = True
    valley = None
    for i in range(len(diffs)):
        for j in range(i + 1, len(diffs)):
            pairs += 1
            if not (nonneg_c(diffs[i]) or nonpos_c(diffs[j])):
                dome = False
            if neg_c(diffs[i]) and pos_c(diffs[j]) and valley is None:
                valley = (i, j)
    certified = ok_kraw and ok_active and nonneg and ok_T
    if not certified:
        verdict = 'NOT_CERTIFIED'
    elif valley is not None:
        verdict = 'VALLEY'
    elif dome:
        verdict = 'DOME'
    else:
        verdict = 'UNDECIDED'
    mind = min([abs(float(t[1].mid())) for t in diffs if t[0] == 'ball'] or [float('inf')])
    return dict(n=n, wW=inst[1], wI=inst[2], wO=inst[3], T=inst[4], active=[i + 1 for i in active],
                x=[x[i].mid().str(30, radius=False) for i in range(d)], radius=float(r),
                krawczyk=ok_kraw, kkt_active=ok_active, t_n_lt_T=ok_T, pairs_checked=pairs,
                min_abs_diff=mind, verdict=verdict, valley=valley,
                F=F_arb([x[i] for i in range(d)], inst).mid().str(30, radius=False))


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('sweep')          # jsonl from A2
    ap.add_argument('out')
    a = ap.parse_args()
    done = set()
    if os.path.exists(a.out):
        for line in open(a.out):
            q = json.loads(line); done.add((q['n'], q['wW'], q['wI'], q['wO'], q['T']))
    rows = [json.loads(l) for l in open(a.sweep)]
    rows.sort(key=lambda q: (q['n'], q['wW'], q['wI'], q['wO'], q['T'] or 0))
    with open(a.out, 'a') as fh:
        for q in rows:
            key = (q['n'], q['wW'], q['wI'], q['wO'], q['T'])
            if key in done:
                continue
            res = certify(key, q['x'])
            fh.write(json.dumps(res) + '\n'); fh.flush()
            print(res['n'], res['wI'], res['wO'], res['T'], res['verdict'], res['krawczyk'], res['active'], '%.2e' % res['min_abs_diff'], flush=True)
