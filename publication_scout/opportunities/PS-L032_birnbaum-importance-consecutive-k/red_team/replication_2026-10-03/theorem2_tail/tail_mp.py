"""Independent re-derivation of the Theorem-2 tail bound (PS-L032), WITHOUT python-flint/Arb.
Roots: numpy seeds -> mpmath Newton refinement -> rigorous enclosure by Smith's theorem evaluated in
mpmath.iv (real interval) arithmetic with a hand-written rectangular complex-interval layer.
phi: enclosed by exact-integer sign change of psi at rationals.
Binet coefficient via the closed form C(y) = y(y-1)/((k+1)y-2k)  (from Phi'(y)=(y-1)psi'(y), not y^k/psi'(y)).
Bound (own derivation): with a=e(i-1), b=e(n-i), c=e(j-1), d=e(n-j),
  Delta = a+b+ab-c-d-cd <= -c + |a|+|b|+|a||b|+|d|(1+|c|).
Two envelopes: (A) |e(m)|<=D r^m (the project's), (B) |e(m)|<=sum_j |d_j| |y_j/phi|^m (tighter).
Outputs one JSON line per k with N'_A, N'_B, t*, margins.
Usage: python3 tail_mp.py KMIN KMAX"""
import sys, json
import numpy as np
import mpmath
from mpmath import mp, iv, mpf, mpc
from fractions import Fraction

def Nseq(k, M):
    N = [2**m for m in range(min(k, M+1))]
    for m in range(k, M+1):
        N.append(sum(N[m-k:m]))
    return N

class CI:  # rectangular complex interval
    def __init__(s, re, im): s.re, s.im = re, im
    def __add__(s, o): o = cast(o); return CI(s.re+o.re, s.im+o.im)
    __radd__ = __add__
    def __sub__(s, o): o = cast(o); return CI(s.re-o.re, s.im-o.im)
    def __rsub__(s, o): return cast(o) - s
    def __mul__(s, o): o = cast(o); return CI(s.re*o.re - s.im*o.im, s.re*o.im + s.im*o.re)
    __rmul__ = __mul__
    def abs2(s): return s.re**2 + s.im**2
    def absv(s): return iv.sqrt(s.abs2())
    def __truediv__(s, o):
        o = cast(o); den = o.abs2()
        return CI((s.re*o.re + s.im*o.im)/den, (s.im*o.re - s.re*o.im)/den)
    def __pow__(s, n):
        r = CI(iv.mpf(1), iv.mpf(0)); b = s
        while n:
            if n & 1: r = r*b
            b = b*b; n >>= 1
        return r

def cast(x):
    if isinstance(x, CI): return x
    if isinstance(x, (int, Fraction)):
        x = iv.mpf(x) if isinstance(x, int) else iv.mpf(x.numerator)/x.denominator
        return CI(x, iv.mpf(0))
    return CI(iv.mpf(x), iv.mpf(0))

def lo(x): return x.a
def hi(x): return x.b

def psi_int(k, num, den):  # den^k * psi(num/den), exact integer
    return num**k - sum(num**e * den**(k-e) for e in range(k))

def run(k):
    N = Nseq(k, 60*k*k)
    # adaptive precision for e(tk) sign certification
    for dps in (60 + 12*k, 120 + 30*k, 300 + 60*k):
        mp.dps = dps + 30; iv.dps = dps
        coeffs = [1] + [-1]*k
        seeds = np.roots(coeffs)
        f = lambda z: mpmath.polyval(coeffs, z)
        fp = lambda z: mpmath.polyval([c*(k-i) for i, c in enumerate(coeffs[:-1])], z)
        Z = []
        for s in seeds:
            z = mpc(complex(s))
            for _ in range(200):
                dz = f(z)/fp(z); z -= dz
                if abs(dz) < mpf(10)**(-(dps+20)): break
            Z.append(z)
        # Smith's theorem enclosure, interval-evaluated
        ZI = [CI(iv.mpf(z.real), iv.mpf(z.imag)) for z in Z]
        rad = []
        for a, za in enumerate(ZI):
            pv = cast(0)
            for c in coeffs: pv = pv*za + c
            prod = cast(1)
            for b, zb in enumerate(ZI):
                if b != a: prod = prod*(za - zb)
            rad.append(hi(k * pv.absv() / prod.absv()))
        # disjointness of disks
        for a in range(k):
            for b in range(a+1, k):
                dist = (ZI[a]-ZI[b]).absv()
                assert lo(dist) > rad[a] + rad[b], "Smith disks overlap"
        # identify phi (the root with |z|>1); enclose it also by exact sign change
        ia = max(range(k), key=lambda a: abs(Z[a]))
        assert all(hi(ZI[a].absv()) + rad[a] < 1 for a in range(k) if a != ia), "non-phi root not inside unit circle"
        q = 10**(dps)
        num_lo = int(mpmath.floor(Z[ia].real*q)) - 1; num_hi = num_lo + 3
        assert psi_int(k, num_lo, q) < 0 < psi_int(k, num_hi, q), "phi sign change failed"
        phi = iv.mpf([(iv.mpf(num_lo)/q).a, (iv.mpf(num_hi)/q).b])  # outward-rounded enclosure of phi
        C1 = phi*(phi-1)/((k+1)*phi - 2*k)
        assert lo(C1) > 0
        dabs, mods = [], []
        for a in range(k):
            if a == ia: continue
            R = rad[a]
            Y = CI(ZI[a].re + iv.mpf([-R, R]), ZI[a].im + iv.mpf([-R, R]))
            Cj = Y*(Y-1)/((k+1)*Y - 2*k)
            dabs.append(Cj.absv()/C1)
            mods.append(Y.absv()/phi)
        D = sum(dabs, iv.mpf(0)); D_up = iv.mpf(hi(D))
        r_up = iv.mpf(max(hi(m) for m in mods))
        # sanity: Binet reproduces N(m) for m<=3k (numerically)
        for m in range(0, 3*k):
            val = sum(z**k/fp(z) * z**m for z in Z)
            assert abs(val.real - N[m]) < mpf(10)**(-10) * max(1, N[m]), ("Binet check", m)
        # t*: smallest t>=2 with e(tk)>0 certified
        tstar = None; undecided = False
        for t in range(2, 60*k):
            e = iv.mpf(N[t*k])/(C1 * phi**(t*k)) - 1
            if lo(e) > 0: tstar, e_lo = t, iv.mpf(lo(e)); break
            if not hi(e) < 0: undecided = True; break
        if undecided: continue
        break
    else:
        raise RuntimeError("precision insufficient")
    j = tstar*k + 1
    def envA(m): return D_up * r_up**m
    def envB(m): return sum((dabs[a]*mods[a]**m for a in range(k-1)), iv.mpf(0))
    def bound(n, env):
        i = n//2
        A, Bb, AB = env(i-1), env(n-i), None
        return A + Bb + A*Bb + env(n-j)*(1 + env(j-1))
    def first(env):
        for n in range(2*j+3, 60*k*k):
            if hi(bound(n, env)) < lo(e_lo): return n
    NA, NB = first(envA), first(envB)
    # monotonicity check of the A-envelope over a range (B(n+1)<=B(n))
    mono_ok = all(hi(bound(n+1, envA)) <= hi(bound(n, envA)) * (1+mpf(10)**-(iv.dps-10)) for n in range(NA, NA+200))
    # margin at N'A
    marg = float(mpmath.log10(hi(bound(NA, envA)))) - float(mpmath.log10(lo(e_lo)))
    return dict(k=k, dps=iv.dps, t_star=tstar, j=j, N_prime_A=NA, N_prime_B=NB,
                D_up=float(hi(D)), r_up=float(r_up.b), e_lo=float(mpmath.log10(lo(e_lo))),
                log10_B_over_e_at_NA=marg, mono_ok=mono_ok, max_smith_rad_log10=float(mpmath.log10(max(rad))))

if __name__ == "__main__":
    for k in range(int(sys.argv[1]), int(sys.argv[2])+1):
        print(json.dumps(run(k)), flush=True)
