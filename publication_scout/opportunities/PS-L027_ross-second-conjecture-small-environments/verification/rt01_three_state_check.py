"""RT01 independent check of F07 (3-state environments never reverse at second order).
(1) Independent rigorous region-B check with a different formulation: complex closed form
    J(x,s) = int_0^x (2u-x) e^{zu} du = x(e^{zx}+1)/z - 2(e^{zx}-1)/z^2, z = -1 + i s,  G_pm = Re J +/- Im J / s,
    evaluated in acb (python-flint) on boxes with s >= S0; for 0 <= s <= S0 the Taylor bound
    |G(x,s) - G(x,0)| <= 2 s^2 x  (|cos su - 1| <= s^2u^2/2, |sin(su)/s - u| <= s^2 u^3/6, |2u-x| <= x)
    with G_pm(x,0) = L(x) +/- M(x), L = 2 - x - (2+x)e^{-x}, M = 4 - x - e^{-x}(x^2 + 3x + 4) (derived here).
(2) Brute-force: random 3-state generators (incl. near-cyclic, maximally non-reversible) and random f;
    D(c) = int_0^c (2v - c) K(v) dv computed by numerical quadrature of K(v) = pi_g^T expm(vQ) g (scipy),
    i.e. from the definition, max over a c-grid; plus Nelder-Mead maximisation of max_c D(c)/(c^2 Var f)."""
from flint import arb, acb, ctx
import numpy as np, scipy.linalg as sl, scipy.optimize as so, scipy.integrate as si, sys, math
ctx.prec = 100

def G_acb(x, s, sign):
    z = acb(-1, s); e = (z*x).exp()
    J = x*(e + 1)/z - 2*(e - 1)/(z*z)
    return J.real + sign*J.imag/s

def G0(x, sign):
    E = (-x).exp()
    L = 2 - x - (2 + x)*E
    M = 4 - x - E*(x*x + 3*x + 4)
    return L + sign*M

def ball(lo, hi): return arb((lo+hi)/2, (hi-lo)/2)

def bb(sign, S0, smax, x0=arb(9)/5, x1=arb(20)):
    stack = [(x0, x1, S0, smax)]; nbox = 0; worst = -1e9
    while stack:
        xl, xh, sl_, sh = stack.pop()
        g = G_acb(ball(xl, xh), ball(sl_, sh), sign)
        if g < 0:
            nbox += 1; worst = max(worst, float(g.mid() + g.rad())); continue
        if nbox + len(stack) > 500000: raise RuntimeError("budget")
        if float(xh-xl) > 8*float(sh-sl_):
            xm = (xl+xh)/2; stack += [(xl, xm, sl_, sh), (xm, xh, sl_, sh)]
        else:
            sm = (sl_+sh)/2; stack += [(xl, xh, sl_, sm), (xl, xh, sm, sh)]
    return nbox, worst

def small_s(sign, S0, x0=arb(9)/5, x1=arb(20)):
    stack = [(x0, x1)]; nbox = 0
    while stack:
        xl, xh = stack.pop(); xb = ball(xl, xh)
        if G0(xb, sign) + 2*S0*S0*xb < 0: nbox += 1; continue
        if nbox > 100000: raise RuntimeError("budget")
        xm = (xl+xh)/2; stack += [(xl, xm), (xm, xh)]
    return nbox

if __name__ == "__main__":
    # sanity: G0 formula vs acb formula at tiny s, and acb formula vs quadrature
    for xv in (2.0, 5.0, 13.0):
        for sg in (1, -1):
            a1 = G_acb(arb(xv), arb("1e-12"), sg); a0 = G0(arb(xv), sg)
            q = si.quad(lambda u: (2*u-xv)*math.exp(-u)*(math.cos(0.3*u) + sg*math.sin(0.3*u)/0.3), 0, xv, epsabs=1e-14)[0]
            a3 = G_acb(arb(xv), arb("0.3"), sg)
            assert abs(float(a1 - a0)) < 1e-9 and abs(float(a3) - q) < 1e-10, (xv, sg, a1, a0, a3, q)
    print("formula sanity: G(x,0) closed form and acb closed form vs quadrature OK")
    smax = 1/arb(3).sqrt(); smax = arb(smax.mid() + smax.rad() + arb("1e-25"))
    S0 = arb(1)/200
    tot = 0
    for sg in (1, -1):
        nb, w = bb(sg, S0, smax); ns = small_s(sg, S0); tot += nb + ns
        print(f"T={'+' if sg>0 else '-'}d: region B s in [1/200, 1/sqrt3]: {nb} boxes, largest upper bound {w:.5f}; s in [0,1/200]: {ns} x-boxes certified via Taylor bound")
    sys.stdout.flush()
    # (2) brute force
    rng = np.random.default_rng(20261004)
    def Dmax(Q, f, cs):
        w, vl = sl.eig(Q.T); p = np.real(vl[:, np.argmin(abs(w))]); p = p/p.sum()
        g = f - p@f; var = p@(g*g)
        if var < 1e-12: return -1, 0
        K = lambda v: float(p*g @ (sl.expm(v*Q) @ g))
        best = -1e9
        for c in cs:
            vs = np.linspace(0, c, 401); Ks = np.array([K(v) for v in vs])
            D = np.trapezoid((2*vs - c)*Ks, vs) if hasattr(np, 'trapezoid') else np.trapz((2*vs - c)*Ks, vs)
            best = max(best, D/(c*c*var))
        return best, var
    cs = [0.5, 1, 2, 3, 4, 6, 8, 12, 16, 24]
    worst = -1e9; ntested = 0
    for t in range(600):
        if t % 3 == 0:   # near-cyclic: strong rotation 0->1->2->0 plus small random back-rates
            Q = np.diag([0.]*3); 
            for i in range(3): Q[i, (i+1) % 3] = 1.0; Q[i, (i+2) % 3] = rng.uniform(0, 0.05)
        else:
            Q = rng.exponential(1, (3, 3)) * (rng.uniform(size=(3, 3)) < 0.8)
        np.fill_diagonal(Q, 0); np.fill_diagonal(Q, -Q.sum(1))
        if np.any(Q.sum(1) != Q.sum(1)) or np.linalg.matrix_rank(Q) < 2: continue
        f = rng.uniform(0, 3, 3)
        d, var = Dmax(Q, f, cs)
        if var == 0: continue
        ntested += 1; worst = max(worst, d)
    print(f"brute force: {ntested} random 3-state (Q,f), 10 speeds each: max normalised D = {worst:.3e} (trapezoid, 401 nodes)")
    # targeted maximisation over cyclic-dominant generators
    def obj(th):
        r = np.exp(th[:6]); Q = np.zeros((3, 3)); k = 0
        for i in range(3):
            for j in range(3):
                if i != j: Q[i, j] = r[k]; k += 1
        np.fill_diagonal(Q, -Q.sum(1)); f = np.array([0, 1, th[6]])
        d, _ = Dmax(Q, f, [1, 2, 3, 4, 5, 6, 8, 10])
        return -d
    bestopt = -1e9
    for r in range(8):
        th0 = np.concatenate([rng.normal(0, 2, 6), [rng.uniform(-1, 2)]])
        res = so.minimize(obj, th0, method='Nelder-Mead', options={'maxiter': 300, 'xatol': 1e-6, 'fatol': 1e-12})
        bestopt = max(bestopt, -res.fun)
    print(f"Nelder-Mead (8 restarts x 300 it): max normalised D found = {bestopt:.3e}")
    print(f"CHECKED: {tot} interval boxes; {ntested} random environments; 8 optimisation runs")
