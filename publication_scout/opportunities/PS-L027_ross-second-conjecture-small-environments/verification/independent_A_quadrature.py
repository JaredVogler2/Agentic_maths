"""Independent recomputation (no shared code with work/) of the second-order light-traffic coefficient
   A(c) = int_0^1 (1-u) E[F(0) F(cu)] du      (unit deterministic service; Shmalo 2026 eq. (2.6))
directly from its definition: E[F(0)F(s)] = sum_i pi_i f_i (exp(sQ) f)_i, matrix exponential by mpmath.expm,
integral by mpmath.quad (tanh-sinh), 25 significant digits. Compared with the ball-arithmetic certificate
of work/A2_certify/certify_det_arb.py (closed form via Z^{-2}(Z-I+e^{-Z})). Negative controls included.
"""
import json, sys
import mpmath as mp

mp.mp.dps = 25


def env_cycle(m, eta, reversible=False):
    Q = mp.zeros(m, m)
    for i in range(m):
        for j in range(m):
            if i != j:
                Q[i, j] = mp.mpf(eta) / m
        if reversible:
            Q[i, (i + 1) % m] += mp.mpf(1) / 2; Q[i, (i - 1) % m] += mp.mpf(1) / 2
        else:
            Q[i, (i + 1) % m] += 1
    for i in range(m):
        Q[i, i] = -sum(Q[i, j] for j in range(m) if j != i)
    # rational f exactly as in the certificate: 2 + round(1e6 cos(2 pi j/m + pi/(2m)))/1e6
    f = [mp.mpf(2) + mp.nint(10 ** 6 * mp.cos(2 * mp.pi * j / m + mp.pi / (2 * m))) / 10 ** 6 for j in range(m)]
    return Q, f


def A(Q, f, c):
    m = Q.rows
    pi = [mp.mpf(1) / m] * m              # Q doubly stochastic (column sums 0) -> uniform invariant law
    for j in range(m):
        assert abs(sum(Q[i, j] for i in range(m))) < mp.mpf(10) ** -20
    fv = mp.matrix(f)
    def corr(u):
        E = mp.expm(Q * (c * u))
        v = E * fv
        return sum(pi[i] * f[i] * v[i] for i in range(m))
    return mp.quad(lambda u: (1 - u) * corr(u), mp.linspace(0, 1, 9))


if __name__ == "__main__":
    n_checked = 0
    Q, f = env_cycle(24, mp.mpf(1) / 10000)
    A1 = A(Q, f, mp.mpf(29)); A2 = A(Q, f, mp.mpf(152) / 5); D = A2 - A1; n_checked += 2
    print("cycle24 eta=1/10000: A(29) =", mp.nstr(A1, 20), " A(30.4) =", mp.nstr(A2, 20), " Delta =", mp.nstr(D, 15))
    cert = mp.mpf("1.012142245609679125813634e-5")
    assert abs(D - cert) < mp.mpf(10) ** -18, "disagrees with ball certificate"
    assert D > 0
    # negative control 1: reversible (symmetric) 24-cycle with the same f must have Delta < 0
    Qr, fr = env_cycle(24, 0, reversible=True)
    Dr = A(Qr, fr, mp.mpf(152) / 5) - A(Qr, fr, mp.mpf(29)); n_checked += 2
    print("NEG reversible cycle24: Delta =", mp.nstr(Dr, 10)); assert Dr < 0
    # negative control 2: directed 20-cycle (damping tan(pi/20)=0.158 > 0.1335): Delta<0 on a c-grid
    Q20, f20 = env_cycle(20, 0)
    s20 = mp.sin(2 * mp.pi / 20); cs = [mp.mpf(2) * mp.pi / s20 * (mp.mpf(80) + t) / 100 for t in range(0, 81, 16)]
    vals = [A(Q20, f20, c) for c in cs]; n_checked += len(cs)
    incr = [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]
    print("NEG cycle20: max successive increment on grid =", mp.nstr(max(incr), 5)); assert max(incr) < 0
    print(f"CHECKED {n_checked} coefficient evaluations; certificate value reproduced to < 1e-18")
