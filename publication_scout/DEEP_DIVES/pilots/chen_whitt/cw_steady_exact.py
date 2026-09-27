"""Rigorous steady-state moments E[W^k] (k = 1, 2, 3) of a lattice GI/GI/1 queue by Wiener-Hopf root isolation.

Setting: U ~ F, V ~ G with all atoms on the lattice (1/q)Z, D = V - U takes integer values -a..b (in lattice units),
E[D] < 0. The stationary waiting time is W = h*M with h = 1/q and M = max(0, sup_n (D_1 + ... + D_n)).
Classical fact (Wiener-Hopf factorisation for random walks with upward jumps bounded by b): the equation E[z^D] = 1
has exactly b roots z_1..z_b (with multiplicity) in |z| > 1, and
        E[s^M] = prod_j (z_j - 1) / (z_j - s).
(Derivation: 1 - E[s^H; tau_+ < oo] is a polynomial of degree b in s, equal to 1 at s = 0 and vanishing exactly at the
z_j, so it is prod_j (1 - s/z_j); M is a geometric sum of ladder heights, so E[s^M] = (1 - chi_+(1)) / (1 - chi_+(s)).)
With sigma_m = sum_j (z_j - 1)^(-m):  E[M] = sigma_1, E[M(M-1)] = sigma_2 + sigma_1^2,
E[M(M-1)(M-2)] = 2 sigma_3 + 3 sigma_1 sigma_2 + sigma_1^3.
All root computations use python-flint's rigorous complex root isolation (Arb balls); the result is an interval that
contains the exact value. The count of roots outside the unit disc is checked against b.
Usage: import and call steady_moments(F, G); __main__ runs validation tests."""
from fractions import Fraction as Fr
import math
import flint
from flint import arb, acb, fmpz_poly


def lattice(F, G):
    L = 1
    for x in list(F) + list(G):
        L = L * x.denominator // math.gcd(L, x.denominator)
    return L


def steady_moments(F, G, prec=256):
    flint.ctx.prec = prec
    q = lattice(F, G)
    D = {}
    for v, pv in G.items():
        for u, pu in F.items():
            d = int((v - u) * q)
            D[d] = D.get(d, 0) + pv * pu
    D = {d: p for d, p in D.items() if p != 0}
    g = 0
    for d in D:
        g = math.gcd(g, abs(d))
    if g > 1:                                        # periodic walk: E[z^D] = 1 has g roots on |z| = 1; rescale
        D = {d // g: p for d, p in D.items()}
        q = Fr(q, g)                                 # new lattice step h = g/q_old
    mean = sum(d * p for d, p in D.items())
    assert mean < 0, "unstable (rho >= 1)"
    a = -min(min(D), 0); b = max(max(D), 0)
    assert b > 0, "no upward jumps: W = 0"
    den = 1
    for p in D.values():
        den = den * p.denominator // math.gcd(den, p.denominator)
    coeffs = [0] * (a + b + 1)                    # P(z) = den * (sum_d p_d z^(d+a) - z^a)
    for d, p in D.items():
        coeffs[d + a] += int(p * den)
    coeffs[a] -= den
    P = fmpz_poly(coeffs)
    Qp, r = divmod(P, fmpz_poly([-1, 1]))          # remove the root z = 1
    assert r == 0
    roots = [z for z, m in Qp.complex_roots() for _ in range(m)]
    one = arb(1)
    outside = [z for z in roots if z.abs_lower() > one]
    inside = [z for z in roots if z.abs_upper() < one]
    assert len(outside) == b and len(outside) + len(inside) == len(roots), \
        f"root separation failed: outside {len(outside)} (expected {b}), unresolved {len(roots) - len(outside) - len(inside)}"
    s1 = sum((1 / (z - 1) for z in outside), acb(0))
    s2 = sum((1 / (z - 1) ** 2 for z in outside), acb(0))
    s3 = sum((1 / (z - 1) ** 3 for z in outside), acb(0))
    EM1 = s1
    EM2f = s2 + s1 ** 2
    EM3f = 2 * s3 + 3 * s1 * s2 + s1 ** 3
    EM2 = EM2f + EM1
    EM3 = EM3f + 3 * EM2f + EM1
    h = arb(q.denominator) / q.numerator if isinstance(q, Fr) else arb(1) / q
    res = {1: (EM1 * h).real, 2: (EM2 * h ** 2).real, 3: (EM3 * h ** 3).real}
    for kk in res:                                   # imaginary parts must vanish (conjugate pairs)
        im = [EM1, EM2, EM3][kk - 1].imag
        assert im.contains(0)
    return res, dict(q=str(q), period=g, a=a, b=b, degree=a + b)


def power_iteration(F, G, k_list=(1, 2, 3), tol=1e-12, maxit=100000, size=60000):
    """float cross-check: iterate the Lindley recursion on the lattice until the moments stabilise (not rigorous).
    Uses FFT convolution; mass beyond `size` lattice points is reported as a truncation diagnostic."""
    import numpy as np
    from scipy.signal import fftconvolve
    q = lattice(F, G)
    A = int(max(F) * q); B = int(max(G) * q)
    f = np.zeros(A + 1); g = np.zeros(B + 1)
    for u, p in F.items(): f[int(u * q)] += float(p)
    for v, p in G.items(): g[int(v * q)] += float(p)
    d = np.convolve(g, f[::-1])                       # index = D + A
    w = np.zeros(size); w[0] = 1.0
    grid = np.arange(size) / q
    prev = None
    for it in range(maxit):
        c = np.maximum(fftconvolve(w, d), 0.0)
        new = c[A:A + size].copy(); new[0] += c[:A].sum()
        w = new / new.sum()
        if it % 200 == 0:
            m = [float((w * grid ** k).sum()) for k in k_list]
            if prev and all(abs(x - y) <= tol * max(1, abs(x)) for x, y in zip(m, prev)):
                return m, it, float(w[-size // 10:].sum())
            prev = m
    return prev, maxit, float(w[-size // 10:].sum())


if __name__ == "__main__":
    # T1: skip-free walk D in {-1, +1}: M geometric, E[M] = r/(1-2r); E[M^2] = r(1-r)... check against formulas
    r = Fr(1, 5)
    F = {Fr(1): Fr(1)}; G = {Fr(0): 1 - r, Fr(2): r}          # D = V - U in {-1, +1}
    res, info = steady_moments(F, G)
    rho_ = r / (1 - r)                                          # P(M >= x) = rho_^x
    EM = rho_ / (1 - rho_); EM2 = rho_ * (1 + rho_) / (1 - rho_) ** 2
    print("T1 skip-free:", res[1], "exact", float(EM), "|", res[2], "exact", float(EM2))
    assert res[1].contains(arb(EM.numerator) / EM.denominator) and res[2].contains(arb(EM2.numerator) / EM2.denominator)
    # T2: the earlier float example (cw_steady.py): Fu = {1/9: 81/113, 13/4: 32/113}; G vs G0; float values 55.8043, 55.8892
    Fu_ = {Fr(1, 9): Fr(81, 113), Fr(13, 4): Fr(32, 113)}
    G = {Fr(1, 12): Fr(107, 156), Fr(13, 6): Fr(17, 56), Fr(10, 3): Fr(23, 2184)}
    G0 = {Fr(0): Fr(7, 11), Fr(33, 16): Fr(4, 11)}
    for name, GG in (("G", G), ("G0", G0)):
        res, info = steady_moments(Fu_, GG)
        print(f"T2 {name}: rigorous E[W]={res[1]}, E[W^2]={res[2]}, E[W^3]={res[3]}  {info}", flush=True)
    print("T2 recorded float values (cw_steady.py): E[W^2] = 55.80432 (G), 55.88916 (G0)")
