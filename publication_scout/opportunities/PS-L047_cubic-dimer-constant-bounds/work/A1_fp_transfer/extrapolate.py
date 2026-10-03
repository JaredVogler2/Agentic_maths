#!/usr/bin/env python3
"""NON-RIGOROUS feasibility analysis (exploratory; not a bound).

FP Thm 6.6 lower bound, letting the second-direction sizes u, s, v -> infinity, tends to the family limit
    L(p, q) = [hb(p+2q) - hb(2q)] / p,
where hb(k) = lim_b log beta~(k, b) / b is the entropy per unit length of the infinite periodic slab T(k) x Z^2 cut
as T(k) x Z (one transfer direction).  Finite-b estimates: hb(k) ~ [log beta~(k, b) - log beta~(k, b')] / (b - b')
for the two largest computed b of equal parity.  This script tabulates those estimates and L(p, q) for the
available k, and fits hb(k) = k*lam + c/k (critical-type surface term) to estimate the slab thickness needed for
L(p, q) to exceed 0.441075 under that ansatz.  Everything here is floating point and heuristic.
"""
import glob
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
logb = {}
for f in glob.glob(os.path.join(HERE, 'runs', 't_*_*.out')):
    for line in open(f):
        m = re.match(r'RESULT a=(\d+) b=(\d+) iters=\d+ checked_states=\d+ rho_lower (\S+) rho_upper (\S+)', line)
        if m:
            a, b = int(m[1]), int(m[2])
            v = math.log(float.fromhex(m[3]))
            logb[(a, b)] = logb[(b, a)] = v
print(f'loaded {len({tuple(sorted(k)) for k in logb})} torus values')
hb = {}
for k in range(2, 14):
    bs = sorted(b for (a, b) in logb if a == k and b >= 2)
    ev = [b for b in bs if b % 2 == 0]
    if len(ev) >= 2:
        b1, b2 = ev[-2], ev[-1]
        hb[k] = (logb[(k, b2)] - logb[(k, b1)]) / (b2 - b1)
        prev = None
        if len(ev) >= 3:
            b0 = ev[-3]
            prev = (logb[(k, b1)] - logb[(k, b0)]) / (b1 - b0)
        print(f'hb({k}) ~ {hb[k]:.6f} from b={b1},{b2}; per-site hb/k = {hb[k]/k:.6f}'
              + (f'; previous difference {prev:.6f} (change {hb[k]-prev:+.2e})' if prev is not None else ''))
for k in range(2, 14):
    od = sorted(b for (a, b) in logb if a == k and b >= 3 and b % 2 == 1)
    if len(od) >= 2:
        b1, b2 = od[-2], od[-1]
        print(f'  odd-b cross-check hb({k}) ~ {(logb[(k, b2)] - logb[(k, b1)]) / (b2 - b1):.6f} from b={b1},{b2}')
print('family limits L(p,q) = [hb(p+2q) - hb(2q)]/p  (optimistic: u,s,v -> infinity, no extra error):')
for q in range(1, 7):
    for p in range(1, 12):
        if p + 2 * q in hb and 2 * q in hb:
            print(f'  p={p} q={q}: L = {(hb[p+2*q]-hb[2*q])/p:.5f}')
# ansatz fit hb(k) = k*lam + c/k on k = 2 (well converged) and k = 4 (NOT converged: the b-differences are still
# increasing), scanning a range of assumed limits H4 >= the last difference.
if 2 in hb and 4 in hb:
    H2 = hb[2]
    print(f'ansatz hb(k)=k*lam+c/k on k=2 (hb={H2:.5f}) and k=4 (assumed limit H4); L(p,q)=lam-c/(2q(p+2q)):')
    for H4 in (hb[4], hb[4] + 0.03, hb[4] + 0.06, hb[4] + 0.09):
        # solve 2 lam + c/2 = H2, 4 lam + c/4 = H4 exactly: from eq1 c = 2*H2 - 4 lam; eq2: 4 lam + (2*H2 - 4 lam)/4 = H4 -> 3 lam = H4 - H2/2
        lam = (H4 - H2 / 2) / 3
        c = 2 * H2 - 4 * lam
        need = []
        for lam_true in (0.44715, 0.44988):
            best = None
            for A in range(2, 60):
                for q in range(1, A):
                    pp = A - 2 * q
                    if pp >= 1 and lam_true - c / (2 * q * A) > 0.441075:
                        best = (A, pp, q); break
                if best:
                    break
            need.append(best)
        print(f'  H4={H4:.4f}: fitted lam={lam:.4f} c={c:.3f}; L(2,1)={(H4-H2)/2:.4f}; '
              f'minimal slab thickness A=p+2q for L>0.441075 with c fixed: lam=0.44715 -> {need[0]}, lam=0.44988 -> {need[1]}')
print('Any FP lower bound with slab thickness A also needs beta~(A, b) with b of order A (state space 2^(A*b)).')
