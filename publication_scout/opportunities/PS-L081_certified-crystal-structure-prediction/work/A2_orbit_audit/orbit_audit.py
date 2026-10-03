"""Audit of ipcsp orbit files CO{g}G{sg}.json against orbits recomputed from the space-group operations
G{sg}.txt with exact rational arithmetic and coordinates reduced mod 1.
For every (g, sg) file: checks whether the group maps the g^3 grid into itself, recomputes the true orbit
partition of the grid (restricted to grid points), and compares it with ipcsp's partition."""
import json, glob, os, re, sys
from fractions import Fraction as Fr
from collections import Counter
D = '../ipcsp_src/ipcsp/data/grids/'

def read_ops(sg):
    ops = []
    for line in open(D + f'G{sg}.txt'):
        line = line.strip()
        if not line: continue
        a = [Fr(x.strip()) for x in line.split(',')]
        M = [a[0:4], a[4:8], a[8:12], a[12:16]]
        ops.append(([r[:3] for r in M[:3]], [r[3] for r in M[:3]]))
    return ops

def true_orbits(g, ops):
    N = g ** 3
    idx = lambda p: p[0] * g * g + p[1] * g + p[2]
    pts = [(i, j, k) for i in range(g) for j in range(g) for k in range(g)]
    offgrid = 0
    parent = list(range(N))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for p in pts:
        x = [Fr(c, g) for c in p]
        for R, t in ops:
            y = [sum(R[r][c] * x[c] for c in range(3)) + t[r] for r in range(3)]
            y = [v - (v.numerator // v.denominator) for v in y]  # mod 1
            yi = [v * g for v in y]
            if any(v.denominator != 1 for v in yi):
                offgrid += 1; continue
            a, b = find(idx(p)), find(idx([int(v) for v in yi]))
            if a != b: parent[a] = b
    part = {}
    for i in range(N): part.setdefault(find(i), set()).add(i)
    return sorted(sorted(s) for s in part.values()), offgrid

rows = []
files = sorted(glob.glob(D + 'CO*G*.json'))
checked = 0
for f in files:
    m = re.match(r'CO(\d+)G(\d+)\.json', os.path.basename(f))
    g, sg = int(m.group(1)), int(m.group(2))
    if not os.path.exists(D + f'G{sg}.txt'): continue
    ops = read_ops(sg)
    ip = json.load(open(f))
    ippart = sorted(sorted([int(k)] + list(v)) for k, v in ip.items())
    covered = sorted(x for s in ippart for x in s)
    tp, off = true_orbits(g, ops)
    same = (ippart == tp)
    # is ipcsp partition a refinement of the true one (each ipcsp block inside one true orbit)?
    where = {x: i for i, s in enumerate(tp) for x in s}
    refine = all(len({where[x] for x in s}) == 1 for s in ippart)
    rows.append((g, sg, len(ops), off > 0, len(ippart), len(tp), same, refine, covered == list(range(g ** 3))))
    checked += 1
print(f"checked {checked} orbit files")
print("g  sg  |G| grid_not_invariant ipcsp_blocks true_orbits identical ipcsp_refines_true partition_ok")
for r in rows: print(*r)
bad = [r for r in rows if not r[6]]
print(f"non-identical: {len(bad)} of {checked}")
