"""Controls for the Goldberg-Coxeter construction (A4). Prints PASS/FAIL per check and the number of checks."""
import sys, os, io, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from goldberg import gc_transform, dodecahedron, validate_fullerene, map_automorphisms, canonical_spiral
from fullerene_io import read_planar_code
from spiral_build import from_spiral
res = []
def chk(name, cond):
    res.append(cond); print(('PASS ' if cond else 'FAIL ') + name, flush=True)
D = dodecahedron()
C60 = gc_transform(D, 1, 1); C80 = gc_transform(D, 2, 0)
chk('C60 = GC11(C20): canonical spiral 1 7 9 11 13 15 18 20 22 24 26 32 (Ih C60), |Aut| = 120',
    canonical_spiral(C60) == [1, 7, 9, 11, 13, 15, 18, 20, 22, 24, 26, 32] and map_automorphisms(C60) == 120)
chk('C80 = GC20(C20): canonical spiral equals 80:31924 (1 8 10 12 14 16 28 30 32 34 36 42), |Aut| = 120',
    canonical_spiral(C80) == [1, 8, 10, 12, 14, 16, 28, 30, 32, 34, 36, 42] and map_automorphisms(C80) == 120)
cs = json.load(open(os.path.join(os.path.dirname(HERE), 'results/counterexample_certificates.json')))
import networkx as nx
G80 = nx.Graph([(u, w) for u, r in enumerate(cs[-1]['rotation_system']) for w in r])
H80 = nx.Graph([(u, w) for u, r in enumerate(C80) for w in r])
chk('C80 = GC20(C20) is graph-isomorphic (networkx VF2) to the F01 certificate graph 80:31924', nx.is_isomorphic(G80, H80))
L = gc_transform(C60, 1, 1); G30 = gc_transform(D, 3, 0)
chk('C180: GC30(C20) and leapfrog GC11(C60) have equal canonical spirals', canonical_spiral(L) == canonical_spiral(G30))
L2 = gc_transform(C80, 1, 1); G22 = gc_transform(D, 2, 2)
chk('C240: GC22(C20) and GC11(C80) have equal canonical spirals', canonical_spiral(L2) == canonical_spiral(G22))
G4 = gc_transform(C80, 2, 0); G40 = gc_transform(D, 4, 0)
H4 = nx.Graph([(u, w) for u, r in enumerate(G4) for w in r]); H40 = nx.Graph([(u, w) for u, r in enumerate(G40) for w in r])
chk('C320: GC20(GC20(C20)) isomorphic to GC40(C20) (VF2)', nx.is_isomorphic(H4, H40))
G21 = gc_transform(D, 2, 1); G12 = gc_transform(D, 1, 2) if False else None
chk('GC21(C20): v=140, 12 pentagons, |Aut| = 60 (chiral I)', validate_fullerene(G21) == (140, 12, 60) and map_automorphisms(G21) == 60)
for (h, k) in [(3, 1), (3, 2), (4, 1), (5, 0)]:
    g = gc_transform(D, h, k); T = h*h+h*k+k*k
    a = map_automorphisms(g)
    chk(f'GC{h}{k}(C20): v = {20*T}, |Aut| = {60 if k and h != k else 120} (got {a})',
        validate_fullerene(g)[0] == 20 * T and a == (60 if (k and h != k) else 120))
# GC on every fullerene v <= 30: v multiplies by T and the result is a fullerene; leapfrog of every v<=30 isomer
B = os.path.join(os.path.dirname(HERE), 'buckygen/buckygen-1.1/buckygen')
for v in (24, 26, 28, 30):
    for g in read_planar_code(io.BytesIO(subprocess.run([B, '-d', f'{v}d'], capture_output=True).stdout)):
        for (h, k) in [(1, 1), (2, 0), (2, 1)]:
            G = gc_transform(g, h, k)
            chk(f'GC{h}{k} of a v={v} isomer: fullerene on {v*(h*h+h*k+k*k)} vertices, Aut order preserved or doubled-check',
                validate_fullerene(G)[0] == v * (h*h+h*k+k*k) and map_automorphisms(G) in (map_automorphisms(g), map_automorphisms(g) // 2))
# spiral builder round trip on all 40 isomers with v = 40
gs = list(read_planar_code(io.BytesIO(subprocess.run([B, '-d', '40d'], capture_output=True).stdout)))
ok = all(canonical_spiral(from_spiral(40, canonical_spiral(g))) == canonical_spiral(g) for g in gs)
chk(f'spiral_build round trip on all {len(gs)} isomers with v = 40', ok and len(gs) == 40)
print(f'CHECKED {len(res)} controls, {sum(res)} passed')
