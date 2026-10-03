"""Red-team replication for PS-A02: rigorous two-sided bounds on E[W^k] (steady state) WITHOUT Wiener-Hopf roots.

Written from the model statement only (before reading project code).

Method.
  * All atoms are rational, so with L = lcm of atom denominators, L*X (X = V - U) is integer valued and
    W_n = (W_{n-1} + X)^+ lives on (1/L) Z_{>=0}.
  * p_n = law of L*W_n.  q_n = integer vector with q_n(i) <= 2^P p_n(i) for every i (directed rounding):
        q_{n+1} = floor( trunc_K( collapse(q_n * a) ) / D ),
    where a_j = D P(LX = j) are integers, collapse moves mass at negative indices to index 0 and trunc_K drops
    indices > K (dropping mass only lowers).  Positivity of the Lindley operator gives the invariant by induction.
  * Lower bound:  E[W^k] >= E[W_N^k] >= sum_i q_N(i) (i/L)^k / 2^P   (W_n increases stochastically in n,
    since W_n =_d max_{0<=m<=n} S_m for the random walk S).
  * Upper bound:  E[W_N^k] <= sum_i q_N(i)(i/L)^k/2^P + delta_N * xmax_N^k, where delta_N = 1 - sum q_N/2^P is
    the (exactly known) missing mass and xmax_N = N * max(X^+) bounds the support of W_N; and
        E[W^k] - E[W_N^k] <= E[((sup_{m>N} S_m)^+)^k] <= (k/(e*theta))^k * phi(theta)^(N+1) * gamma/(gamma-theta)
    for 0 < theta < gamma with phi(gamma) <= 1 (phi(t) = E exp(t X)); gamma/(gamma-theta) bounds E exp(theta W)
    through Kingman's inequality P(W >= x) <= exp(-gamma x) (Doob's maximal inequality for exp(gamma S_m)).
  * The transcendental factors (exp) are evaluated in Arb ball arithmetic (python-flint) and only certified
    endpoints are used; everything else is exact integer/rational arithmetic.
"""
import time
from fractions import Fraction as Q
from math import lcm
import mpmath as mp
from flint import fmpz_poly, arb, ctx

from rt_transient import increment_law, EWk_iter

ctx.prec = 256


def A(r):
    """Fraction -> arb ball containing it."""
    r = Q(r)
    return arb(r.numerator) / arb(r.denominator)


def lattice_setup(F, G):
    X = increment_law(F, G)
    Lden = 1
    for x in list(F) + list(G):
        Lden = lcm(Lden, Q(x).denominator)
    D = 1
    for p in X.values():
        D = lcm(D, p.denominator)
    js = {x: x * Lden for x in X}
    assert all(j.denominator == 1 for j in js.values())
    jmin, jmax = int(min(js.values())), int(max(js.values()))
    coeffs = [0] * (jmax - jmin + 1)
    for x, p in X.items():
        c = p * D
        assert c.denominator == 1
        coeffs[int(js[x]) - jmin] += int(c)
    assert sum(coeffs) == D
    return X, Lden, D, jmin, jmax, fmpz_poly(coeffs)


def iterate(F, G, N, P, K, checkpoints=()):
    """q_n for n in checkpoints and n = N (fmpz_poly, coefficient i <-> W = i/L), q_0 = 2^P at index 0."""
    X, Lden, D, jmin, jmax, a = lattice_setup(F, G)
    q = fmpz_poly([2 ** P])
    out = {}
    shift = -jmin
    for n in range(1, N + 1):
        r = q * a                       # coefficient i of r <-> lattice point i - shift
        if shift > 0:
            s = r.truncate(shift)(1)    # total of all entries with a negative lattice point
            r = r.right_shift(shift) + s
        r = r.truncate(K + 1)
        q = r // D                      # coefficientwise floor division (all entries are >= 0)
        if n in checkpoints:
            out[n] = q
    out[N] = q
    return out, (X, Lden, D, jmin, jmax)


def power_sums(q, k):
    """[sum_i q(i) i^j for j = 0..k] exactly, via derivatives at 1 and Stirling numbers of the 2nd kind."""
    S2 = {(0, 0): 1}
    for j in range(1, k + 1):
        for m in range(0, j + 1):
            S2[(j, m)] = m * S2.get((j - 1, m), 0) + S2.get((j - 1, m - 1), 0)
    ders = [q]
    for _ in range(k):
        ders.append(ders[-1].derivative())
    fall = [int(d(1)) for d in ders]           # sum_i q(i) i(i-1)...(i-m+1)
    return [sum(S2.get((j, m), 0) * fall[m] for m in range(j + 1)) for j in range(k + 1)]


def phi_arb(X, theta):
    t = A(theta)
    s = arb(0)
    for x, p in X.items():
        s += A(p) * (t * A(x)).exp()
    return s


def find_gamma_theta(X):
    """Rational gamma slightly below the Cramer root (phi(gamma) <= 1 certified in Arb) and theta ~ argmin phi."""
    mp.mp.dps = 60
    xs = [(mp.mpf(x.numerator) / x.denominator, mp.mpf(p.numerator) / p.denominator) for x, p in X.items()]
    phi = lambda t: mp.fsum(p * mp.exp(t * x) for x, p in xs)
    dphi = lambda t: mp.fsum(p * x * mp.exp(t * x) for x, p in xs)
    assert dphi(0) < 0 and max(x for x, _ in xs) > 0
    hi = mp.mpf(1)
    while phi(hi) <= 1:
        hi *= 2
    lo = mp.mpf(0)
    while dphi(hi) <= 0 or True:          # bisection on phi - 1 over (argmin, hi)
        break
    a, b = mp.mpf(0), hi                   # argmin of phi by bisection on dphi
    for _ in range(250):
        m = (a + b) / 2
        if dphi(m) < 0:
            a = m
        else:
            b = m
    th = a
    a, b = th, hi                          # phi(th) < 1 < phi(hi)
    for _ in range(250):
        m = (a + b) / 2
        if phi(m) < 1:
            a = m
        else:
            b = m
    g = a
    gamma = Q(int(mp.floor(g * 10 ** 15)), 10 ** 15)
    theta = Q(int(mp.floor(th * 10 ** 15)), 10 ** 15)
    assert phi_arb(X, gamma).upper() <= 1, "phi(gamma) <= 1 not certified"
    assert 0 < theta < gamma
    return gamma, theta


def bounds(F, G, N, P, K, k=2, verbose=True, tag=""):
    """Certified enclosure [lo, up] (arb balls; use lo.lower(), up.upper()) of E[W^k]."""
    t0 = time.time()
    res, (X, Lden, D, jmin, jmax) = iterate(F, G, N, P, K)
    q = res[N]
    ps = power_sums(q, k)
    mass = Q(ps[0], 2 ** P)
    delta = 1 - mass
    assert delta >= 0
    lowerN = Q(ps[k], Lden ** k * 2 ** P)
    xmax = N * max(Q(0), max(X))
    upperN = lowerN + delta * xmax ** k
    gamma, theta = find_gamma_theta(X)
    ph = phi_arb(X, theta)
    assert ph.upper() < 1
    tail = (arb(k) / (A(theta) * arb(1).exp())) ** k * ph ** (N + 1) * A(gamma) / (A(gamma) - A(theta))
    lo = A(lowerN)
    up = A(upperN) + tail.upper()
    info = dict(N=N, P=P, K=K, L=Lden, D=D, support=q.length(), missing_mass=delta, lowerN=lowerN,
                upperN=upperN, gamma=gamma, theta=theta, phi_theta=ph, tail=tail, secs=time.time() - t0)
    if verbose:
        print("  %s N=%d P=%d K=%d L=%d D=%d support=%d missing mass=%.3e" % (tag, N, P, K, Lden, D,
              q.length(), float(delta)))
        print("  %s gamma=%.12f (phi(gamma)<=1 certified) theta=%.12f phi(theta)=%s" % (tag, float(gamma),
              float(theta), ph.str(12)))
        print("  %s E[W_N^%d] in [%.18f, +%.3e]; tail <= %s" % (tag, k, float(lowerN), float(upperN - lowerN),
              tail.upper().str(5)))
        print("  %s => E[W^%d] in [%s, %s]  (%.1fs)" % (tag, k, lo.lower().str(20, radius=False),
              up.upper().str(20, radius=False), time.time() - t0))
    return lo, up, info


def selftest():
    """Known answers: (1) fixed-point iteration vs exact Fractions for small n; (2)-(4) skip-free walks whose
    maxima are geometric, so E[W^k] is known in closed form."""
    from rt_laws import law
    ok = True
    F = law({0: Q(1, 5), Q(5, 4): Q(4, 5)}); G = law({0: Q(1, 5), Q(15, 16): Q(4, 5)})
    res, (X, Lden, D, jmin, jmax) = iterate(F, G, 6, 200, 10 ** 6, checkpoints=set(range(1, 7)))
    for n in range(1, 7):
        for k in (2, 3):
            ex = EWk_iter(F, G, n, k)
            ps = power_sums(res[n], k)
            lo = Q(ps[k], Lden ** k * 2 ** 200)
            miss = 1 - Q(ps[0], 2 ** 200)
            up = lo + miss * (n * max(X)) ** k
            good = lo <= ex <= up and float(up - lo) < 1e-40
            ok &= good
            print("   selftest vs exact Fractions n=%d k=%d: lo <= exact <= up: %s, width %.2e"
                  % (n, k, lo <= ex <= up, float(up - lo)))
    cases = [
        ("+-1 walk, P(+1)=1/3, E W^2 = 3", law({1: 1}), law({0: Q(2, 3), 2: Q(1, 3)}), 2, arb(3)),
        ("+-1 walk, P(+1)=1/3, E W^3 = 13", law({1: 1}), law({0: Q(2, 3), 2: Q(1, 3)}), 3, arb(13)),
        ("{+1,-2} walk, E W^2 = 1/(1-z)^2, z=(sqrt5-1)/2", law({2: 1}), law({0: Q(1, 2), 3: Q(1, 2)}), 2,
         1 / (1 - (arb(5).sqrt() - 1) / 2) ** 2),
    ]
    for name, F, G, k, exact in cases:
        lo, up, _ = bounds(F, G, 600, 200, 6000, k, verbose=False)
        good = bool(lo.lower() <= exact.lower()) and bool(exact.upper() <= up.upper())
        wid = (up.upper() - lo.lower())
        print("   selftest %s: exact %s in [%s, %s] (width %s): %s" % (name, exact.str(15),
              lo.lower().str(15, radius=False), up.upper().str(15, radius=False), wid.str(3, radius=False), good))
        ok &= good
    print("   SELFTEST PASSED:", ok)
    return ok


if __name__ == "__main__":
    selftest()
