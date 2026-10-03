"""Independent verifier (written from the definition; shares only the buckygen generator with the search).
For each (v, idx, C) claim:  the idx-th fullerene (0-based, buckygen -d order) on v vertices has Clar number C.
  lower bound: find C pairwise vertex-disjoint hexagonal faces H with G - V(H) having a perfect matching
               (witness checked edge by edge by check_witness()).
  upper bound: EVERY set of C+1 pairwise vertex-disjoint hexagonal faces leaves a graph with no perfect matching
               (exhaustive enumeration; perfect matching test = networkx Edmonds max-cardinality matching).
Faces come from networkx PlanarEmbedding.traverse_face (independent of the C/CP-SAT face tracers)."""
import sys, json, itertools, subprocess
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from clar_bruteforce import parse_planar_code, faces_nx
import networkx as nx
BG = __file__.rsplit('/', 2)[0] + '/work/buckygen/buckygen-1.1/buckygen'

def check_witness(G, faces, H, M):
    """H: list of vertex lists (hexagons), M: list of edges. Returns True iff (H, M) is a Clar cover."""
    facesets = {frozenset(f) for f in faces if len(f) == 6}
    covered = []
    for h in H:
        if frozenset(h) not in facesets: return False
        covered += list(h)
    for a, b in M:
        if not G.has_edge(a, b): return False
        covered += [a, b]
    return sorted(covered) == sorted(G.nodes())  # every vertex exactly once

def pm(G, keep):
    H = G.subgraph(keep)
    M = nx.max_weight_matching(H, maxcardinality=True)
    return M if 2 * len(M) == H.number_of_nodes() else None

def disjoint_sets(hexes, k):
    for S in itertools.combinations(range(len(hexes)), k):
        if all(not (hexes[a] & hexes[b]) for a, b in itertools.combinations(S, 2)):
            yield S

def verify(rot, C):
    E, faces = faces_nx(rot)
    G = nx.Graph(E.to_undirected())
    hexes = [frozenset(f) for f in faces if len(f) == 6]
    assert sum(1 for f in faces if len(f) == 5) == 12 and all(d == 3 for _, d in G.degree())
    # lower bound
    wit = None
    for S in disjoint_sets(hexes, C):
        U = set().union(*[hexes[i] for i in S]) if S else set()
        M = pm(G, [x for x in G if x not in U])
        if M is not None:
            wit = ([sorted(hexes[i]) for i in S], [tuple(e) for e in M]); break
    if wit is None or not check_witness(G, faces, *wit): return False, 'no witness of size C'
    # upper bound: enumerate resonant sets recursively. Resonance is closed under taking subsets (each removed
    # hexagon can be given back with alternate edges of its 6-cycle), so a non-resonant set is never extended.
    # If no resonant set of size C+1 is reached, C(G) <= C.
    count = [0, 0]
    def rec(S, U, start):
        for i in range(start, len(hexes)):
            if U & hexes[i]: continue
            U2 = U | hexes[i]
            count[0] += 1
            if pm(G, [x for x in G if x not in U2]) is None: continue
            count[1] += 1
            if len(S) + 1 == C + 1: return S + [i]
            r = rec(S + [i], U2, i + 1)
            if r: return r
        return None
    r = rec([], frozenset(), 0)
    if r: return False, f'a resonant set of size C+1 exists: {r}'
    return True, f'witness ok; upper bound by exhaustive resonant-set enumeration ({count[0]} disjoint sets tested, {count[1]} resonant)'

if __name__ == '__main__':
    claims = json.load(open(sys.argv[1]))
    cache = {}
    nok = 0
    for c in claims:
        v, idx, C = c['v'], c['idx'], c['C']
        if v not in cache:
            cache = {v: parse_planar_code(subprocess.run([BG, '-d', f'{v}d'], capture_output=True).stdout)}
        ok, msg = verify(cache[v][idx], C)
        below = Fraction(C) < Fraction(v - 20, 10)
        print(json.dumps({'v': v, 'idx': idx, 'C': C, 'verified': ok, 'C_below_(v-20)/10': below, 'msg': msg}), flush=True)
        nok += ok
    print(f'CHECKED {len(claims)} claims, {nok} verified')
    assert nok == len(claims) or '--expect-fail' in sys.argv
