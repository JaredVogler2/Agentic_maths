# Which of the polytopes attaining ssb=30 is combinatorially the cyclic polytope C4(10)? (facets via Gale evenness)
import re, itertools, networkx as nx
def gale(N, d):
    out = []
    for S in itertools.combinations(range(N), d):
        b = [1 if i in S else 0 for i in range(N)]; s = ''.join(map(str, b)); ok = True
        for m in re.finditer(r'(?<=0)1+(?=0)', s):
            if len(m.group()) % 2: ok = False
        if ok: out.append(S)
    return out
def inc(F):
    G = nx.Graph()
    for i, f in enumerate(F):
        for v in f: G.add_edge(('f', i), ('v', v))
    for n in G: G.nodes[n]['t'] = n[0]
    return G
C = gale(10, 4); print("C4(10) facets:", len(C))
GC = inc(C)
for line in open('/tmp/claude-0/data/big_facets.txt'):
    tag, nf, ok, rest = line.split(' ', 3)
    if tag in ('i190611', 'i202437', 'i242395'):
        nums = [int(x) for x in re.findall(r'\d+', rest.replace('np.int32', ''))]
        F = [tuple(nums[i:i+4]) for i in range(0, len(nums), 4)]
        print(tag, "isomorphic to C4(10):", nx.is_isomorphic(GC, inc(F), node_match=lambda a, b: a['t'] == b['t']))
