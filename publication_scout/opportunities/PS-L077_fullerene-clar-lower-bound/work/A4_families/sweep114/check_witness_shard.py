"""Independent witness checker for the sweep (F03): regenerates all fullerenes on v vertices with buckygen and reads
the binary witness file written by work/A2_cengine/clarbound -w.  For every graph it checks FROM THE DEFINITION that
the witness is a Clar cover with k >= ceil((v-20)/10) hexagons: each listed hexagon is a 6-face of the plane graph
(faces recomputed here from the rotation system), hexagons pairwise disjoint, the partner array is a perfect
matching of G - V(H) using only edges of G.  Prints and asserts the number of graphs checked."""
import sys, subprocess
BG = '/home/user/Agentic_maths/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1/buckygen'
v = int(sys.argv[1]); wfile = sys.argv[2]; RESMOD = sys.argv[4] if len(sys.argv) > 4 else None
# Optional 3rd argument: JSON list of known violators {v, idx, C} (each certified separately by verify_clar_value.py).
# A graph whose witness has k < T is accepted only if it is listed with C == k.
import json
known = {(c['v'], c['idx']): c['C'] for c in json.load(open(sys.argv[3]))} if len(sys.argv) > 3 else {}
below = []
T = -(-(v - 20) // 10)
data = subprocess.run([BG, '-d', f'{v}d'] + ([RESMOD] if RESMOD else []), capture_output=True).stdout
W = open(wfile, 'rb').read()
pos = 15; wp = 0; ngraphs = 0; mink = 99
assert data[:15] == b'>>planar_code<<'
while pos < len(data):
    n = data[pos]; pos += 1
    nb = []
    for u in range(n):
        row = list(data[pos:pos + 3]); assert data[pos + 3] == 0; pos += 4
        nb.append([x - 1 for x in row])
    # faces: walk u->w, then at w turn to the neighbour preceding u in w's rotation (opposite orientation
    # to the C code, which is fine: faces of a plane graph are the same set either way)
    hexfaces = set(); seen = set()
    for u in range(n):
        for w in nb[u]:
            if (u, w) in seen: continue
            f = []; a, b = u, w
            while (a, b) not in seen:
                seen.add((a, b)); f.append(a)
                i = nb[b].index(a); c = nb[b][(i - 1) % 3]; a, b = b, c
            if len(f) == 6: hexfaces.add(frozenset(f))
    k = W[wp]; wp += 1
    used = [False] * n
    for j in range(k):
        h = W[wp:wp + 6]; wp += 6
        assert frozenset(h) in hexfaces and len(set(h)) == 6, ('not a hexagonal face', ngraphs)
        for x in h:
            assert not used[x], ('hexagons overlap', ngraphs); used[x] = True
    partner = W[wp:wp + n]; wp += n
    for x in range(n):
        if used[x]: continue
        p = partner[x]
        assert p < n and not used[p] and partner[p] == x and p in nb[x] and p != x, ('bad matching', ngraphs)
    if k < T:
        assert known.get((v, ngraphs)) == k, ('witness too small and not a listed violator', ngraphs, k, T)
        below.append((ngraphs, k))
    mink = min(mink, k); ngraphs += 1
assert wp == len(W)
print(f'shard={RESMOD} v={v}: CHECKED {ngraphs} graphs; every witness is a valid Clar cover; all have >= {T} = ceil((v-20)/10) hexagons'
      f' except listed violators {below} (min k in witnesses {mink})')
