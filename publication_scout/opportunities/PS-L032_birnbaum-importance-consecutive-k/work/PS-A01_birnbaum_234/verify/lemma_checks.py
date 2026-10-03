"""Rigorous interval-arithmetic checks of the ingredients of PROOF_DRAFT.md §2 for 3 <= k <= KMAX (default 60).
Not part of the proof (which covers every k >= 3); a guard against algebra slips.

Per k, using python-flint (Arb/Acb balls from rigorous root isolation of psi(y) = y^k - y^{k-1} - ... - 1):
  L2a  exactly one root outside the closed unit disc (phi, real, 1 < phi < 2); every other root has |y| < 1
  L2c  |y^k (2 - y) - 1| is tiny for every root (identity used in Lemma 4)
  L2e  real roots: phi only (k odd), phi and one negative root of modulus below every non-real root (k even)
  L2f  the non-phi roots of maximal modulus are one non-real conjugate pair, strictly above all other moduli
  L3   Binet coefficients C_j = y_j^k / psi'(y_j) are nonzero, C_1 > 0; check N(m) = sum_j C_j y_j^m for m = 0..2k
  L5   theta = -arg(2 - y*) in (0, pi/2) up to sign; sign of e(tk) certified for t = 2..TMAX by comparing the exact
       integer N(tk) with the ball C_1 phi^(tk); the first t >= 2 with e(tk) > 0 is reported.
Usage: python3 verify/lemma_checks.py [KMAX] [TMAX]"""
import sys
import flint
from flint import arb, acb, fmpz_poly

KMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 60
TMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 40


def Nseq(k, M):
    N = [2 ** m for m in range(min(k, M + 1))]
    for m in range(k, M + 1):
        N.append(sum(N[m - k:m]))
    return N


all_ok = True
print(" k | phi_k      | |y*|       | theta(rad) | pi/|theta| | first t>=2 with e(tk)>0 | signs t=2..%d" % TMAX)
for k in range(3, KMAX + 1):
    flint.ctx.prec = 64 + 3 * TMAX * k          # enough bits to separate N(tk) from C_1 phi^(tk)
    psi = fmpz_poly([-1] * k + [1])
    dpsi = psi.derivative()
    roots = [r for r, mult in psi.complex_roots()]
    assert len(roots) == k and all(m == 1 for _, m in psi.complex_roots())
    one = arb(1)
    outside = [r for r in roots if r.abs_lower() > one]
    inside = [r for r in roots if r.abs_upper() < one]
    ok = len(outside) == 1 and len(inside) == k - 1                                      # L2a
    phi_c = outside[0]
    ok &= phi_c.imag.contains(0) and phi_c.real > 1 and phi_c.real < 2
    phi = phi_c.real
    # L2c
    ok &= all(abs(r ** k * (2 - r) - 1).upper() < arb(2) ** (-flint.ctx.prec // 2) for r in roots)
    # L2e: real roots (imaginary ball contains 0) other than phi
    realish = [r for r in inside if r.imag.contains(0)]
    nonreal = [r for r in inside if not r.imag.contains(0)]
    if k % 2 == 1:
        ok &= len(realish) == 0
    else:
        ok &= len(realish) == 1 and realish[0].real < 0
        ok &= all(realish[0].abs_upper() < r.abs_lower() for r in nonreal)
    # L2f: maximal modulus pair
    srt = sorted(inside, key=lambda r: -float(r.abs_upper()))
    ystar, ybar = srt[0], srt[1]
    ok &= (not ystar.imag.contains(0)) and (ystar.conjugate() - ybar).abs_upper() < arb(2) ** (-100)
    ok &= all(ystar.abs_lower() > r.abs_upper() for r in srt[2:])
    # L3: Binet coefficients and reconstruction of N(0..2k)
    C = [r ** k / dpsi(r) for r in roots]
    ok &= all(not c.contains(0) for c in C)
    c1 = C[roots.index(phi_c)]
    ok &= c1.real > 0 and c1.imag.contains(0)
    N = Nseq(k, TMAX * k + 1)
    ok &= all(sum((c * r ** m for c, r in zip(C, roots)), acb(0)).contains(N[m]) for m in range(0, 2 * k + 1))
    # L5: theta and certified signs of e(tk)
    ys = ystar if ystar.imag > 0 else ystar.conjugate()
    theta = -(2 - ys).arg()
    ok &= abs(theta) < arb.pi() / 2 and not theta.contains(0)
    signs = []
    for t in range(2, TMAX + 1):
        main = c1.real * phi ** (t * k)
        if main < N[t * k]:
            signs.append('+')
        elif main > N[t * k]:
            signs.append('-')
        else:
            signs.append('?'); ok = False
    first = next((t for t, s in zip(range(2, TMAX + 1), signs) if s == '+'), None)
    all_ok &= ok
    print(f"{k:2d} | {float(phi):.8f} | {float(ystar.abs_upper()):.8f} | {float(theta):+.6f}  | {float(arb.pi() / abs(theta)):9.3f} |"
          f" {str(first):>23} | {''.join(signs)}{'' if ok else '   <-- CHECK FAILED'}")
print("ALL LEMMA CHECKS PASSED" if all_ok else "SOME CHECK FAILED")
