"""Exact Birnbaum importance for Lin/Con/k/n:F systems with i.i.d. component reliability p.
R(m) = 1 (m < k), R(k) = 1 - q^k, R(m) = R(m-1) - p q^k R(m-k-1) (m > k), q = 1 - p.
I_n(i) = (R(i-1) R(n-i) - R(n)) / q   (exact polynomial division).
Pattern tests: 'c' at p = 1/2 (exact rational); 'u' for all p in (0,1) via exact real-root isolation (flint)."""
import flint
from functools import lru_cache
P = flint.fmpz_poly([0, 1]); Q = flint.fmpz_poly([1, -1]); ONE = flint.fmpz_poly([1])
_R = {}
def R(m, k):
    key = (m, k)
    if key in _R: return _R[key]
    if m < k: r = ONE
    elif m == k: r = ONE - Q ** k
    else: r = R(m - 1, k) - P * Q ** k * R(m - k - 1, k)
    _R[key] = r; return r
_I = {}
def I(n, i, k):
    key = (n, i, k)
    if key in _I: return _I[key]
    num = R(i - 1, k) * R(n - i, k) - R(n, k)
    quo, rem = divmod(num, Q)
    assert rem == 0, "division by q not exact"
    _I[key] = quo; return quo
HALF = flint.fmpq(1, 2)
def at_half(poly):
    return sum(flint.fmpq(int(c)) * HALF ** e for e, c in enumerate(poly.coeffs()))
def more_c(n, k, i, j):
    """i >_c j : I_n(i) > I_n(j) at p = 1/2."""
    return at_half(I(n, i, k) - I(n, j, k)) > 0
X = flint.fmpz_poly([0, 1])
def _sign_var(coeffs):
    sg = [1 if c > 0 else -1 for c in coeffs if c != 0]
    return sum(1 for a, b in zip(sg, sg[1:]) if a != b)
def _count01(f):
    """exact number of distinct real roots of the squarefree integer polynomial f in the open interval (0,1)
    (Vincent-Collins-Akritas bisection with Descartes' rule of signs)."""
    d = f.degree()
    if d <= 0: return 0
    rev = flint.fmpz_poly(list(reversed(f.coeffs())))            # x^d f(1/x)
    T = rev(X + 1)                                                  # roots in (0,1) <-> positive roots of T
    V = _sign_var([int(c) for c in T.coeffs()])
    if V == 0: return 0
    if V == 1: return 1
    two_d = flint.fmpz(2) ** d
    left = f(X * flint.fmpz_poly([0, 1]) * 0 + X) if False else None  # placeholder (not used)
    # f_left(x) = 2^d f(x/2), f_right(x) = 2^d f((x+1)/2), built with integer coefficients
    cl = [int(c) * 2 ** (d - e) for e, c in enumerate(f.coeffs())]
    fl = flint.fmpz_poly(cl)                                        # = 2^d f(x/2)
    fr = fl(X + 1)                                                  # = 2^d f((x+1)/2)
    mid = 1 if sum(int(c) * 2 ** (d - e) for e, c in enumerate(f.coeffs())) == 0 else 0   # f(1/2) == 0 ?
    return _count01(fl) + _count01(fr) + mid
def roots_in_01(D):
    g = D.gcd(D.derivative())
    sf = D if g.degree() <= 0 else divmod(D, g)[0]
    return _count01(sf)
def more_u(n, k, i, j):
    """i >_u j : I_n(i) - I_n(j) > 0 for all p in (0,1). Returns (bool, info)."""
    D = I(n, i, k) - I(n, j, k)
    if D.is_zero(): return False, "identically zero"
    if at_half(D) <= 0: return False, "fails at p = 1/2"
    nr = roots_in_01(D)
    if nr == 0: return True, "no root in (0,1)"
    return False, f"{nr} distinct root(s) in (0,1)"
if __name__ == "__main__":
    # sanity: symmetry I(i) = I(n+1-i), Lemma 1 (v): k+2 >_u k+1 for n >= 2k+3 (proved in the literature)
    k, n = 4, 20
    assert all(I(n, i, k) == I(n, n + 1 - i, k) for i in range(1, n + 1))
    print("symmetry ok; Lemma 1(v) k+2 >_u k+1 (k=4,n=20):", more_u(n, k, k + 2, k + 1))
    # Yao Example 1 (disproved 2.18): k=4, n=11, p=0.01: I(k+1)=0.0006810248 < I(n-2k)=0.0008673900
    import mpmath
    def ev(poly, x): return sum(int(c) * mpmath.mpf(x) ** e for e, c in enumerate(poly.coeffs()))
    print("Example 1 check:", ev(I(11, 5, 4), '0.01'), ev(I(11, 3, 4), '0.01'))
    print("Example 3 check (k=14,n=92,p=0.03): I(3k)=", ev(I(92, 42, 14), '0.03'), " I(3k+1)=", ev(I(92, 43, 14), '0.03'))
