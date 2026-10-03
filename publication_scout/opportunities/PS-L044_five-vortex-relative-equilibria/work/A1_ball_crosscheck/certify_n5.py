#!/usr/bin/env python3
"""PS-L044 A1: ball-arithmetic cross-check of Wang's (arXiv:2610.00358) five N=5 classes + small float multistart.
Run: python3 certify_n5.py   (from this folder)."""
import sys, os, time
import numpy as np
from scipy.optimize import root
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'verification'))
from re_check import check, arb
s = np.sqrt
t0 = time.time()
confs = {
 'pentagon': [s(1) * np.exp(2j*np.pi*k/5) for k in range(5)],
 'centred_square': [0] + [s(5/4) * 1j**k for k in range(4)],
 'collinear': [0, s((5+s(10))/4), -s((5+s(10))/4), s((5-s(10))/4), -s((5-s(10))/4)],
 'E_minus': [0.2615246239255301, -0.8103785649594171+0.6884696494704391j, -0.8103785649594171-0.6884696494704391j,
             0.6796162529966521+0.9344625767870333j, 0.6796162529966521-0.9344625767870333j],
 'E_plus': [1.101867858492815, -0.3757025982709507+1.241309256513912j, -0.3757025982709507-1.241309256513912j,
            -0.1752313309754569+0.4245426706470560j, -0.1752313309754569-0.4245426706470560j],
}
wang_delta = {'pentagon': arb(3125), 'centred_square': arb(9765625)/4096, 'collinear': arb(84375)/1024,
              'E_minus': arb('2347.838167527395739013948', 1e-21), 'E_plus': arb('801.5595848312207120164600', 1e-21)}
res = {}
for nm, z in confs.items():
    r = check(nm, [complex(c) for c in z])
    assert r['ok'] and r['index'] is not None
    agree = r['D'].overlaps(wang_delta[nm])
    print(f"   Delta overlaps Wang's value: {agree}")
    assert agree
    res[nm] = r
# pairwise distinct classes (Delta enclosures disjoint)
names = list(res)
for i in range(5):
    for j in range(i+1, 5):
        assert not res[names[i]]['D'].overlaps(res[names[j]]['D'])
idx = {nm: res[nm]['index'][0] for nm in names}
print("certified Morse indices of H on {I=5}/rotation:", idx)
stable = [nm for nm in names if idx[nm] == 0]
print("certified stable (index 0, nondegenerate):", stable)
print(f"checked {len(res)} N=5 classes (certified)  [{time.time()-t0:.1f}s]")

# ---- small float multistart (NOT a completeness proof) ----
def F(x):
    z = x[0::2] + 1j*x[1::2]
    out = []
    for i in range(5):
        v = sum(1/(z[i]-z[j]) for j in range(5) if j != i) - 2*np.conj(z[i])
        out += [v.real, v.imag]
    return np.array(out)
rng = np.random.default_rng(20261003)
found = {}
nstart = 4000; nconv = 0
for t in range(nstart):
    x0 = rng.normal(size=10) * rng.uniform(0.3, 2.0)
    sol = root(F, x0, method='hybr', options={'xtol': 1e-13})
    if not sol.success or np.abs(F(sol.x)).max() > 1e-9:
        continue
    z = sol.x[0::2] + 1j*sol.x[1::2]
    d = sorted(abs(z[i]-z[j])**2 for i in range(5) for j in range(i+1, 5))
    if d[0] < 1e-6: continue
    nconv += 1
    key = tuple(np.round(d, 5))
    found.setdefault(key, 0); found[key] += 1
classes = {}
for key, c in found.items():
    D = np.prod(key); k2 = round(float(D), 3)
    classes[k2] = classes.get(k2, 0) + c
print(f"multistart: {nstart} starts, {nconv} converged, {len(found)} distinct sorted-distance spectra, "
      f"{len(classes)} distinct Delta values: {sorted(classes.items())}")
print(f"total time {time.time()-t0:.1f}s")
