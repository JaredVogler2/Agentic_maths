#!/usr/bin/env python3
"""T2-N02 pilot validation. Writes data/validation_log.txt.
(1) fwd (forward enumeration + Floyd) vs bsorb (backward DFS): every necklace orbit for every n in 1..NF.
(2) bsorb all-necklace sums vs p(n) (sympy.npartitions) for n in NF+1..NB.
(3) Pham thesis data table (all 30 values) and Theorems 3.1.1 / 3.1.2 (T_k(2), 5^k, 7*5^(k-1)).
(4) Level sizes of (BW)^k vs thesis Table 1.
(5) Third implementation: pure-Python backward counter on orbits of size <= ~2e5.
"""
import subprocess, sys, time, re, os
from sympy import npartitions
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
LOG = open(os.path.join(HERE, 'data', 'validation_log.txt'), 'w')
def log(s):
    print(s); LOG.write(s + '\n'); LOG.flush()
def run(args, to=300):
    return subprocess.run(args, capture_output=True, text=True, timeout=to, cwd=HERE).stdout
def parse(out):
    d = {}
    for line in out.splitlines():
        mm = re.search(r'neck=(\w+) period=(\d+) size=(\d+)', line)
        if mm: d[mm.group(1)] = (int(mm.group(2)), int(mm.group(3)))
    return d
NF, NB = int(sys.argv[1]), int(sys.argv[2])
fails = 0; t0 = time.time()
# (1)
nneck = 0
for n in range(1, NF + 1):
    a = parse(run(['./fwd', str(n)])); b = parse(run(['./bsorb', 'all', str(n)]))
    if a != b:
        fails += 1; log(f'FAIL(1) n={n} fwd={a} bsorb={b}')
    nneck += len(a)
    if sum(v[1] for v in a.values()) != npartitions(n): fails += 1; log(f'FAIL(1b) n={n} fwd total != p(n)')
log(f'(1) forward vs backward, n=1..{NF}: {nneck} necklace orbits compared, fails so far={fails}, {time.time()-t0:.1f}s')
# (2)
t1 = time.time()
for n in range(NF + 1, NB + 1):
    out = run(['./bsorb', 'all', str(n)])
    s = int(re.search(r'sum=(\d+)', out).group(1))
    if s != npartitions(n): fails += 1; log(f'FAIL(2) n={n} sum={s} p(n)={npartitions(n)}')
log(f'(2) sum over necklaces of |O_N| == p(n) for n={NF+1}..{NB}: fails so far={fails}, {time.time()-t1:.1f}s')
# (3)
thesis = {'BWWW': [15, 225, 3375, 50625], 'BBWW': [15, 150, 1500, 15000], 'BBBW': [30, 450, 6750, 101250],
          'BBWWW': [45, 1215, 32805], 'BBBWW': [67, 1809, 48843], 'WBWBW': [32, 544, 9248], 'BWBWB': [34, 578, 9826],
          'BWWWW': [56, 2464], 'BBBBW': [135, 5940], 'BW': [2, 7, 26, 97], 'BWW': [5, 25, 125, 625],
          'BBW': [7, 35, 175, 875]}
def size(word, extra=()):
    out = run(['./bsorb', 'neck', word] + list(extra))
    return int(re.search(r'size=(\d+)', out).group(1)), out
cnt = 0
for P, vals in thesis.items():
    for k, v in enumerate(vals, 1):
        s, _ = size(P * k); cnt += 1
        if s != v: fails += 1; log(f'FAIL(3) {P}^{k}: got {s}, thesis {v}')
log(f'(3a) thesis data table: {cnt} values compared, fails so far={fails}')
T = [1, 2]
for k in range(2, 14): T.append(4 * T[-1] - T[-2])
for k in range(1, 13):
    s, _ = size('BW' * k)
    if s != T[k]: fails += 1; log(f'FAIL(3b) (BW)^{k}: {s} vs T_k(2)={T[k]}')
for k in range(1, 11):
    s1, _ = size('BWW' * k); s2, _ = size('BBW' * k)
    if s1 != 5 ** k or s2 != 7 * 5 ** (k - 1): fails += 1; log(f'FAIL(3c) k={k}: {s1},{s2}')
log(f'(3b,c) Theorem 3.1.1 (k<=12) and Theorem 3.1.2 (k<=10): fails so far={fails}')
# (4) thesis Table 1: level sizes |D^{-1}_{(BW)^k}(d)|, d=0..10, k=1..10
table1 = {1: [2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 2: [2, 1, 2, 2, 0, 0, 0, 0, 0, 0, 0],
          3: [2, 1, 3, 6, 8, 6, 0, 0, 0, 0, 0], 4: [2, 1, 3, 7, 14, 24, 28, 18, 0, 0, 0],
          5: [2, 1, 3, 7, 15, 32, 60, 92, 96, 54, 0], 6: [2, 1, 3, 7, 15, 33, 70, 142, 248, 344, 324],
          7: [2, 1, 3, 7, 15, 33, 71, 154, 320, 614, 996], 8: [2, 1, 3, 7, 15, 33, 71, 155, 334, 712, 1432],
          9: [2, 1, 3, 7, 15, 33, 71, 155, 335, 728, 1560], 10: [2, 1, 3, 7, 15, 33, 71, 155, 335, 729, 1578]}
for k, row in table1.items():
    _, out = size('BW' * k, ['18446744073709551615', '10'])
    lev = [int(x) for x in out.split('levels:')[1].split()]
    if lev != row: fails += 1; log(f'FAIL(4) (BW)^{k}: {lev} vs {row}')
log(f'(4) thesis Table 1 level sizes for (BW)^k, k=1..10, d=0..10: fails so far={fails}')
# (5) pure-Python backward counter (third implementation, tuple-based, explicit recurrence test by forward step)
def Bf(mu):
    L = len(mu); return tuple(sorted([x - 1 for x in mu if x > 1] + [L], reverse=True))
def pre(lam):
    L = len(lam); res = []
    for c in sorted(set(lam)):
        if c >= L - 1:
            rest = list(lam); rest.remove(c)
            mu = tuple(sorted([x + 1 for x in rest] + [1] * (c - L + 1), reverse=True))
            assert Bf(mu) == lam
            res.append(mu)
    return res
def py_orbit(word):
    m = len(word); eps = [1 if ch == 'B' else 0 for ch in word]
    cyc = set(); e = eps[:]
    while True:
        lam = tuple(v for v in ((m - i) + e[i - 1] for i in range(1, m + 1)) if v > 0)
        if lam in cyc: break
        cyc.add(lam); e = [e[-1]] + e[:-1]
    for lam in cyc: assert Bf(lam) in cyc      # cycle closed under forward map
    total = len(cyc); stack = [mu for lam in cyc for mu in pre(lam) if mu not in cyc]
    while stack:
        x = stack.pop(); total += 1; stack.extend(pre(x))
    return total
cnt = 0
for w in ['BWWW', 'BBWW', 'BBBW', 'BWWWW', 'BBWWW', 'BWBWW', 'BBBWW', 'BWBBW', 'BBBBW', 'BWWWWW', 'BBWBWW', 'BBWWBW',
          'BBBWWW', 'BWWWWWW', 'BBWBWWW', 'BWWWBWWW']:
    for k in (1, 2, 3):
        cs, out = size(w * k, ['200000'])
        if 'aborted=1' in out or cs > 200000: continue
        ps = py_orbit(w * k); cnt += 1
        if ps != cs: fails += 1; log(f'FAIL(5) {w}^{k}: python {ps} vs C {cs}')
log(f'(5) pure-Python backward counter vs C: {cnt} orbits compared, fails so far={fails}')
log(f'VALIDATION DONE: total fails={fails}, wall {time.time()-t0:.1f}s')
