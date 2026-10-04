"""F05 attack: try data/model variants to see whether 139.1 / 202.3 kW (Gautam et al.) can be reproduced. Float only."""
from rt_replicate import *
from fractions import Fraction as Fr
Pd, Qd, br = parse('case33bw_fetched.m'); nb = 33
def run(Pd, Qd, br, opened, vs=1.0):
    order = orient(nb, br, set(opened))
    S = {i: complex(float(Pd[i]), float(Qd[i])) for i in Pd}
    # sweep with slack voltage vs
    import numpy as np
    V = {i: complex(vs) for i in range(1, nb + 1)}
    for _ in range(500):
        I = {i: 0j for i in range(1, nb + 1)}
        for p, c, r, x in reversed(order):
            I[c] += (S[c] / V[c]).conjugate(); I[p] += I[c]
        Vn = dict(V)
        for p, c, r, x in order:
            Vn[c] = Vn[p] - complex(float(r), float(x)) * I[c]
        V = Vn
    return sum(float(r) * abs(I[c]) ** 2 for p, c, r, x in order) * 10000
opt = (7, 9, 14, 32, 37); base = (33, 34, 35, 36, 37)
print('MATPOWER data         opt %.4f base %.4f' % (run(Pd, Qd, br, opt), run(Pd, Qd, br, base)))
zb = Fr('12.66') ** 2 / 10
br2 = list(br); f, t, r, x = br2[6]; br2[6] = (f, t, Fr('1.7114') / zb, x)
print('r(7-8)=1.7114 ohm      opt %.4f base %.4f' % (run(Pd, Qd, br2, opt), run(Pd, Qd, br2, base)))
for vs in (1.0, 1.001, 1.002, 1.05):
    print('Vslack=%.3f            opt %.4f base %.4f' % (vs, run(Pd, Qd, br, opt, vs), run(Pd, Qd, br, base, vs)))
# Vbase 12.66 vs 12.66*? ; try Zbase from 12.66 kV but Sbase 100 MVA irrelevant; try 12.7 kV
for kv in ('12.66', '12.7', '12.8'):
    z = Fr(kv) ** 2 / 10
    br3 = [(f, t, r * zb / z, x * zb / z) for f, t, r, x in br]
    print('Vbase=%s kV          opt %.4f base %.4f' % (kv, run(Pd, Qd, br3, opt), run(Pd, Qd, br3, base)))
