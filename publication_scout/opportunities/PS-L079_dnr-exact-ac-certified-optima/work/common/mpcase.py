"""Minimal parser for MATPOWER radial distribution case files (case33bw.m, case69.m).
Returns exact (Fraction) per-unit data so that rigorous checks can start from exact inputs.
Conventions (stated, not inferred): branch r,x in ohms -> p.u. with Zbase = (baseKV*1e3)^2/(baseMVA*1e6);
loads in kW/kVAr -> p.u. on baseMVA. All branches (status 0 or 1) are returned; status-0 branches are the
normally-open tie switches. Bus 1 is the slack with |V| = 1.0 p.u. (MATPOWER Vg of gen row)."""
import re
from fractions import Fraction as Fr

def _block(txt, name):
    m = re.search(r"mpc\.%s\s*=\s*\[(.*?)\];" % name, txt, re.S)
    rows = []
    for line in m.group(1).splitlines():
        line = line.split('%')[0].strip().rstrip(';').strip()
        if not line:
            continue
        rows.append([Fr(t) for t in line.split()])
    return rows

def load(path):
    txt = open(path).read()
    baseMVA = Fr(re.search(r"mpc\.baseMVA\s*=\s*([0-9.]+)", txt).group(1))
    bus = _block(txt, 'bus'); br = _block(txt, 'branch'); gen = _block(txt, 'gen')
    baseKV = bus[0][9]
    Zb = (baseKV * 1000) ** 2 / (baseMVA * 10**6)
    # MATPOWER case33bw/case69 store kW and convert by /1e3 to MW; then p.u. = MW/baseMVA
    kw_note = ('converted to MW' in txt) or ('kW' in txt)
    scale = Fr(1, 1000) if kw_note else Fr(1)
    ids = [int(b[0]) for b in bus]
    assert ids == list(range(1, len(ids) + 1)), 'bus ids must be 1..n'
    Pd = [b[2] * scale / baseMVA for b in bus]
    Qd = [b[3] * scale / baseMVA for b in bus]
    Vmin = [b[12] for b in bus]; Vmax = [b[11] for b in bus]
    branches = [(int(b[0]) - 1, int(b[1]) - 1, b[2] / Zb, b[3] / Zb, int(b[10])) for b in br]
    Vg = gen[0][5]
    return dict(n=len(bus), baseMVA=baseMVA, baseKV=baseKV, Zb=Zb, Pd=Pd, Qd=Qd, Vmin=Vmin, Vmax=Vmax,
                branches=branches, Vslack=Vg, kw_note=kw_note)

if __name__ == '__main__':
    import sys
    d = load(sys.argv[1])
    print('buses', d['n'], 'branches', len(d['branches']), 'open(status0)',
          [i + 1 for i, b in enumerate(d['branches']) if b[4] == 0])
    print('total load kW', float(sum(d['Pd']) * d['baseMVA'] * 1000), 'kVAr', float(sum(d['Qd']) * d['baseMVA'] * 1000))
    print('Zbase', float(d['Zb']), 'Vslack', d['Vslack'], 'kw_note', d['kw_note'])
