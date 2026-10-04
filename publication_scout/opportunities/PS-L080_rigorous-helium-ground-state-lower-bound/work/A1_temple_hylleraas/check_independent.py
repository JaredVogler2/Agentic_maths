"""Independent (non-rigorous, double precision) cross-check of a certificate file.
Re-derives H psi with sympy from the (r1, r2, r12) form of the two-electron S-state Laplacian
  Lap = sum_i (f_ii + 2/r_i f_i) + 2(f_uu + 2/u f_u) + (r1^2-r2^2+u^2)/(r1 u) f_1u + (r2^2-r1^2+u^2)/(r2 u) f_2u
(no use of the s,t,u operator in hylleraas_exact.py) and integrates <psi|psi>, <psi|H|psi>, <H psi|H psi>
by scipy quadrature over 8 pi^2 r1 r2 r12 dr1 dr2 dr12 (|r1-r2| <= r12 <= r1+r2).
usage: python3 check_independent.py CERT.json
"""
import sys, json
import numpy as np
import sympy as sp
from scipy import integrate
from fractions import Fraction as Fr

d = json.load(open(sys.argv[1]))
summ = d["summary"]
kappa = sp.Rational(summ["kappa"])
Z = summ["Z"]
ee = summ.get("ee", 1)
r1, r2, u = sp.symbols("r1 r2 u", positive=True)
s, t = r1 + r2, r1 - r2
psi = sum(sp.Rational(c) * s**l * t**m * u**n for (l, m, n), c in zip(d["basis"], d["coeffs"])) * sp.exp(-kappa * s)
f = psi
lap = (sp.diff(f, r1, 2) + 2 / r1 * sp.diff(f, r1) + sp.diff(f, r2, 2) + 2 / r2 * sp.diff(f, r2)
       + 2 * (sp.diff(f, u, 2) + 2 / u * sp.diff(f, u))
       + (r1**2 - r2**2 + u**2) / (r1 * u) * sp.diff(f, r1, u) + (r2**2 - r1**2 + u**2) / (r2 * u) * sp.diff(f, r2, u))
Hpsi = -lap / 2 - Z / r1 * psi - Z / r2 * psi + ee * psi / u
fp = sp.lambdify((r1, r2, u), psi, "numpy")
fh = sp.lambdify((r1, r2, u), Hpsi, "numpy")


def I(g, n=160):
    """Vectorised product Gauss rule in (s, x, y): r1=s(1+x... ) -- integrate in s=r1+r2 (Gauss-Laguerre),
    u = s*a (a in [0,1]), t = u*b (b in [-1,1]); volume pi^2 (s^2-t^2) u ds dt du = pi^2 s^5 (1-a^2 b^2) a ds da db.
    Endpoint singularities sit on the boundary of [0,1]x[-1,1], where Gauss-Legendre converges (slowly but enough)."""
    xs, ws = np.polynomial.laguerre.laggauss(70)
    k2 = 2 * float(kappa)
    S = xs / k2; WS = ws / k2 * np.exp(xs)  # weights for int_0^inf f(s) ds (f contains its own exponential)
    ga, wa = np.polynomial.legendre.leggauss(n); A = (ga + 1) / 2; WA = wa / 2
    gb, wb = np.polynomial.legendre.leggauss(n)
    Ss, Aa, Bb = np.meshgrid(S, A, gb, indexing="ij")
    W3 = WS[:, None, None] * WA[None, :, None] * wb[None, None, :]
    U = Ss * Aa; T = U * Bb
    R1 = (Ss + T) / 2; R2 = (Ss - T) / 2
    vol = np.pi**2 * (Ss**2 - T**2) * U * Ss * U  # du = s da, dt = u db
    return float(np.sum(W3 * vol * g(R1, R2, U)))


nrm = I(lambda x, y, z: fp(x, y, z) ** 2)
hx = I(lambda x, y, z: fp(x, y, z) * fh(x, y, z))
h2 = I(lambda x, y, z: fh(x, y, z) ** 2)
eta = hx / nrm
var = h2 / nrm - eta**2
print(json.dumps(dict(cert=sys.argv[1], eta_quad=eta, var_quad=var, eta_cert=summ.get("U_eta", summ.get("eta_of_vector")),
                      var_cert=summ["variance"])))
