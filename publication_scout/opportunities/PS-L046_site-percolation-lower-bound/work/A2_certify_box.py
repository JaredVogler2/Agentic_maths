"""A2: exact-rational certification of the A1 box method at a rational p.

1. float fixed point of the monotone box iteration at p;
2. inflate every endpoint outward by a relative factor (1 +- eps), convert to exact Fractions -> candidate boxes B;
3. verify in exact rational arithmetic: (i) the root/prior beliefs lie in B; (ii) one PURE step maps B into B
   (post-fixed point => by induction on the exploration tree every reachable belief lies in B);
4. verify in exact rational arithmetic that, at every corner of the parent box and for every non-trivial up-set of
   {0,1}^3, the children law dominates pi_{1-p}; plus the root step on {0,1}^4.
Usage: python3 A2_certify_box.py NUM DEN [eps]   (certifies p_c^site(Z^2) >= 1 - NUM/DEN)
"""
import sys
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from A1_tree_bp_box import Model, hull, contains, child_law_check, root_check, point, UPS3


def to_frac_box(box, eps):
    out = []
    for i, (a, b) in enumerate(box):
        if i == 3:
            out.append([F(1), F(1)])
            continue
        lo = F(a) * (1 - eps) if a > 0 else F(0)
        hi = F(b) * (1 + eps)
        out.append([lo, hi])
    return out


def certify(num, den, eps=F(1, 10 ** 6)):
    p = F(num, den)
    mf = Model(float(p))
    its = mf.iterate(n=500, tol=1e-15)
    m = Model(p)  # exact model
    m.U = {k: to_frac_box(v, eps) for k, v in mf.U.items()}
    m.D = {k: to_frac_box(v, eps) for k, v in mf.D.items()}
    m.DR = {k: to_frac_box(v, eps) for k, v in mf.DR.items()}
    # epsilon-inflation loop (exact arithmetic, outward rounding to denominator 2^64):
    # B <- outward(hull(B, step(B)) inflated by eps) until a pure step maps B into B
    import math
    DEN = 2 ** 64
    def rnd(box):
        return [[F(math.floor(a * DEN), DEN), F(math.ceil(b * DEN), DEN)] if i < 3 else [F(1), F(1)]
                for i, (a, b) in enumerate(box)]
    def infl(box):
        return rnd([[a * (1 - eps), b * (1 + eps)] if i < 3 else [a, b] for i, (a, b) in enumerate(box)])
    def widen(big, img):
        # coordinates where img sticks out of big are pushed out by 3x the excess (outward rounded)
        out = []
        for i in range(4):
            a, b = big[i]
            c, d = img[i]
            lo = a if c >= a else c - 3 * (a - c)
            hi = b if d <= b else d + 3 * (d - b)
            out.append([max(lo, F(0)), hi])
        return rnd(out)
    for rounds in range(1, 200):
        U, D, DR = m.step(pure=True)
        if all(contains(m.U[k], U[k]) for k in U) and all(contains(m.D[k], D[k]) for k in D) \
                and all(contains(m.DR[k], DR[k]) for k in DR):
            break
        m.U = {k: widen(m.U[k], U[k]) for k in U}
        m.D = {k: widen(m.D[k], D[k]) for k in D}
        m.DR = {k: widen(m.DR[k], DR[k]) for k in DR}
    print(f'  epsilon-inflation rounds: {rounds}')
    nchk = 0
    ok = True
    # (i) base beliefs
    for k in 'Mm':
        ok &= contains(m.U[k], m.prior); nchk += 1
    # (ii) pure step maps B into B
    U, D, DR = m.step(pure=True)
    for k in U:
        ok &= contains(m.U[k], U[k]); nchk += 1
    for k in D:
        ok &= contains(m.D[k], D[k]); nchk += 1
    for k in DR:
        ok &= contains(m.DR[k], DR[k]); nchk += 1
    assert len(U) == 2 and len(D) == 4 and len(DR) == 2
    print(f'p = {num}/{den}: float iterations {its}; containment checks {nchk}, all contained: {ok}')
    # (iii) domination at the selected vertex
    ndom = 0
    worst = None
    for ctype in 'Mm':
        hb = hull(m.parent_boxes(ctype))
        w, n = child_law_check(p, hb, ctype)
        ndom += n
        if worst is None or w[0] < worst[0]:
            worst = w
    rw, n = root_check(p)
    ndom += n
    print(f'  domination inequalities checked (exact): {ndom}; min slack {float(worst[0]):.6e}; root slack {float(rw):.6e}')
    good = ok and worst[0] > 0 and rw > 0
    print(f'  CERTIFIED p_c^site(Z^2) >= 1 - {num}/{den} = {float(1 - p):.6f}: {good}')
    return good


if __name__ == '__main__':
    num, den = int(sys.argv[1]), int(sys.argv[2])
    eps = F(sys.argv[3]) if len(sys.argv) > 3 else F(1, 10 ** 6)
    certify(num, den, eps)
