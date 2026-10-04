"""Certified enclosure [L, U] of the helium-like ground-state energy E0(Z) via
  * U = Rayleigh quotient of an explicit rational-coefficient Hylleraas trial function (exact rational), and
  * L = Temple lower bound  E0 >= eta - (<H^2> - eta^2)/(rho - eta),  valid whenever eta < rho <= mu_2(H),
    with rho = mu_2(H_0) = -(Z^2/2)(1 + 1/4), H_0 = H - 1/r12 (min-max comparison, 1/r12 >= 0).
<H^2> = ||H psi||^2 is computed exactly as a + b ln2 + c pi^2 (rationals) and evaluated in arb ball arithmetic.
The trial coefficients come from an (uncertified) Ritz solve; rigor does not depend on them.

usage: python3 temple_certify.py OMEGA KAPPA_NUM KAPPA_DEN [Z] [EE]
"""
import sys, json, time
from fractions import Fraction as Fr
from flint import arb, fmpq, fmpq_mat, arb_mat, ctx
from hylleraas_exact import basis, matrices, psi_moments


def ritz_vector(S, H, prec_bits=600, shift=None):
    n = len(S)
    ctx.prec = prec_bits
    Sq = fmpq_mat(n, n, [fmpq(x.numerator, x.denominator) for row in S for x in row])
    Hq = fmpq_mat(n, n, [fmpq(x.numerator, x.denominator) for row in H for x in row])
    Sa, Ha = arb_mat(Sq), arb_mat(Hq)
    x = arb_mat(n, 1, [1] * n)
    shift = Fr(shift) - Fr(1, 100)  # start strictly below the expected ground state
    lam = arb(fmpq(shift.numerator, shift.denominator))
    for it in range(60):
        A = Ha - lam * Sa
        y = A.solve(Sa * x, nonstop=True)
        # normalise and Rayleigh quotient using midpoints only (this step is not part of the certificate)
        y = arb_mat(n, 1, [arb(y[i, 0].mid()) for i in range(n)])
        num = (y.transpose() * Ha * y)[0, 0]
        den = (y.transpose() * Sa * y)[0, 0]
        rq = arb((num / den).mid())   # fixed-shift inverse iteration; rq is reported only
        big = max(abs(float(y[i, 0])) for i in range(n))
        x = arb_mat(n, 1, [arb((y[i, 0] / big).mid()) for i in range(n)])
    lam = rq
    # 45-digit decimal rationals of the high-precision vector (any rational vector gives a valid trial function)
    coeffs = [Fr(x[i, 0].mid().str(45, radius=False)) for i in range(n)]
    return coeffs, lam


def certify(omega, kappa, Z=2, ee=1, verbose=True):
    t0 = time.time()
    bas = basis(omega)
    S, H, _ = matrices(bas, kappa, Z, ee)
    t1 = time.time()
    coeffs, lam = ritz_vector(S, H, shift=(-(Z * Z) + Fr(5, 8) * Z - Fr(19, 100)) if ee else -(Z * Z))
    nrm, hexp, (a, b, c) = psi_moments(bas, coeffs, kappa, Z, ee)
    eta = hexp / nrm                                 # exact rational Rayleigh quotient = U
    rho = -Fr(Z * Z, 2) * (1 + Fr(1, 4))             # mu_2(H_0)
    assert eta < rho, "Temple condition eta < rho fails"
    ctx.prec = 256
    h2 = (arb(fmpq(a.numerator, a.denominator)) + arb(fmpq(b.numerator, b.denominator)) * arb(2).log()
          + arb(fmpq(c.numerator, c.denominator)) * arb.pi() ** 2) / arb(fmpq(nrm.numerator, nrm.denominator))
    etaa = arb(fmpq(eta.numerator, eta.denominator))
    var = h2 - etaa * etaa
    L = etaa - var / (arb(fmpq(rho.numerator, rho.denominator)) - etaa)
    out = dict(omega=omega, N=len(bas), kappa=str(kappa), Z=Z, ee=ee, rho=str(rho),
               U_eta=mpstr(etaa), variance=mpstr(var), L_temple=mpstr(L),
               width=mpstr(etaa - L), L_upper_end=float(L.upper()), U_float=float(etaa),
               ritz_float=float(lam), seconds=round(time.time() - t0, 1), matrix_seconds=round(t1 - t0, 1))
    if verbose:
        print(json.dumps(out))
    return out, (bas, coeffs, eta, (a, b, c), nrm)


def mpstr(x):
    return x.str(25, radius=True)


if __name__ == "__main__":
    omega = int(sys.argv[1])
    kappa = Fr(int(sys.argv[2]), int(sys.argv[3]))
    Z = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    ee = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    out, cert = certify(omega, kappa, Z, ee)
    bas, coeffs, eta, (a, b, c), nrm = cert
    fn = f"cert_Z{Z}_ee{ee}_w{omega}_k{kappa.numerator}_{kappa.denominator}.json"
    json.dump(dict(summary=out, basis=bas, coeffs=[str(x) for x in coeffs]), open(fn, "w"))
    print("wrote", fn)
