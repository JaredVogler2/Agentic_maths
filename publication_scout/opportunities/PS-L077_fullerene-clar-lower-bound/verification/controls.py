"""Positive controls against published values and negative controls (mutated claims/certificates must be rejected)."""
import sys, json, subprocess
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from clar_bruteforce import parse_planar_code, faces_nx
from verify_clar_value import verify, check_witness, pm, BG
from spiral import canonical_spiral
import networkx as nx
checked = 0
def gen(v): return parse_planar_code(subprocess.run([BG, '-d', f'{v}d'], capture_output=True).stdout)

# --- published isomer counts (OEIS A007894, Fowler et al. 2025 Table 1 Niso column) ---
published_counts = {20: 1, 24: 1, 26: 1, 28: 2, 30: 3, 32: 6, 34: 6, 36: 15, 38: 17, 40: 40, 42: 45, 44: 89, 46: 116,
                    48: 199, 50: 271, 52: 437, 54: 580, 56: 924, 58: 1205, 60: 1812, 62: 2385, 64: 3465, 66: 4478,
                    68: 6332, 70: 8149}
for v, c in published_counts.items():
    assert len(gen(v)) == c, v; checked += 1
print('isomer counts v=20..70 match published values:', len(published_counts))

# --- published Clar numbers of specific isomers ---
G60 = gen(60)
ih = [g for g in G60 if canonical_spiral(g) == (1, 7, 9, 11, 13, 15, 18, 20, 22, 24, 26, 32)]
assert len(ih) == 1
ok, msg = verify(ih[0], 8); assert ok, msg; checked += 1
print('C60 Ih (spiral 1 7 9 11 13 15 18 20 22 24 26 32): Clar number 8 verified (published value 8)')
G70 = gen(70)
from structure import pentagon_adjacencies
ipr = [g for g in G70 if pentagon_adjacencies(g) == 0]
assert len(ipr) == 1  # C70 has a unique IPR isomer (D5h)
d5h = ipr[0]
ok, msg = verify(d5h, 9); assert ok, msg; checked += 1
print('C70 unique IPR isomer (D5h, 70:8149): Clar number 9 verified (published: attains floor(70/6)-2 = 9, Gao-Li-Zhang)')

# --- negative controls: wrong claimed values must be rejected ---
G44 = gen(44)
g = G44[79]
assert verify(g, 2)[0]
for wrong in (1, 3):
    ok, msg = verify(g, wrong); assert not ok, wrong; checked += 1
    print(f'negative control: claim C(44:38)={wrong} rejected ({msg[:60]})')
ok, msg = verify(ih[0], 7); assert not ok; checked += 1
ok, msg = verify(ih[0], 9); assert not ok; checked += 1
print('negative control: claims C(C60 Ih)=7 and =9 rejected')

# --- negative controls: mutated witnesses must be rejected ---
E, faces = faces_nx(ih[0]); Gx = nx.Graph(E.to_undirected())
hexes = [f for f in faces if len(f) == 6]; pents = [f for f in faces if len(f) == 5]
H = [hexes[0]]
U = set(hexes[0]); M = [tuple(e) for e in pm(Gx, [x for x in Gx if x not in U])]
assert check_witness(Gx, faces, H, M); checked += 1
assert not check_witness(Gx, faces, H, M[1:]); checked += 1                       # missing matching edge
assert not check_witness(Gx, faces, [pents[0]], M); checked += 1                  # pentagon instead of hexagon
assert not check_witness(Gx, faces, H + [hexes[0]], M); checked += 1              # repeated hexagon
a, b = M[0]; c = next(x for x in Gx if x not in (a, b) and not Gx.has_edge(a, x))
assert not check_witness(Gx, faces, H, [(a, c)] + M[1:]); checked += 1          # non-edge
print('negative controls: 4 mutated witnesses rejected, 1 valid accepted')
print(f'CONTROLS PASSED: {checked} checks')
