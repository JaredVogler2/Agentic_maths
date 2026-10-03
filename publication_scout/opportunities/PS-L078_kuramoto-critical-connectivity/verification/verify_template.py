#!/usr/bin/env python3
"""Independent rigorous check of a weighted template (step graphon) T = (p, W, phi):
   masses p_u (exact rationals, sum 1), densities W_uv in [0,1] (exact rationals, W_uu = 1), approx phases phi.
Checks, from the definitions (no code shared with work/A1_template):
  (1) mu(T) = min_u sum_v p_v W_uv  exactly (Fractions);
  (2) existence of a true template equilibrium phi* near phi: Newton refinement in mpmath (dps 80), then a
      Kantorovich certificate in arb (prec 256) on 1-perp for F_u(phi) = sum_v p_u p_v W_uv sin(phi_u - phi_v);
  (3) the class Hessian H(phi*) = Laplacian with weights p_u p_v W_uv cos(phi_u-phi_v) is positive definite on 1-perp:
      certified lower bound g* > 0 (arb LDL^T of H + J/m*s - g I, then Lipschitz transfer from phi to phi*);
  (4) transverse diagonal lam_u = sum_v p_v W_uv cos(phi*_u - phi*_v) > 0 for every u (interval);
  (5) phi* is not synchronous.
(1)-(5) certify the template only. A finite unweighted graph additionally needs a blow-up whose transverse modes are
controlled (quasi-random blocks, or the biregular bound used by S7, or Canale's spinning argument).
"""
import sys, json
from fractions import Fraction as Fr
import mpmath as mp
import flint
from flint import arb

def ldl_min_pivot(M):
    """M: list of lists of arb, symmetric. Returns the list of LDL^T pivots (arb). All > 0 <=> PD."""
    n = len(M); A = [row[:] for row in M]; piv = []
    for k in range(n):
        d = A[k][k]; piv.append(d)
        if not d > 0:
            return piv, False
        for i in range(k+1, n):
            l = A[i][k] / d
            for j in range(k+1, i+1):
                A[i][j] = A[i][j] - l*A[j][k]
                A[j][i] = A[i][j]
    return piv, True

def check(p, W, phi, verbose=True):
    m = len(p); assert m >= 2 and len(W) == m and len(phi) == m, "empty or inconsistent input"
    p = [Fr(x) for x in p]; W = [[Fr(x) for x in row] for row in W]
    assert sum(p) == 1 and all(x > 0 for x in p), "masses must be positive and sum to 1"
    for u in range(m):
        assert W[u][u] == 1
        for v in range(m):
            assert W[u][v] == W[v][u] and 0 <= W[u][v] <= 1
    deg = [sum(p[v]*W[u][v] for v in range(m)) for u in range(m)]
    mu = min(deg)
    # (2) Newton refinement in mpmath on 1-perp (fix phi_0)
    mp.mp.dps = 80
    w = [[mp.mpf(p[u].numerator)/p[u].denominator*mp.mpf(p[v].numerator)/p[v].denominator*mp.mpf(W[u][v].numerator)/W[u][v].denominator
          for v in range(m)] for u in range(m)]
    x = [mp.mpf(t) for t in phi]
    for it in range(60):
        F = [sum(w[u][v]*mp.sin(x[u]-x[v]) for v in range(m) if v != u) for u in range(m)]
        J = mp.matrix(m-1, m-1)
        for a in range(1, m):
            for b in range(1, m):
                if a == b:
                    J[a-1, b-1] = sum(w[a][v]*mp.cos(x[a]-x[v]) for v in range(m) if v != a)
                else:
                    J[a-1, b-1] = -w[a][b]*mp.cos(x[a]-x[b])
        dx = mp.lu_solve(J, mp.matrix([F[a] for a in range(1, m)]))
        for a in range(1, m):
            x[a] -= dx[a-1]
        if max(abs(t) for t in dx) < mp.mpf(10)**-70:
            break
    # arb certification
    flint.ctx.prec = 256
    wa = [[arb(p[u].numerator)/p[u].denominator*arb(p[v].numerator)/p[v].denominator*arb(W[u][v].numerator)/W[u][v].denominator
           for v in range(m)] for u in range(m)]
    xa = [arb(mp.nstr(t, 75)) for t in x]   # exact decimal inputs -> arb balls (tiny radius)
    xa = [arb(t.mid()) for t in xa]          # use exact midpoints as the anchor point phi0
    Fa = [sum((wa[u][v]*(xa[u]-xa[v]).sin() for v in range(m) if v != u), arb(0)) for u in range(m)]
    Fn = sum((arb(abs(f).upper())**2 for f in Fa), arb(0)).sqrt()   # upper bound; avoids sqrt of balls containing 0
    H = [[arb(0)]*m for _ in range(m)]
    for u in range(m):
        for v in range(m):
            if u != v:
                H[u][v] = -wa[u][v]*(xa[u]-xa[v]).cos()
        H[u][u] = -sum((H[u][v] for v in range(m) if v != u), arb(0))
    # lower bound on lambda_min(H|1-perp): bisection on g with arb LDL^T of H + s J/m - g I
    s = arb(1)
    def pd_at(g):
        M = [[H[u][v] + s/m - (g if u == v else 0) for v in range(m)] for u in range(m)]
        return ldl_min_pivot(M)[1]
    lo, hi = arb(0), arb(1)
    if not pd_at(arb(0)):
        res = dict(ok=False, reason="class Hessian not certified PD at phi0", mu=str(mu), mu_float=float(mu), m=m)
        print(json.dumps(res)); return res
    # coarse search for a good certified g
    g = None
    for e in range(1, 60):
        t = arb(2)**(-e)
        if pd_at(t):
            g = t; break
    if g is None or not (g < s):
        res = dict(ok=False, reason="no certified positive gap", mu=str(mu), m=m); print(json.dumps(res)); return res
    for _ in range(30):       # refine g upward
        t = g*arb("1.25")
        if t < s and pd_at(t): g = t
        else: break
    beta = 1/g; eta = beta*Fn
    Dmax = max(sum((abs(wa[u][v]) for v in range(m) if v != u), arb(0)) for u in range(m))
    L = 4*Dmax
    h = beta*L*eta
    r = 2*eta
    gstar = g - L*r
    lam = []
    for u in range(m):
        lam.append(sum((arb(p[v].numerator)/p[v].denominator*arb(W[u][v].numerator)/W[u][v].denominator*(xa[u]-xa[v]).cos()
                        for v in range(m)), arb(0)) - 2*r*1)   # |d cos| <= |d phi| <= 2r per pair
    spread = max(abs(float((xa[u]-xa[v]).mid())) for u in range(m) for v in range(m))
    ok = bool(h < 0.5) and bool(gstar > 0) and all(bool(l > 0) for l in lam) and spread > float((4*r).upper())
    res = dict(ok=ok, m=m, mu=str(mu), mu_float=float(mu), residual_upper=float(Fn.upper()), gap_lower_at_phi0=float(g.lower()),
               kantorovich_h=float(h.upper()), radius=float(r.upper()), gap_lower_at_true_equilibrium=float(gstar.lower()),
               min_transverse_lower=min(float(l.lower()) for l in lam), phases=[mp.nstr(t, 30) for t in x])
    if verbose:
        print(f"checked template with m={m} classes: ok={ok} mu={float(mu):.12f} certified class gap >= {float(gstar.lower()):.3e} "
              f"(eucl.), h={float(h.upper()):.1e}, min transverse >= {res['min_transverse_lower']:.4f}")
    return res

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    r = check(spec["p"], spec["W"], spec["phi"])
    sys.exit(0 if r["ok"] else 1)
