"""Variance-aware trial function: maximise the single-vector Temple bound over the Hylleraas span.
The maximiser solves the Lehmann pencil (H - rho S) x = mu B x, B = W - 2 rho H + rho^2 S (most negative mu),
and the bound for that vector equals rho + 1/mu.  The pencil is solved numerically (not part of the certificate);
the resulting rational vector is then certified EXACTLY by the same single-vector Temple routine as temple_certify.py.
usage: python3 lehmann_vector.py OMEGA KAPPA_NUM KAPPA_DEN [Z]
"""
import sys, json, time
from fractions import Fraction as Fr
from flint import arb, fmpq, arb_mat, ctx
from hylleraas_exact import basis, matrices, psi_moments, pmul, integrate_inv


def q2a(x):
    return arb(fmpq(x.numerator, x.denominator))


def main(omega, kappa, Z=2):
    t0 = time.time()
    bas = basis(omega)
    n = len(bas)
    S, H, G = matrices(bas, kappa, Z, 1)
    ctx.prec = 700
    L2, PI2 = arb(2).log(), arb.pi() ** 2
    U1 = {(0, 0, 1): Fr(1)}
    W = [[None] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            a, b, c = integrate_inv(pmul(pmul(G[i], G[j]), U1), kappa)
            W[i][j] = W[j][i] = q2a(a) + q2a(b) * L2 + q2a(c) * PI2
    rho = -Fr(Z * Z, 2) * Fr(5, 4)
    r = q2a(rho)
    A = arb_mat(n, n, [q2a(H[i][j]) - r * q2a(S[i][j]) for i in range(n) for j in range(n)])
    B = arb_mat(n, n, [W[i][j] - 2 * r * q2a(H[i][j]) + r * r * q2a(S[i][j]) for i in range(n) for j in range(n)])
    A = arb_mat(n, n, [arb(A[i, j].mid()) for i in range(n) for j in range(n)])
    B = arb_mat(n, n, [arb(B[i, j].mid()) for i in range(n) for j in range(n)])
    sigma = arb(-2.49) * (arb(4) / (Z * Z)) ** 0  # shift below the most negative mu (He: mu1 ~ -2.477)
    x = arb_mat(n, 1, [1] * n)
    M = A - sigma * B
    for it in range(40):
        y = M.solve(B * x, nonstop=True)
        big = max(abs(float(y[i, 0])) for i in range(n))
        x = arb_mat(n, 1, [arb((y[i, 0] / big).mid()) for i in range(n)])
    mu = ((x.transpose() * A * x)[0, 0] / (x.transpose() * B * x)[0, 0])
    coeffs = [Fr(x[i, 0].mid().str(45, radius=False)) for i in range(n)]
    # exact certification of this single vector
    nrm, hexp, (a, b, c) = psi_moments(bas, coeffs, kappa, Z, 1)
    eta = hexp / nrm
    assert eta < rho
    ctx.prec = 256
    h2 = (q2a(a) + q2a(b) * arb(2).log() + q2a(c) * arb.pi() ** 2) / q2a(nrm)
    e = q2a(eta)
    var = h2 - e * e
    Lb = e - var / (q2a(rho) - e)
    out = dict(method="lehmann_vector+exact_temple", omega=omega, N=n, kappa=str(kappa), Z=Z, rho=str(rho),
               mu1_float=float(mu), pencil_bound_float=float(r + 1 / mu),
               eta_of_vector=e.str(25), variance=var.str(25), L_temple=Lb.str(25), L_upper_end=float(Lb.upper()),
               seconds=round(time.time() - t0, 1))
    print(json.dumps(out))
    json.dump(dict(summary=out, basis=bas, coeffs=[str(x) for x in coeffs]),
              open(f"lehmann_Z{Z}_w{omega}_k{kappa.numerator}_{kappa.denominator}.json", "w"))


if __name__ == "__main__":
    main(int(sys.argv[1]), Fr(int(sys.argv[2]), int(sys.argv[3])), int(sys.argv[4]) if len(sys.argv) > 4 else 2)
