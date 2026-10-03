"""Red-team independent replicator for PS-L024 (written 2026-10-03 from ZC&C 2023 Sec. 3 / operator T only;
the discovery agent's solver/verifier code was NOT read).

Algorithm (deliberately different from the discovery pipeline):
  1. float: uniformised (relative) value iteration in numpy -> candidate policy;
  2. exact: policy evaluation in Python `fractions.Fraction` by hand-written sparse Gaussian elimination
     (no flint, no scipy), followed by exact policy improvement until no strict improvement exists
     (= exact policy iteration started from the VI policy);
  3. exact Delta(x) = D1(x) - D2(x) on the full interior; all strict monotonicity violations are listed.
Truncation rules: 'block' (box {0..L}^2, arrivals blocked at L, routed completion at x2=L lost) and
'tri' (triangle x1+x2 <= M, any arrival or routing that would leave it is lost) -- a different truncation.
Model (T operator, N=1, preemptive, abandonment of every customer present incl. in service):
  arrivals lam1, lam2; abandonments x1 b1, x2 b2; serve 1: mu1 -> (x1-1, x2+1) w.p. p, (x1-1, x2) w.p. 1-p;
  serve 2: mu2 -> (x1, x2-1); cost rate (h1+b1K1)x1 + (h2+b2K2)x2; serving an empty station = idling.
"""
import sys, json, time
from fractions import Fraction as F
import numpy as np

def par_of(d):
    return {k: F(v) for k, v in d.items()}

class Model:
    def __init__(self, par, rule, L):
        self.P = par; self.rule = rule; self.L = L
        if rule == 'block':
            self.S = [(i, j) for i in range(L + 1) for j in range(L + 1)]
        else:
            self.S = [(i, j) for i in range(L + 1) for j in range(L + 1 - i)]
        self.idx = {s: k for k, s in enumerate(self.S)}
    def inside(self, s):
        return s in self.idx
    def trans(self, s, a):
        """list of (rate, target) for action a in {1,2}; targets outside the region are dropped (lost)."""
        P = self.P; i, j = s; out = []
        def add(r, t):
            if r != 0 and self.inside(t):
                out.append((r, t))
        add(P['lam1'], (i + 1, j)); add(P['lam2'], (i, j + 1))
        add(i * P['b1'], (i - 1, j)); add(j * P['b2'], (i, j - 1))
        if a == 1 and i >= 1:
            p = P['p']
            if p != 0: add(P['mu1'] * p, (i - 1, j + 1))   # lost if (i-1,j+1) outside (block: j=L)
            if p != 1: add(P['mu1'] * (1 - p), (i - 1, j))
        if a == 2 and j >= 1:
            add(P['mu2'], (i, j - 1))
        return out
    def cost(self, s):
        P = self.P
        return (P['h1'] + P['b1'] * P['K1']) * s[0] + (P['h2'] + P['b2'] * P['K2']) * s[1]

def float_vi(m, alpha, iters=200000, tol=1e-11):
    n = len(m.S)
    Tm = {}
    for a in (1, 2):
        rows = []; cols = []; vals = []
        for k, s in enumerate(m.S):
            for r, t in m.trans(s, a):
                rows.append(k); cols.append(m.idx[t]); vals.append(float(r))
        M = np.zeros((n, n)); np.add.at(M, (rows, cols), vals)
        Tm[a] = M
    out = {a: Tm[a].sum(1) for a in (1, 2)}
    U = max(out[1].max(), out[2].max()) * 1.05
    c = np.array([float(m.cost(s)) for s in m.S])
    v = np.zeros(n)
    al = float(alpha) if alpha else 0.0
    for it in range(iters):
        q = [ (c + Tm[a] @ v + (U - out[a]) * v) / (U + al) for a in (1, 2)]
        nv = np.minimum(q[0], q[1])
        if not alpha:
            nv = nv - nv[0]
        d = np.abs(nv - v).max(); v = nv
        if d < tol: break
    q = [c + Tm[a] @ v - out[a] * v for a in (1, 2)]
    pol = np.where(q[0] <= q[1], 1, 2)
    # non-idling at boundary
    for k, (i, j) in enumerate(m.S):
        if i == 0 and j > 0: pol[k] = 2
        if j == 0 and i > 0: pol[k] = 1
    return [int(x) for x in pol]

def solve_sparse(rows, rhs, n):
    """Gaussian elimination, rows: list of dict col->Fraction. natural pivot order with fallback partial search."""
    rows = [dict(r) for r in rows]; rhs = list(rhs)
    # column -> set of rows having it (for elimination below)
    for k in range(n):
        if rows[k].get(k, 0) == 0:
            for r2 in range(k + 1, n):
                if rows[r2].get(k, 0) != 0:
                    rows[k], rows[r2] = rows[r2], rows[k]; rhs[k], rhs[r2] = rhs[r2], rhs[k]; break
            else:
                raise ValueError('singular')
        piv = rows[k][k]; rk = rows[k]
        for r2 in range(k + 1, n):
            f = rows[r2].get(k)
            if f is None or f == 0: continue
            fac = f / piv; row2 = rows[r2]
            for c, val in rk.items():
                nv = row2.get(c, 0) - fac * val
                if nv == 0: row2.pop(c, None)
                else: row2[c] = nv
            rhs[r2] -= fac * rhs[k]
    x = [F(0)] * n
    for k in range(n - 1, -1, -1):
        s = rhs[k]
        for c, val in rows[k].items():
            if c != k: s -= val * x[c]
        x[k] = s / rows[k][k]
    return x

def evaluate(m, pol, alpha):
    n = len(m.S); rows = []; rhs = []
    if alpha:
        for k, s in enumerate(m.S):
            tr = m.trans(s, pol[k]); r = {k: alpha + sum(q for q, _ in tr)}
            for q, t in tr:
                r[m.idx[t]] = r.get(m.idx[t], 0) - q
            rows.append(r); rhs.append(m.cost(s))
        return None, solve_sparse(rows, rhs, n)
    # average: unknowns w(1..n-1) at their own index, g at index 0 (w(0,0)=0); put (0,0) row last
    order = list(range(1, n)) + [0]
    for k in order:
        s = m.S[k]; tr = m.trans(s, pol[k]); r = {}
        if k != 0: r[k] = sum(q for q, _ in tr)
        for q, t in tr:
            c = m.idx[t]
            if c != 0: r[c] = r.get(c, 0) - q
        r[0] = r.get(0, 0) + 1   # + g
        rows.append(r); rhs.append(m.cost(s))
    # reindex: column c -> position: cols 1..n-1 -> 0..n-2, col 0 (g) -> n-1
    def ci(c): return n - 1 if c == 0 else c - 1
    rows = [{ci(c): v for c, v in r.items()} for r in rows]
    x = solve_sparse(rows, rhs, n)
    g = x[n - 1]; w = [F(0)] + x[:n - 1]
    return g, w

def qval(m, s, a, f):
    k = m.idx[s]
    return sum(q * (f[m.idx[t]] - f[k]) for q, t in m.trans(s, a))

def exact_pi(m, pol, alpha, maxit=50):
    for it in range(maxit):
        g, f = evaluate(m, pol, alpha)
        changed = False
        for k, s in enumerate(m.S):
            q1, q2 = qval(m, s, 1, f), qval(m, s, 2, f)
            best = 1 if q1 < q2 else (2 if q2 < q1 else pol[k])
            if (q1 if best == 1 else q2) < (q1 if pol[k] == 1 else q2):
                pol[k] = best; changed = True
        if not changed:
            return g, f, pol, it
    raise RuntimeError('PI did not converge')

def delta(m, s, f):
    return qval(m, s, 1, f) - qval(m, s, 2, f)   # <0 : station 1 strictly better

def violations(m, f):
    v = []
    for s in m.S:
        i, j = s
        if i < 1 or j < 1: continue
        d = delta(m, s, f)
        for half, t in (('x1', (i + 1, j)), ('x2', (i, j + 1))):
            if not m.inside(t): continue
            dt = delta(m, t, f)
            if half == 'x1' and d < 0 < dt: v.append((half, i, j, float(d), float(dt)))
            if half == 'x2' and d > 0 > dt: v.append((half, i, j, float(d), float(dt)))
    return v

def run(name, par, rule, L, alpha):
    t0 = time.time(); m = Model(par, rule, L)
    pol = float_vi(m, alpha)
    g, f, pol, it = exact_pi(m, pol, alpha)
    # independent exact optimality re-check: no action strictly better anywhere; boundary non-idling unique
    for k, s in enumerate(m.S):
        assert qval(m, s, pol[k], f) <= min(qval(m, s, 1, f), qval(m, s, 2, f))
    viol = violations(m, f)
    return dict(case=name, rule=rule, L=L, alpha=str(alpha) if alpha else 'avg', g=(float(g) if g is not None else None),
                pi_iters=it, viol=viol, f=f, m=m, pol=pol, secs=round(time.time() - t0, 1))

if __name__ == '__main__':
    pass
