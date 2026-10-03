"""Independent witness check (exact Fractions, no union-find, no shared code with orbit_audit.py):
for each ipcsp orbit file used in Gusev et al. Table 1 settings, find symmetry operations of G{sg}.txt that map a
grid point of one ipcsp block to a grid point (mod 1) in a DIFFERENT ipcsp block. Any such witness proves the ipcsp
block partition is not invariant under the stated space group (i.e. blocks are not full orbits).
Negative control: the same search on files reported identical must find no witness."""
import json
from fractions import Fraction as Fr
D = '../ipcsp_src/ipcsp/data/grids/'
def ops(sg):
    out = []
    for line in open(D + f'G{sg}.txt'):
        if line.strip():
            a = [Fr(x.strip()) for x in line.split(',')]
            out.append(a)
    return out
def check(g, sg, maxw=3):
    blocks = json.load(open(D + f'CO{g}G{sg}.json'))
    blk = {}
    for k, v in blocks.items():
        for i in [int(k)] + list(v): blk[i] = int(k)
    O = ops(sg); W = []; tested = 0
    for i in range(g ** 3):
        p = (Fr(i // (g * g), g), Fr((i // g) % g, g), Fr(i % g, g))
        for a in O:
            y = [a[4*r]*p[0] + a[4*r+1]*p[1] + a[4*r+2]*p[2] + a[4*r+3] for r in range(3)]
            raw = list(y)
            y = [v % 1 for v in y]
            if any((v * g).denominator != 1 for v in y): continue
            tested += 1
            j = int(y[0]*g)*g*g + int(y[1]*g)*g + int(y[2]*g)
            if blk[j] != blk[i]:
                W.append(dict(point=[str(c) for c in p], op=[str(c) for c in a[:12]], image_unreduced=[str(c) for c in raw],
                              image=[str(c) for c in y], block_of_point=blk[i], block_of_image=blk[j]))
                if len(W) >= maxw: return tested, W
    return tested, W
cases = [(8,206,'Y2O3_1, Ca3Al2Si3O12_2'), (8,199,'Y2O3_2'), (16,206,'Y2O3_3'), (16,227,'Y2Ti2O7_2, MgAl2O4_2'),
         (8,196,'MgAl2O4_3'), (16,230,'Ca3Al2Si3O12_1'),
         (8,227,'Y2Ti2O7_1, MgAl2O4_1 [control]'), (8,195,'SrTiO3_2 [control]'), (6,221,'SrTiO3_3 [control]'),
         (6,200,'SrTiO3_4 [control]'), (6,195,'SrTiO3_5 [control]'), (8,195,'MgAl2O4_4 [control]')]
n = 0
for g, sg, name in cases:
    t, W = check(g, sg)
    n += 1
    print(f"g={g} sg={sg} ({name}): op-applications tested={t}, witnesses found={len(W)}")
    for w in W[:1]: print("   e.g.", w)
print(f"checked {n} files")
