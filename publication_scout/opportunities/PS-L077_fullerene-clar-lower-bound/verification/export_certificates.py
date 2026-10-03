"""Export the 8 counterexamples as self-contained certificates: rotation system (0-based adjacency in cyclic order),
canonical spiral, a Clar cover of size C (hexagons + matching), and the claimed C.  The upper bound C(G) <= C is
re-proved by verify_clar_value.py (exhaustive), not stored."""
import sys, json, subprocess
sys.path.insert(0, '.')
from clar_bruteforce import parse_planar_code, faces_nx
from verify_clar_value import disjoint_sets, pm, check_witness, BG
import networkx as nx
labels = {(c['v'], c['idx']): c for c in json.load(open('../work/results/case_labels.json'))}
out = []
cur = None
for c in json.load(open('claims_violators.json')):
    v, idx, C = c['v'], c['idx'], c['C']
    if cur != v: G = parse_planar_code(subprocess.run([BG, '-d', f'{v}d'], capture_output=True).stdout); cur = v
    rot = G[idx]; E, faces = faces_nx(rot); Gx = nx.Graph(E.to_undirected())
    hexes = [frozenset(f) for f in faces if len(f) == 6]
    for S in disjoint_sets(hexes, C):
        U = set().union(*[hexes[i] for i in S])
        M = pm(Gx, [x for x in Gx if x not in U])
        if M is not None: break
    H = [sorted(hexes[i]) for i in S]; M = sorted(tuple(sorted(e)) for e in M)
    assert check_witness(Gx, faces, H, M)
    out.append({'v': v, 'label': labels[(v, idx)]['label'], 'buckygen_index': idx, 'spiral': labels[(v, idx)]['spiral'],
                'clar_number': C, 'bound_(v-20)/10': (v - 20) / 10, 'rotation_system': [rot[u] for u in range(v)],
                'clar_cover_hexagons': H, 'clar_cover_matching': M})
json.dump(out, open('../work/results/counterexample_certificates.json', 'w'), indent=0)
print(f'EXPORTED {len(out)} certificates')
