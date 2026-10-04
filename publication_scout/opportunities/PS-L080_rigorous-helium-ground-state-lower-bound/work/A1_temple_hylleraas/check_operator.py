"""Independent numerical checks of the building blocks (not rigorous; consistency only).
1. G_of_monomial vs a 6D Cartesian finite-difference Laplacian at random points (mpmath, 40 digits).
2. K(q,r) closed forms vs mpmath 2D quadrature.
3. M(p,q,r) vs mpmath quadrature in (r1, r2, r12) coordinates.
Prints how many objects were checked and the max relative discrepancy."""
import random
import mpmath as mp
from fractions import Fraction as Fr
from hylleraas_exact import G_of_monomial, K, M, basis

mp.mp.dps = 40
random.seed(1)


def evalpoly(poly, s, t, u):
    return sum(mp.mpf(c.numerator) / c.denominator * s**p * t**q * u**r for (p, q, r), c in poly.items())


def check_G(nchk=0):
    worst = mp.mpf(0)
    kappa = Fr(7, 4)
    Z = 2
    cnt = 0
    for (l, m, n) in basis(4):
        for trial in range(2):
            x = [mp.mpf(random.uniform(-1.2, 1.2)) for _ in range(6)]
            def phi(y):
                r1 = mp.sqrt(y[0]**2 + y[1]**2 + y[2]**2)
                r2 = mp.sqrt(y[3]**2 + y[4]**2 + y[5]**2)
                r12 = mp.sqrt((y[0]-y[3])**2 + (y[1]-y[4])**2 + (y[2]-y[5])**2)
                s, t = r1 + r2, r1 - r2
                return s**l * t**m * r12**n * mp.exp(-mp.mpf(7) / 4 * s), r1, r2, r12
            h = mp.mpf('1e-10')
            f0, r1, r2, r12 = phi(x)
            lap = 0
            for i in range(6):
                xp = list(x); xm = list(x)
                xp[i] += h; xm[i] -= h
                lap += (phi(xp)[0] - 2 * f0 + phi(xm)[0]) / h**2
            Hphi = -lap / 2 - Z / r1 * f0 - Z / r2 * f0 + f0 / r12
            s, t, u = r1 + r2, r1 - r2, r12
            G = G_of_monomial(l, m, n, kappa, Z, 1)
            pred = evalpoly(G, s, t, u) * mp.exp(-kappa.numerator * s / kappa.denominator) / (s**2 - t**2)
            rel = abs(pred - Hphi) / max(abs(Hphi), mp.mpf('1e-30'))
            worst = max(worst, rel)
            cnt += 1
    print(f"[G operator] checked {cnt} (basis fn, point) pairs; max rel discrepancy {mp.nstr(worst, 5)}")
    return worst < mp.mpf('1e-6')


def check_K():
    worst = 0
    cnt = 0
    L2, PI2 = mp.log(2), mp.pi**2
    for q in range(0, 9, 2):
        for r in range(-1, 9):
            a, b, c = K(q, r)
            val = mp.mpf(a.numerator) / a.denominator + mp.mpf(b.numerator) / b.denominator * L2 + mp.mpf(c.numerator) / c.denominator * PI2
            num = mp.quad(lambda x: x**q / (1 - x**2) * mp.quad(lambda y: y**r, [x, 1]), [0, 1])
            worst = max(worst, abs(val - num) / abs(num))
            cnt += 1
    print(f"[K closed form] checked {cnt} (q,r) pairs; max rel discrepancy {mp.nstr(worst, 5)}")
    return worst < 1e-15


def check_M():
    worst = 0
    cnt = 0
    kap = Fr(3, 2)
    for (p, q, r) in [(0, 0, 0), (2, 0, 1), (1, 2, 0), (3, 4, 2), (0, 2, -1), (5, 0, 3)]:
        exact = M(p, q, r, kap)
        # in (s,t,u): int_0^inf ds int_0^s du int_-u^u dt
        f = lambda s: s**p * mp.exp(-3 * s) * mp.quad(lambda u: u**r * mp.quad(lambda t: t**q, [-u, u]), [0, s])
        num = mp.quad(f, [0, 5, 20, mp.inf])
        worst = max(worst, abs(mp.mpf(exact.numerator) / exact.denominator - num) / abs(num))
        cnt += 1
    print(f"[M moments] checked {cnt} moments; max rel discrepancy {mp.nstr(worst, 5)}")
    return worst < 1e-12


if __name__ == "__main__":
    ok = check_K() & check_M() & check_G()
    print("ALL OK" if ok else "FAILURE")
