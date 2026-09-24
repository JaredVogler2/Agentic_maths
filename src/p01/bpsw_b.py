"""P01 exact BPSW verifier -- implementation B (independent of bpsw_a.py).

Same mathematical definition as bpsw_a.py (strong base-2 test + strong Lucas test
with Selfridge Method A), computed with deliberately different algorithms:

  * Jacobi symbol: binary (Stein-style) algorithm working on (a, n) with
    explicit sign bookkeeping, no use of a % n reduction loop of reciprocity form.
  * Perfect-square test: Newton iteration written out here (no math.isqrt).
  * Strong base-2 test: every quantity 2^(d*2^r) mod n is computed by its own
    modular exponentiation (no repeated squaring chain shared between checks).
  * Lucas sequences: 2x2 matrix power  M^k, M = [[P, -Q], [1, 0]], which gives
      M^k = [[U_(k+1), -Q U_k], [U_k, -Q U_(k-1)]],
    and V_k = 2 U_(k+1) - P U_k.  Each V_(d*2^r) is computed from its own matrix
    power (no V-doubling recurrence).

Pure Python ints; no third-party code.
"""


def jacobi_binary(a: int, n: int) -> int:
    if n <= 0 or n % 2 == 0:
        raise ValueError("n must be odd and positive")
    a %= n
    sign = 1
    while a:
        # strip factors of 2 from a
        tz = (a & -a).bit_length() - 1
        a >>= tz
        if tz & 1 and (n & 7) in (3, 5):
            sign = -sign
        # now a odd; make a <= n by swapping (reciprocity)
        if a < n:
            if (a & 3) == 3 and (n & 3) == 3:
                sign = -sign
            a, n = n, a
        a -= n  # a, n both odd -> a - n even (or 0)
    return sign if n == 1 else 0


def is_square_newton(n: int) -> bool:
    if n < 0:
        return False
    if n < 2:
        return True
    x = 1 << ((n.bit_length() + 1) // 2)  # x >= sqrt(n)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            break
        x = y
    return x * x == n


def strong_base2(n: int) -> bool:
    s = 0
    while ((n - 1) >> s) & 1 == 0:
        s += 1
    d = (n - 1) >> s
    if pow(2, d, n) == 1:
        return True
    return any(pow(2, d << r, n) == n - 1 for r in range(s))


def selfridge_D(n: int):
    """First D in 5,-7,9,-11,... with (D/n) = -1; None means reject n."""
    if is_square_newton(n):
        return None
    k = 0
    while True:
        D = (2 * k + 5) * (1 if k % 2 == 0 else -1)
        j = jacobi_binary(D, n)
        if j == -1:
            return D
        if j == 0 and abs(D) != n:
            return None
        k += 1


def _matmul(A, B, n):
    return (
        ((A[0] * B[0] + A[1] * B[2]) % n, (A[0] * B[1] + A[1] * B[3]) % n,
         (A[2] * B[0] + A[3] * B[2]) % n, (A[2] * B[1] + A[3] * B[3]) % n)
    )


def _matpow(M, k, n):
    R = (1 % n, 0, 0, 1 % n)
    while k:
        if k & 1:
            R = _matmul(R, M, n)
        M = _matmul(M, M, n)
        k >>= 1
    return R


def lucas_U_V(k: int, P: int, Q: int, n: int):
    """(U_k mod n, V_k mod n) via the companion-matrix power."""
    M = (P % n, (-Q) % n, 1 % n, 0)
    R = _matpow(M, k, n)
    U_k1, U_k = R[0], R[2]
    return U_k, (2 * U_k1 - P * U_k) % n


def strong_lucas(n: int) -> bool:
    D = selfridge_D(n)
    if D is None:
        return False
    P, Q = 1, (1 - D) // 4
    s = 0
    while ((n + 1) >> s) & 1 == 0:
        s += 1
    d = (n + 1) >> s
    U, V = lucas_U_V(d, P, Q, n)
    if U == 0 or V == 0:
        return True
    for r in range(1, s):
        _, Vr = lucas_U_V(d << r, P, Q, n)
        if Vr == 0:
            return True
    return False


def bpsw(n: int) -> bool:
    if n < 64:
        return n in {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61}
    if n & 1 == 0:
        return False
    return strong_base2(n) and strong_lucas(n)


if __name__ == "__main__":
    import sys
    for arg in sys.argv[1:]:
        m = int(arg)
        print(m, strong_base2(m) if m & 1 else None, strong_lucas(m) if m & 1 else None, bpsw(m))
