"""Compare Clar numbers implied by Witek-Kang 2020 ZZ polynomials (degree) with our CP-SAT values, n <= 50.
Isomer p of C_n = rank of canonical general spiral (work/A3_spiral/spiralc)."""
import re, subprocess
L = open('../literature/wk.txt').read().splitlines()
pub = {}
for l in L:
    m = re.match(r'\s*C(\d+)\s+(\d+)\s+(\S+)\s+(\d.*)$', l)
    if not m: continue
    n, p, poly = int(m.group(1)), int(m.group(2)), m.group(4).strip()
    terms = [t.strip() for t in poly.split('+')]
    deg = 0
    for t in terms:
        mm = re.search(r'x(\d*)$', t)
        if mm: deg = max(deg, int(mm.group(1)) if mm.group(1) else 1)
    pub[(n, p)] = (deg, poly)
mism = []; checked = 0
for n in range(20, 52, 2):
    if n == 22: continue
    p1 = subprocess.Popen(['../work/buckygen/buckygen-1.1/buckygen', '-d', f'{n}d'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    sp = [tuple(map(int, l.split())) for l in subprocess.run(['../work/A3_spiral/spiralc'], stdin=p1.stdout, capture_output=True, text=True).stdout.splitlines()]
    order = sorted(range(len(sp)), key=lambda i: sp[i])
    ours = [int(x) for x in open(f'../work/A1_cpsat/out/clar_{n}.txt').read().split()]
    for r, i in enumerate(order):
        key = (n, r + 1)
        if key not in pub: continue
        checked += 1
        if pub[key][0] != ours[i]: mism.append((key, pub[key], ours[i]))
print('published entries parsed:', len(pub), 'compared:', checked)
for m in mism: print('MISMATCH', m)
print('mismatches:', len(mism))
