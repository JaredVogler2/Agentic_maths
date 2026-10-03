"""Own (agent-written) periodic pair-potential model for lattice allocation, written from the
definitions (Ewald for Coulomb, truncated Buckingham), NOT from the ipcsp code.
Units: eV, Angstrom, e.  KE = e^2/(4 pi eps0) in eV*A.
Energy of a periodic configuration:  E = 1/2 sum_{a,b} sum'_{n} V_ab(|r_b - r_a + n L|)  (n=0 excluded when a==b)
"""
import numpy as np
from math import erfc, sqrt, pi, exp
from scipy.special import erfc as verfc

KE = 14.399645351950543  # same constant as ipcsp & GULP (e^2/4pi eps0 in eV A)

SRTIO = dict(
    charge={'O': -2.0, 'Sr': 2.0, 'Ti': 4.0},
    # A [eV], rho [A], C [eV A^6], cutoff [A]   (ipcsp data/SrTiO/buck.lib)
    buck={('O', 'Sr'): (1952.39, 0.33685, 19.22, 10.0),
          ('O', 'Ti'): (4590.7279, 0.261, 0.0, 10.0),
          ('O', 'O'): (1388.77, 0.36262, 175.0, 10.0)},
    radius={'O': 1.35, 'Sr': 1.18, 'Ti': 0.42},  # ipcsp data/SrTiO/radii.lib
)

def grid_frac(g):
    idx = np.array([(i, j, k) for i in range(g) for j in range(g) for k in range(g)], float)
    return idx / g

def ewald_phi(dfrac, L, alpha=None, nr=None, nk=None):
    """Periodic Coulomb kernel phi(d) for displacement(s) dfrac (fractional, shape (M,3)) in a cubic cell L.
    phi(d)  = sum_n erfc(a|d+nL|)/|d+nL| + 4pi/V sum_{k!=0} exp(-k^2/4a^2)/k^2 cos(k.d)   (d != 0)
    phi(0) := sum_{n!=0} erfc(a|nL|)/|nL| + 4pi/V sum_k ... - 2a/sqrt(pi)  (self-image kernel)
    Returned in units of 1/A (multiply by KE*q_i*q_j)."""
    if alpha is None:
        alpha = 3.2 / L * 1.0  # Gaussian width chosen independently of ipcsp
    # real-space cutoff: erfc(alpha r) < 1e-16 -> alpha r ~ 5.9
    rc = 6.2 / alpha
    nr = int(np.ceil(rc / L)) + 1 if nr is None else nr
    # recip cutoff: exp(-k^2/4a^2) < 1e-17 -> k ~ 2a*6.25
    kc = 2 * alpha * 6.3
    nk = int(np.ceil(kc * L / (2 * pi))) + 1 if nk is None else nk
    d = np.atleast_2d(dfrac) * L
    M = len(d)
    out = np.zeros(M)
    zero = np.all(np.abs(np.atleast_2d(dfrac)) < 1e-12, axis=1)
    rng = np.arange(-nr, nr + 1)
    shifts = np.array(np.meshgrid(rng, rng, rng, indexing='ij')).reshape(3, -1).T * L
    for s in shifts:
        v = d + s
        r = np.sqrt((v ** 2).sum(1))
        ok = r > 1e-12
        out[ok] += verfc(alpha * r[ok]) / r[ok]
    krng = np.arange(-nk, nk + 1)
    ks = np.array(np.meshgrid(krng, krng, krng, indexing='ij')).reshape(3, -1).T * (2 * pi / L)
    k2 = (ks ** 2).sum(1)
    ks, k2 = ks[k2 > 0], k2[k2 > 0]
    w = np.exp(-k2 / (4 * alpha ** 2)) / k2
    V = L ** 3
    out += (4 * pi / V) * (np.cos(d @ ks.T) * w).sum(1)
    out[zero] -= 2 * alpha / sqrt(pi)
    return out

def buck_pair(dfrac, L, A, rho, C, rcut, closest):
    """Sum over images of the truncated Buckingham potential for displacement(s) dfrac.
    Returns (energy, mindist) where mindist is the minimum image distance (n=0 excluded when d==0)."""
    d = np.atleast_2d(dfrac) * L
    nr = int(np.ceil(rcut / L)) + 1
    rng = np.arange(-nr, nr + 1)
    shifts = np.array(np.meshgrid(rng, rng, rng, indexing='ij')).reshape(3, -1).T * L
    e = np.zeros(len(d)); mind = np.full(len(d), np.inf)
    for s in shifts:
        v = d + s
        r = np.sqrt((v ** 2).sum(1))
        ok = r > 1e-12
        rr = np.where(ok, r, 1.0)
        mind = np.where(ok, np.minimum(mind, r), mind)
        inc = ok & (r <= rcut)
        e += np.where(inc, A * np.exp(-rr / rho) - C / rr ** 6, 0.0)
    return e, mind
