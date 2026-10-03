#!/usr/bin/env python3
"""Red-team check (2026-10-02) of the F01 side remarks, using the Spitzer-identity moment recursion of
rt_transient_spitzer.py (exact rationals):
  (a) C1/C2 instance: E[W_n(Fu,G)^2] > E[W_n(F0,G)^2] for n = 2..6 (extremal pair out of order);
  (b) C3 instance: F_C violates the upper side for k = 2, 3, 4 at every n = 3..6, violation growing in n;
plus the full n = 1..6, k = 1..4 table for every certificate instance.
"""
import json
import sys
from fractions import Fraction as Fr

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rt_transient_spitzer import pmf, F0, Fu, spitzer_moments  # noqa: E402

HERE = __file__.rsplit('/', 1)[0]
NMAX, KMAX = 6, 4


def main():
    certs = json.load(open(HERE + '/../findings/F01_transient-counterexamples-k2-k4/certificates.json'))['certificates']
    seen = set()
    out = {}
    for c in certs:
        key = (c['c2'], c['M'], c['rho'], json.dumps(c['G'], sort_keys=True), json.dumps(c['F'], sort_keys=True))
        if key in seen:
            continue
        seen.add(key)
        c2, M = Fr(c['c2']), Fr(c['M'])
        G, F = pmf(c['G']), pmf(c['F'])
        laws = {'F': F, 'F0': F0(c2), 'Fu': Fu(c2, M)}
        tab = {}
        for n in range(1, NMAX + 1):
            tab[n] = {name: spitzer_moments(law, G, n, KMAX) for name, law in laws.items()}
        out[c['id']] = tab
        print(f"== instance of {c['id']} (c2={c['c2']}, M={c['M']}, rho={c['rho']}, G={c['G']}, F={c['F']})")
        print("  n k   E[W_n(F)^k]        E[W_n(F0)^k]       E[W_n(Fu)^k]     upper_viol  lower_viol  Fu>F0")
        for n in range(1, NMAX + 1):
            for k in range(1, KMAX + 1):
                f, f0, fu = (tab[n][x][k] for x in ('F', 'F0', 'Fu'))
                print(f"  {n} {k}  {float(f):.12f}  {float(f0):.12f}  {float(fu):.12f}   {str(f > f0):5s}       {str(f < fu):5s}       {fu > f0}")
    # (a)
    t = out['C1']
    a_ok = all(t[n]['Fu'][2] > t[n]['F0'][2] for n in range(2, 7))
    a_n1 = t[1]['Fu'][2] <= t[1]['F0'][2]
    print('(a) C1/C2: E[W_n(Fu)^2] > E[W_n(F0)^2] for all n=2..6:', a_ok, '; n=1 in claimed order:', a_n1)
    # (b)
    t = out['C3a']
    b_ok = all(t[n]['F'][k] > t[n]['F0'][k] for n in range(3, 7) for k in (2, 3, 4))
    grows = {k: [float(t[n]['F'][k] - t[n]['F0'][k]) for n in range(3, 7)] for k in (2, 3, 4)}
    mono = all(all(g[i] < g[i + 1] for i in range(len(g) - 1)) for g in grows.values())
    print('(b) C3: F_C upper violation for k=2,3,4 at n=3..6:', b_ok, '; absolute gap increasing in n:', mono)
    for k, g in grows.items():
        print(f'     k={k}: gaps n=3..6 =', ['%.4e' % x for x in g])
    ser = {cid: {str(n): {nm: [str(v) for v in vals] for nm, vals in row.items()} for n, row in tab.items()}
           for cid, tab in out.items()}
    json.dump({'table': ser, 'a_Fu_gt_F0_n2to6': a_ok, 'b_FC_upper_n3to6_k234': b_ok, 'b_gap_increasing': mono},
              open(HERE + '/rt_transient_table.json', 'w'), indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
