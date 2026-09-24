"""P01 exact BPSW verifier -- implementation A (pure Python ints, no libraries).

Definition implemented (standard Baillie-PSW, Baillie & Wagstaff 1980; Baillie,
Fiori & Wagstaff 2021, "Method A" parameter selection):

  n odd, n > 2.
  (1) strong probable prime to base 2:  n-1 = d*2^s, d odd;  pass iff
      2^d == 1 (mod n)  or  2^(d*2^r) == -1 (mod n) for some 0 <= r < s.
  (2) Selfridge Method A: if n is a perfect square, fail.  Otherwise take the
      first D in 5, -7, 9, -11, 13, -15, ... with Jacobi(D, n) = -1.
      If some earlier D has Jacobi(D, n) = 0 with |D| != n, n has the proper
      factor gcd(|D|, n) and fails.  P = 1, Q = (1 - D)/4.
  (3) strong Lucas probable prime with (P, Q, D):  n+1 = d*2^s, d odd;  pass iff
      U_d == 0 (mod n)  or  V_(d*2^r) == 0 (mod n) for some 0 <= r < s.

Lucas sequences are evaluated with the binary U/V doubling ladder:
  U_2k = U_k V_k,  V_2k = V_k^2 - 2 Q^k,
  U_(k+1) = (P U_k + V_k)/2,  V_(k+1) = (D U_k + P V_k)/2   (halving mod n).

The only primitives used are Python int arithmetic and the builtin pow(). This
file shares no code with bpsw_b.py or bpsw_c.c.
"""

from math import isqrt, gcd


def jacobi(a: int, n: int) -> int:
    """Jacobi symbol (a/n) for odd n > 0, by quadratic reciprocity (Cohen Alg. 1.4.10)."""
    if n <= 0 or n % 2 == 0:
        raise ValueError("n must be odd and positive")
    a %= n
    t = 1
    while a != 0:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            t = -t
        a %= n
    return t if n == 1 else 0


def is_strong_prp_base2(n: int) -> bool:
    if n < 3 or n % 2 == 0:
        raise ValueError("n must be odd and >= 3")
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    x = pow(2, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def selfridge_params(n: int):
    """Return (D, P, Q) by Selfridge Method A, or None if n must be rejected
    (perfect square, or a D with Jacobi 0 exposes a proper factor)."""
    if isqrt(n) ** 2 == n:
        return None
    D = 5
    while True:
        j = jacobi(D, n)
        if j == -1:
            return D, 1, (1 - D) // 4
        if j == 0 and abs(D) != n:
            return None  # gcd(|D|, n) is a proper factor of n (|D| < n here or n | D)
        D = -D - 2 if D > 0 else -D + 2


def _half(x: int, n: int) -> int:
    return (x // 2) if x % 2 == 0 else ((x + n) // 2)


def lucas_uv(k: int, P: int, Q: int, D: int, n: int):
    """Return (U_k, V_k, Q^k) mod n using the left-to-right U/V ladder."""
    U, V, Qk = 0, 2 % n, 1  # index 0
    for bit in bin(k)[2:]:
        # double
        U, V, Qk = U * V % n, (V * V - 2 * Qk) % n, Qk * Qk % n
        if bit == "1":
            U, V = _half((P * U + V) % n, n), _half((D * U + P * V) % n, n)
            Qk = Qk * Q % n
    return U, V, Qk


def is_strong_lucas_selfridge(n: int) -> bool:
    if n < 3 or n % 2 == 0:
        raise ValueError("n must be odd and >= 3")
    prm = selfridge_params(n)
    if prm is None:
        return False
    D, P, Q = prm
    # No separate gcd(n, Q) test: any odd prime r | gcd(n, Q) with Q = (1-D)/4
    # satisfies r < |D|, so +-r (or 9 when r = 3) occurs earlier in the D list,
    # gives Jacobi 0, and n was already rejected in selfridge_params.
    d, s = n + 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    U, V, Qk = lucas_uv(d, P, Q % n, D % n, n)
    if U == 0 or V == 0:
        return True
    for _ in range(s - 1):
        V = (V * V - 2 * Qk) % n
        Qk = Qk * Qk % n
        if V == 0:
            return True
    return False


def small_is_prime(n: int) -> bool:
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def is_bpsw_prp(n: int) -> bool:
    """True iff n passes BPSW (strong base 2 + strong Lucas, Selfridge Method A).
    Even n and n < 3 are handled directly; n < 64 falls back to trial division."""
    if n < 64:
        return small_is_prime(n)
    if n % 2 == 0:
        return False
    return is_strong_prp_base2(n) and is_strong_lucas_selfridge(n)


def component_report(n: int) -> dict:
    """Diagnostic breakdown (odd n >= 3)."""
    prm = selfridge_params(n)
    return {
        "n": str(n),
        "strong_base2": is_strong_prp_base2(n),
        "selfridge": None if prm is None else {"D": prm[0], "P": prm[1], "Q": prm[2]},
        "strong_lucas": is_strong_lucas_selfridge(n),
    }


if __name__ == "__main__":
    import sys
    for arg in sys.argv[1:]:
        m = int(arg)
        print(m, component_report(m) if m % 2 else "even", is_bpsw_prp(m))
