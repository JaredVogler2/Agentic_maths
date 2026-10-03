"""Describe violators and equality cases: CP-SAT Clar value (method A), canonical spiral, |Aut|,
pentagon adjacencies, non-trivial cyclic 5-edge-cut."""
import sys, json, subprocess, io
sys.path.insert(0, '.'); sys.path.insert(0, '../work'); sys.path.insert(0, '../work/A1_cpsat')
from clar_bruteforce import parse_planar_code
from spiral import canonical_spiral
from structure import aut_order, pentagon_adjacencies, nontrivial_cyclic_5_cut
from clar_cpsat import clar_cpsat
from fullerene_io import read_planar_code
cases = json.load(open(sys.argv[1]))
cur = None
for c in cases:
    v = c['v']
    if cur != v:
        data = subprocess.run(['../work/buckygen/buckygen-1.1/buckygen', '-d', f'{v}d'], capture_output=True).stdout
        G = parse_planar_code(data); G2 = list(read_planar_code(io.BytesIO(data))); cur = v
    g = G[c['idx']]
    d = dict(c, C_cpsat=clar_cpsat(G2[c['idx']]), spiral=canonical_spiral(g), aut=aut_order(g),
             pentagon_adjacencies=pentagon_adjacencies(g), nontrivial_cyclic_5_cut=nontrivial_cyclic_5_cut(g))
    assert d['C_cpsat'] == c['C']
    print(json.dumps(d), flush=True)
print(f'DESCRIBED {len(cases)} cases; CP-SAT agrees on all')
