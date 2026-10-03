#!/usr/bin/env python3
"""Definition-level verifier for a finite non-synchronous strict local minimum of the homogeneous Kuramoto energy
    E_G(theta) = sum_{ij in E} (1 - cos(theta_i - theta_j))         (S1 eq. (1), up to the factor 1/2 per ordered pair)
Input: a simple graph (edge list on 0..n-1) and an approximate phase vector theta0 (floats).
Certifies, rigorously, that there is a TRUE equilibrium theta* within distance 2*eta of theta0 (in 1-perp), that
the Hessian at theta* is positive definite on 1-perp, and that theta* is not in phase.  Method (no lemma shared
with the search code):
  * residual F(theta0) = grad E and Hessian H0 are enclosed with python-flint arb balls (prec 128 bits);
  * g0 = certified lower bound on lambda_min(H0 | 1-perp): floating Cholesky of B = mid(H0) + J/n*s - g I succeeds,
    then by Higham (Accuracy & Stability, Thm 10.3) R^T R = B + dB with |dB| <= gamma_{n+1}|R^T||R|, so
    lambda_min(B) >= -gamma_{n+1} ||R||_F^2; plus the arb radius of H0 (spectral norm <= n * max radius);
  * Kantorovich: beta = 1/g0, eta = beta*||F||_2, Lipschitz constant of H (2-norm) L = 4*maxdeg; need
    h = beta*L*eta <= 1/2; then a zero theta* with ||theta*-theta0|| <= 2 eta exists and
    lambda_min(H(theta*)|1-perp) >= g0 - 2 L eta > 0.
  * minimum degree ratios computed exactly from the edge list: delta/(n-1) and (delta+1)/n as Fractions.
Prints the number of vertices/edges checked; refuses empty input.
"""
import sys, json, math
from fractions import Fraction
import numpy as np
import flint

def certify(n, edges, theta0, g_try=None, verbose=True):
    assert n >= 3 and len(edges) > 0, "empty input"
    adj = [set() for _ in range(n)]
    for (i, j) in edges:
        assert 0 <= i < n and 0 <= j < n and i != j, "not simple"
        assert j not in adj[i], "duplicate edge"
        adj[i].add(j); adj[j].add(i)
    deg = [len(a) for a in adj]; delta = min(deg); Dmax = max(deg)
    flint.ctx.prec = 128
    th = [flint.arb(float(t)) for t in theta0]          # exact binary values of the float inputs
    # residual F_i = sum_j sin(theta_i - theta_j)   (gradient of E)
    Fmax2 = flint.arb(0)
    Hmid = np.zeros((n, n)); Hrad = 0.0
    for i in range(n):
        s = flint.arb(0); dsum = flint.arb(0)
        for j in adj[i]:
            sn, cs = (th[i] - th[j]).sin_cos()
            s += sn; dsum += cs
            if j > i:
                Hmid[i, j] = Hmid[j, i] = -float(cs.mid()); Hrad = max(Hrad, float(cs.rad()) + abs(float(cs.mid()))*2**-52)
        Fmax2 += s*s
        Hmid[i, i] = float(dsum.mid()); Hrad = max(Hrad, float(dsum.rad()) + abs(float(dsum.mid()))*2**-52)
    Fnorm = float((Fmax2.sqrt()).upper())
    Herr = n*Hrad                      # ||H0 - Hmid||_2 <= ||.||_F <= n * max entry error
    # lambda_min on 1-perp: shift the rotation eigenvalue by adding s*J/n (s large enough)
    s_shift = float(Dmax) + 1.0
    Bbase = Hmid + s_shift*np.ones((n, n))/n
    Jerr = n * s_shift/n * 2**-52 * 4  # rounding of the J/n entries
    if g_try is None:
        ev = np.linalg.eigvalsh(Hmid + s_shift*np.ones((n, n))/n)
        g_try = 0.5*min(ev.min(), s_shift)
    if g_try <= 0:
        return dict(ok=False, reason=f"floating min eigenvalue on 1-perp not positive ({g_try})", n=n, m=len(edges))
    B = Bbase - g_try*np.eye(n)
    try:
        R = np.linalg.cholesky(B)
    except np.linalg.LinAlgError:
        return dict(ok=False, reason="Cholesky of shifted Hessian failed", n=n, m=len(edges))
    u = 2.0**-53; gam = (n+1)*u/(1-(n+1)*u)
    chol_err = gam*float(np.sum(R*R))*(1+1e-10)
    g0 = g_try - chol_err - Herr - Jerr
    if g0 <= 0:
        return dict(ok=False, reason=f"certified gap not positive: g_try={g_try}, errors={chol_err+Herr+Jerr}", n=n, m=len(edges))
    beta = 1.0/g0; eta = beta*Fnorm*(1+1e-12); L = 4.0*Dmax; h = beta*L*eta
    if not h <= 0.5:
        return dict(ok=False, reason=f"Kantorovich h={h} > 1/2 (residual {Fnorm}, gap {g0})", n=n, m=len(edges))
    r = 2*eta
    gstar = g0 - L*r
    spread = max(abs(math.remainder(theta0[i]-theta0[j], 2*math.pi)) for i in range(n) for j in adj[i])
    nonsync = spread - 2*r > 1e-9 and gstar > 0
    res = dict(ok=bool(gstar > 0 and nonsync), n=n, m=len(edges), delta=delta,
               mu_delta_over_n_minus_1=str(Fraction(delta, n-1)), mu_delta_over_n_minus_1_float=delta/(n-1),
               mu_deltap1_over_n=str(Fraction(delta+1, n)), mu_deltap1_over_n_float=(delta+1)/n,
               residual_2norm_upper=Fnorm, gap_float_try=g_try, gap_certified_at_theta0=g0,
               kantorovich_h=h, distance_to_true_equilibrium_upper=r, gap_certified_at_true_equilibrium=gstar,
               max_edge_phase_difference=spread)
    if verbose:
        print(f"checked n={n} vertices, {len(edges)} edges: ok={res['ok']}  delta/(n-1)={delta/(n-1):.6f}  "
              f"certified gap at true equilibrium >= {gstar:.3e}  (residual {Fnorm:.2e}, h={h:.2e})")
    return res

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    out = certify(spec["n"], [tuple(e) for e in spec["edges"]], spec["theta"])
    if not out["ok"]:
        print(f"checked n={out['n']} vertices, {out['m']} edges: REJECTED ({out.get('reason','')})")
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["ok"] else 1)
