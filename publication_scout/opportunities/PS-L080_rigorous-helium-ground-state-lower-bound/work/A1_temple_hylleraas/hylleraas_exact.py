"""Exact (rational + ln2 + pi^2) Hylleraas-basis integrals for two-electron S states.

Coordinates: s = r1 + r2, t = r1 - r2, u = r12.  Volume element pi^2 (s^2 - t^2) u ds dt du over
0 <= u <= s, -u <= t <= u.  Basis phi = s^l t^m u^n exp(-kappa s), m even (exchange-symmetric).

For phi = P exp(-kappa s) with P a monomial, G := (s^2 - t^2) * (H phi) * exp(kappa s) is a Laurent
polynomial in (s, t, u) with u-exponent >= -1, where
  H = -(1/2)(Lap1 + Lap2) - Z/r1 - Z/r2 + ee/r12        (atomic units, infinite nuclear mass)
and (derived in the README of this folder, checked numerically by check_operator.py)
  D * (Lap1+Lap2) g = 2D(g_ss + g_tt + g_uu) + (4D/u) g_u + 8 s g_s - 8 t g_t
                      + (4s/u)(u^2 - t^2) g_su + (4t/u)(s^2 - u^2) g_tu ,     D = s^2 - t^2
  D * (-Z/r1 - Z/r2 + ee/r12) = -4 Z s + ee * D / u.

Polynomials are dicts {(p, q, r): Fraction}.  "Values" are triples (a, b, c) meaning a + b ln2 + c pi^2.
All integrals below omit the common factor pi^2 (it cancels in every ratio used).
"""
from fractions import Fraction as Fr
from math import factorial
from collections import defaultdict


def padd(A, B, scale=Fr(1)):
    C = defaultdict(Fr, A)
    for k, v in B.items():
        C[k] += scale * v
    return {k: v for k, v in C.items() if v != 0}


def pmul(A, B):
    C = defaultdict(Fr)
    for (a1, a2, a3), x in A.items():
        for (b1, b2, b3), y in B.items():
            C[(a1 + b1, a2 + b2, a3 + b3)] += x * y
    return {k: v for k, v in C.items() if v != 0}


def G_of_monomial(l, m, n, kappa, Z, ee=1):
    """Return G = D * (H phi) * exp(kappa s) for phi = s^l t^m u^n exp(-kappa s)."""
    k = Fr(kappa)
    Z = Fr(Z)
    ee = Fr(ee)
    G = defaultdict(Fr)

    def add(p, q, r, c):
        if c != 0:
            G[(p, q, r)] += c

    # D * Lap g, with g = s^l t^m u^n e^{-ks}; every derivative written as (monomial) * g / e^{-ks}
    # g_s = (l s^{-1} - k) g ; g_t = m t^{-1} g ; g_u = n u^{-1} g
    # g_ss = (l(l-1) s^-2 - 2kl s^-1 + k^2) g ; g_tt = m(m-1) t^-2 g ; g_uu = n(n-1) u^-2 g
    # g_su = (l s^-1 - k) n u^-1 g ; g_tu = m n t^-1 u^-1 g
    lap = defaultdict(Fr)

    def L(p, q, r, c):
        if c != 0:
            lap[(l + p, m + q, n + r)] += c

    # 2D(g_ss + g_tt + g_uu), D = s^2 - t^2
    for (dp, dq, dr, c) in [(-2, 0, 0, l * (l - 1)), (-1, 0, 0, -2 * k * l), (0, 0, 0, k * k),
                            (0, -2, 0, m * (m - 1)), (0, 0, -2, n * (n - 1))]:
        L(dp + 2, dq, dr, 2 * c)
        L(dp, dq + 2, dr, -2 * c)
    # (4D/u) g_u
    L(2, 0, -2, 4 * n)
    L(0, 2, -2, -4 * n)
    # 8 s g_s
    L(0, 0, 0, 8 * l)
    L(1, 0, 0, -8 * k)
    # -8 t g_t
    L(0, 0, 0, -8 * m)
    # (4s/u)(u^2 - t^2) g_su = 4 (s u - s t^2/u) (l/s - k) n/u g
    for (dp, dq, dr, c) in [(-1, 0, -1, l * n), (0, 0, -1, -k * n)]:
        L(dp + 1, dq, dr + 1, 4 * c)
        L(dp + 1, dq + 2, dr - 1, -4 * c)
    # (4t/u)(s^2 - u^2) g_tu = 4 (t s^2/u - t u) m n/(t u) g
    L(2, 0, -2, 4 * m * n)
    L(0, 0, 0, -4 * m * n)
    for key, c in lap.items():
        add(*key, -c / 2)
    # potential: (-4 Z s + ee (s^2 - t^2)/u) * P
    add(l + 1, m, n, -4 * Z)
    add(l + 2, m, n - 1, ee)
    add(l, m + 2, n - 1, -ee)
    return {kk: v for kk, v in G.items() if v != 0}


def M(p, q, r, kappa):
    """Int s^p t^q u^r e^{-2 kappa s} over the region (pi^2 omitted). Exact Fraction."""
    if q % 2 == 1:
        return Fr(0)
    assert q >= 0 and q + r + 2 > 0 and p + q + r + 2 >= 0, (p, q, r)
    N = p + q + r + 2
    return Fr(2, (q + 1) * (q + r + 2)) * Fr(factorial(N)) / (2 * Fr(kappa)) ** (N + 1)


def K(q, r):
    """K(q,r) = int_0^1 x^q/(1-x^2) int_x^1 y^r dy dx, q even >=0, r >= -1, as (rat, ln2, pi2)."""
    assert q % 2 == 0 and q >= 0 and r >= -1
    if r == -1:
        rat = -sum(Fr(1, j * j) for j in range(1, q, 2))
        return (rat, Fr(0), Fr(1, 8))
    if (r + 1) % 2 == 0:
        mm = (r + 1) // 2
        return (Fr(1, r + 1) * sum(Fr(1, q + 2 * j + 1) for j in range(mm)), Fr(0), Fr(0))
    mm = r // 2  # r + 1 = 2mm + 1
    rat = sum(Fr(1, q + 2 * j + 1) for j in range(mm))
    Nn = q + 2 * mm
    sgn = 1 if Nn % 2 == 0 else -1
    alt = sum(Fr((-1) ** (i + 1), i) for i in range(1, Nn + 1))
    # int_0^1 x^N/(1+x) dx = (-1)^N (ln2 - alt)
    rat += -sgn * alt
    return (Fr(1, r + 1) * rat, Fr(sgn, r + 1), Fr(0))


def Minv(p, q, r, kappa):
    """Int s^p t^q u^r e^{-2 kappa s}/(s^2 - t^2) over the region (pi^2 omitted), as triple."""
    if q % 2 == 1:
        return (Fr(0), Fr(0), Fr(0))
    N = p + q + r
    assert N >= 0, (p, q, r)
    f = 2 * Fr(factorial(N)) / (2 * Fr(kappa)) ** (N + 1)
    a, b, c = K(q, r)
    return (f * a, f * b, f * c)


def integrate(poly, kappa):
    return sum((c * M(p, q, r, kappa) for (p, q, r), c in poly.items()), Fr(0))


def integrate_inv(poly, kappa):
    A = B = C = Fr(0)
    for (p, q, r), c in poly.items():
        a, b, cc = Minv(p, q, r, kappa)
        A += c * a
        B += c * b
        C += c * cc
    return (A, B, C)


D_POLY = {(2, 0, 0): Fr(1), (0, 2, 0): Fr(-1)}


def basis(omega):
    out = []
    for l in range(omega + 1):
        for m in range(0, omega + 1 - l, 2):
            for n in range(omega + 1 - l - m):
                out.append((l, m, n))
    return out


def matrices(bas, kappa, Z, ee=1):
    """Exact S and H matrices (pi^2 omitted)."""
    P = [{b: Fr(1)} for b in bas]
    G = [G_of_monomial(*b, kappa, Z, ee) for b in bas]
    n = len(bas)
    S = [[None] * n for _ in range(n)]
    H = [[None] * n for _ in range(n)]
    U1 = {(0, 0, 1): Fr(1)}
    for i in range(n):
        for j in range(i, n):
            S[i][j] = S[j][i] = integrate(pmul(pmul(P[i], P[j]), pmul(D_POLY, U1)), kappa)
            hij = integrate(pmul(pmul(P[i], G[j]), U1), kappa)
            H[i][j] = hij
            if i != j:
                H[j][i] = integrate(pmul(pmul(P[j], G[i]), U1), kappa)
    return S, H, G


def psi_moments(bas, coeffs, kappa, Z, ee=1):
    """For psi = sum c_i phi_i (c_i Fractions): returns exact <psi|psi>, <psi|H|psi>,
    and <H psi|H psi> as a triple (rat, ln2, pi2); pi^2 factor omitted throughout."""
    P = {}
    G = {}
    for b, c in zip(bas, coeffs):
        if c == 0:
            continue
        P = padd(P, {b: Fr(1)}, c)
        G = padd(G, G_of_monomial(*b, kappa, Z, ee), c)
    U1 = {(0, 0, 1): Fr(1)}
    nrm = integrate(pmul(pmul(P, P), pmul(D_POLY, U1)), kappa)
    hexp = integrate(pmul(pmul(P, G), U1), kappa)
    h2 = integrate_inv(pmul(pmul(G, G), U1), kappa)
    return nrm, hexp, h2
