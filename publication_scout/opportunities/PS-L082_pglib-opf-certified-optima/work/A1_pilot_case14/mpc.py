"""Exact (Fraction) parser for PGLib-OPF MATPOWER v2 case files and the AC-OPF model data.

Model conventions (PowerModels / MATPOWER standard pi-model, stated here, not inferred):
  branch k = (f,t): y = 1/(r + j x); tap T = ratio * exp(j*shift) (ratio 0 -> 1);
  I_f = (y + j b/2)/|T|^2 V_f - y/conj(T) V_t ;  I_t = -y/T V_f + (y + j b/2) V_t
  S_f = V_f conj(I_f), S_t = V_t conj(I_t); thermal |S_f|,|S_t| <= rateA/baseMVA (rateA 0 -> unlimited)
  angle difference angmin <= theta_f - theta_t <= angmax (degrees)
  bus shunt: S_shunt = (Gs - j Bs)/baseMVA * |V|^2 ; power balance sum Pg - Pd - Gs|V|^2 = sum_k P_k (out of bus)
  cost: polynomial gencost model 2, in $/h with Pg in MW.
All numbers are converted from their decimal strings to exact Fractions.
"""
import re
from fractions import Fraction as Fr


def _block(txt, name):
    m = re.search(r"mpc\.%s\s*=\s*\[(.*?)\];" % name, txt, re.S)
    rows = []
    for line in m.group(1).splitlines():
        line = line.split('%')[0].strip().rstrip(';').strip()
        if line:
            rows.append([Fr(t) for t in line.split()])
    return rows


def load(path):
    txt = open(path).read()
    baseMVA = Fr(re.search(r"mpc\.baseMVA\s*=\s*([0-9.]+)", txt).group(1))
    bus = _block(txt, 'bus'); gen = _block(txt, 'gen'); br = _block(txt, 'branch'); gc = _block(txt, 'gencost')
    ids = [int(b[0]) for b in bus]
    idx = {b: i for i, b in enumerate(ids)}
    B = [dict(id=int(b[0]), type=int(b[1]), Pd=b[2] / baseMVA, Qd=b[3] / baseMVA, Gs=b[4] / baseMVA,
              Bs=b[5] / baseMVA, Vmax=b[11], Vmin=b[12]) for b in bus]
    G = []
    for g, c in zip(gen, gc):
        if int(g[7]) != 1:
            continue
        assert int(c[0]) == 2, 'only polynomial cost supported'
        ncoef = int(c[3]); coefs = c[4:4 + ncoef]  # highest order first, $/h in MW
        # convert to p.u. variable: cost = sum a_k (baseMVA*pg)^k
        deg = ncoef - 1
        cpu = {deg - i: coefs[i] * baseMVA ** (deg - i) for i in range(ncoef)}
        assert max([k for k, v in cpu.items() if v != 0] + [0]) <= 2, 'cost degree > 2'
        G.append(dict(bus=idx[int(g[0])], Pmax=g[8] / baseMVA, Pmin=g[9] / baseMVA, Qmax=g[3] / baseMVA,
                      Qmin=g[4] / baseMVA, Vg=g[5], c2=cpu.get(2, Fr(0)), c1=cpu.get(1, Fr(0)), c0=cpu.get(0, Fr(0))))
    L = []
    for b in br:
        if int(b[10]) != 1:
            continue
        L.append(dict(f=idx[int(b[0])], t=idx[int(b[1])], r=b[2], x=b[3], b=b[4],
                      rate=(b[5] / baseMVA if b[5] != 0 else None), ratio=(b[8] if b[8] != 0 else Fr(1)),
                      shift_deg=b[9], angmin=b[11], angmax=b[12]))
    return dict(baseMVA=baseMVA, bus=B, gen=G, branch=L, n=len(B), name=path.split('/')[-1])


def branch_admittances(l):
    """Exact branch coefficients for zero phase shift (all case14 files): returns Y_ff, Y_ft, Y_tf, Y_tt as
    (re, im) Fraction pairs with I_f = Y_ff V_f + Y_ft V_t, I_t = Y_tf V_f + Y_tt V_t."""
    assert l['shift_deg'] == 0, 'phase shifters not supported in this pilot'
    r, x, bsh, T = l['r'], l['x'], l['b'], l['ratio']
    d = r * r + x * x
    g, bb = r / d, -x / d  # y = g + j bb
    Yff = ((g) / (T * T), (bb + bsh / 2) / (T * T))
    Yft = (-g / T, -bb / T)
    Ytf = (-g / T, -bb / T)
    Ytt = (g, bb + bsh / 2)
    return Yff, Yft, Ytf, Ytt


if __name__ == '__main__':
    import sys
    d = load(sys.argv[1])
    print(d['name'], 'buses', d['n'], 'gens', len(d['gen']), 'branches', len(d['branch']))
    print('total Pd MW', float(sum(b['Pd'] for b in d['bus']) * d['baseMVA']))
