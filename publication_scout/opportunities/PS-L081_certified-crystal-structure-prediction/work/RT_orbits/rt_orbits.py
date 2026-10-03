"""RED TEAM independent orbit check: space-group operations from the spglib database (not ipcsp's G*.txt),
integer arithmetic on the 2g-scaled grid (translations of cubic groups are multiples of 1/4 -> exact for g%4==0
or flagged), orbits by BFS. Compares the number of true orbits with the number of blocks in ipcsp CO{g}G{sg}.json
and tests whether every ipcsp block lies inside one true orbit (refinement)."""
import spglib, json, numpy as np, sys
from fractions import Fraction as Fr
D = '../ipcsp_src/ipcsp/data/grids/'
def hall_for(sg):
    # first Hall number of the IT number whose choice is '' or '2' (origin choice 2 for 227/...)
    cands = [h for h in range(1, 531) if spglib.get_spacegroup_type(h).number == sg]
    for h in cands:
        if spglib.get_spacegroup_type(h).choice in ('2',): return h
    return cands[0]
def ops_of(sg):
    s = spglib.get_symmetry_from_database(hall_for(sg))
    return s['rotations'], s['translations']
def orbits(g, sg, shift=None):
    R, T = ops_of(sg)
    N = g**3; seen = -np.ones(N, int); offgrid = 0; norb = 0
    for p0 in range(N):
        if seen[p0] >= 0: continue
        stack = [p0]; seen[p0] = norb
        while stack:
            p = stack.pop(); x = np.array([p//(g*g), (p//g)%g, p%g])
            for r, t in zip(R, T):
                y = r @ x + t * g
                if np.any(np.abs(y - np.round(y)) > 1e-9): offgrid += 1; continue
                y = np.round(y).astype(int) % g
                q = (y[0]*g + y[1])*g + y[2]
                if seen[q] < 0: seen[q] = norb; stack.append(q)
        norb += 1
    return seen, norb, offgrid
def ipcsp_blocks(g, sg):
    d = json.load(open(D + f'CO{g}G{sg}.json'))
    lab = -np.ones(g**3, int)
    for b, (k, v) in enumerate(d.items()):
        for s in set([int(k)] + list(v)): lab[s] = b
    return lab, len(d)
def compare_ops(sg):
    """Do spglib ops equal ipcsp G{sg}.txt ops (as sets, translations mod 1)?"""
    R, T = ops_of(sg)
    A = set()
    for r, t in zip(R, T):
        A.add((tuple(r.flatten()), tuple(Fr(float(x)).limit_denominator(12) % 1 for x in t)))
    B = set()
    for line in open(D + f'G{sg}.txt'):
        if not line.strip(): continue
        a = [Fr(x.strip()) for x in line.split(',')]
        r = tuple(int(a[4*i+j]) for i in range(3) for j in range(3)); t = tuple(a[4*i+3] % 1 for i in range(3))
        B.add((r, t))
    return A == B, len(A), len(B)
total = 0
for g, sg in [(8,206),(8,199),(16,206),(16,227),(8,196),(16,230),(4,221),(8,195),(6,221),(8,227),(8,216),(8,221)]:
    try:
        same, na, nb = compare_ops(sg)
        lab, nblk = ipcsp_blocks(g, sg)
    except FileNotFoundError as e:
        print(g, sg, 'missing file'); continue
    seen, norb, off = orbits(g, sg)
    unl = int((lab < 0).sum())
    refines = all(len(set(seen[lab == b])) == 1 for b in range(nblk))
    total += 1
    print(f"g={g} sg={sg} ops_equal_ipcsp={same} (|spglib|={na}, |ipcsp|={nb}) ipcsp_blocks={nblk} true_orbits={norb} unlabelled_sites={unl} ipcsp_refines_true={refines} offgrid_images={off}")
print('settings checked', total)
# --- origin choice 1 for 227 (ipcsp G227.txt does not match origin choice 2)
def hall_for(sg):
    cands = [h for h in range(1, 531) if spglib.get_spacegroup_type(h).number == sg]
    for h in cands:
        if spglib.get_spacegroup_type(h).choice in ('1',): return h
    return cands[0]
print('--- 227 with origin choice 1')
for g in (8, 16):
    same, na, nb = compare_ops(227); lab, nblk = ipcsp_blocks(g, 227); seen, norb, off = orbits(g, 227)
    refines = all(len(set(seen[lab == b])) == 1 for b in range(nblk))
    print(f"g={g} sg=227(o.c.1) ops_equal_ipcsp={same} ipcsp_blocks={nblk} true_orbits={norb} ipcsp_refines_true={refines} offgrid_images={off}")
