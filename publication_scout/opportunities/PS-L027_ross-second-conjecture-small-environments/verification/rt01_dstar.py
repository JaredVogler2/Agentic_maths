"""RT01: independent threshold d* for K(t)=e^{-dt}cos t: Var(F_bar_c) non-monotone iff max_c D(c) > 0,
D(c) = Re[ c(e^{zc}+1)/z - 2(e^{zc}-1)/z^2 ], z = -d + i.  Bisection on d with a fine c-grid + local maximisation."""
import mpmath as mp
mp.mp.dps = 30
def D(c, d):
    z = mp.mpc(-d, 1); e = mp.exp(z*c); return mp.re(c*(e+1)/z - 2*(e-1)/z**2)
def maxD(d):
    best = (-mp.inf, None)
    for j in range(1, 1201):
        c = mp.mpf(j)/20; v = D(c, d)
        if v > best[0]: best = (v, c)
    c0 = best[1]
    try:
        cm = mp.findroot(lambda c: mp.diff(lambda t: D(t, d), c), c0); v = max(best[0], D(cm, d))
    except Exception: v = best[0]
    return v
lo, hi = mp.mpf('0.10'), mp.mpf('0.16')
assert maxD(lo) > 0 and maxD(hi) <= 0
for _ in range(40):
    mid = (lo+hi)/2
    if maxD(mid) > 0: lo = mid
    else: hi = mid
print("d* in [", mp.nstr(lo, 10), ",", mp.nstr(hi, 10), "]")
for m in (22, 23, 24, 25):
    print(m, "tan(pi/m) =", mp.nstr(mp.tan(mp.pi/m), 8), "< d*:", mp.tan(mp.pi/m) < lo)
print("CHECKED: 40 bisection steps x 1200-point grid")
