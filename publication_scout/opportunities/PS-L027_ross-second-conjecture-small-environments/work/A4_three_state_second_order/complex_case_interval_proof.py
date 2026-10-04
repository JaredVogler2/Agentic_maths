"""Computer-assisted proof (draft) of the complex-pair case of F07.

Setting: K(t) = e^{-dt}(cos t + T sin t), t >= 0, d >= sqrt(3), |T| <= d (Bochner; see complex_mode.py).
Claim: D(c) = int_0^c (2v - c) K(v) dv <= 0 for every c > 0.

Reduction. D is linear in T, so it suffices to treat T = +d and T = -d. With s = 1/d in (0, 1/sqrt3] and x = d c:
   D(c) = d^{-2} * G_pm(x, s),   G_pm = Re j +/- (Im j)/s,
   j(x,s) = x (e^w + 1)/u - 2 (e^w - 1)/u^2,   u = -1 + i s,   w = x u,
written below in real form with S/s = x sinc(x s) (no singularity at s = 0, which is the d = infinity limit).
Region A (x <= 9/5): K is nonincreasing on [0, c] (T = d: K' = -(1+d^2) e^{-dt} sin t <= 0 on [0, pi];
   T = -d: K' <= 0 on [0, 2 arctan(1/d)] and d * 2 arctan(1/d) >= 2 sqrt3 pi/6 = 1.8138 > 9/5), and the pairing
   identity D(c) = int_0^{c/2} (2v - c)(K(v) - K(c - v)) dv (Shmalo Prop. 7.3) gives D(c) <= 0. Analytic.
Region B (9/5 <= x <= 20, 0 <= s <= 1/sqrt3): arb interval branch-and-bound: every box must have G_pm upper bound < 0.
Region C (x >= 20): explicit bound: the e^{-x}-free parts are G_-^0 = -2/(1+s^2) <= -3/2 and
   G_+^0 = -2x/(1+s^2) + (6 - 2 s^2)/(1+s^2)^2 <= -30 + 6 < 0, while every e^{-x} part is bounded in absolute value by
   e^{-x} (2x^2 + 4x + 12) <= e^{-20}*892 < 2e-6 for x >= 20 (each |cos|,|sin| <= 1, |S/s| <= x, s <= 1, 1+s^2 >= 1).
   Checked below with exact rationals / arb at x = 20 plus monotonicity of e^{-x} p(x) for x >= 20.
"""
from flint import arb, ctx
import sys
ctx.prec = 80


def G(x, s, sign):
    """x, s are arb balls; returns arb enclosure of G_sign(x, s)."""
    E = (-x).exp()
    C = (x * s).cos()
    S = (x * s).sin()
    Sdivs = x * (x * s).sinc()          # sin(xs)/s, regular at s = 0
    q = 1 + s * s
    Re1 = x * (-(E * C + 1) + s * E * S) / q
    Re2 = -2 * ((E * C - 1) * (1 - s * s) - 2 * s * E * S) / (q * q)
    Im1s = x * (-s * 0 - (E * C + 1) - E * Sdivs) / q          # Im1 / s
    Im2s = -2 * (2 * (E * C - 1) + (1 - s * s) * E * Sdivs) / (q * q)  # Im2 / s
    return (Re1 + Re2) + sign * (Im1s + Im2s)


def ball(lo, hi):
    lo = arb(lo); hi = arb(hi)
    return (lo + hi) / 2 + arb(0, 0) if False else arb((lo + hi) / 2, (hi - lo) / 2)


def check_region_B(sign, x0, x1, s1, max_boxes=2_000_000):
    stack = [(arb(x0), arb(x1), arb(0), s1)]
    done = 0; worst = None
    while stack:
        xl, xh, sl, sh = stack.pop()
        xb = arb((xl + xh) / 2, (xh - xl) / 2 * 1.0000001 + arb(0))
        sb = arb((sl + sh) / 2, (sh - sl) / 2 * 1.0000001 + arb(0))
        g = G(xb, sb, sign)
        if g < 0:
            done += 1
            up = g.mid() + g.rad()
            worst = up if worst is None or up > worst else worst
            continue
        if done + len(stack) > max_boxes:
            raise RuntimeError("box budget exceeded")
        # split the longer side (relative to its scale)
        if (xh - xl) > 4 * (sh - sl):
            xm = (xl + xh) / 2; stack += [(xl, xm, sl, sh), (xm, xh, sl, sh)]
        else:
            sm = (sl + sh) / 2; stack += [(xl, xh, sl, sm), (xl, xh, sm, sh)]
    return done, worst


if __name__ == "__main__":
    s1 = 1 / arb(3).sqrt()
    s1 = arb(s1.mid() + s1.rad() + arb("1e-20"))      # a rigorous upper end >= 1/sqrt(3)
    # Region A constant: d*2*arctan(1/d) is increasing in d; its value at d = sqrt3 must exceed 9/5
    d0 = arb(3).sqrt(); vA = d0 * 2 * (1 / d0).atan()
    print("Region A: 2 sqrt3 arctan(1/sqrt3) =", vA.str(12, radius=True), " > 9/5:", vA > arb(9) / 5)
    assert vA > arb(9) / 5
    total = 0
    for sign in (+1, -1):
        n, worst = check_region_B(sign, arb(9) / 5, arb(20), s1)
        total += n
        print(f"Region B, T = {'+' if sign > 0 else '-'}d: {n} boxes certified G < 0; largest upper bound {worst.str(6)}")
    # Region C at x = 20 (exponential remainder bound) -- exact interval check of the stated constants
    x = arb(20); rem = (-x).exp() * (2 * x * x + 4 * x + 12)
    print("Region C: e^-20 (2*400+80+12) =", rem.str(6), "< 2e-6:", rem < arb("2e-6"))
    assert rem < arb("2e-6")
    # p(x)e^{-x} decreasing for x >= 20: derivative e^{-x}(p'(x) - p(x)) = e^{-x}(-2x^2 + 0x - 8) < 0
    print(f"CHECKED: {total} boxes in region B (both signs of T); regions A and C by the stated bounds")
