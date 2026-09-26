"""Karabas-Macajova-Nedela-Skoviera (arXiv:2106.12205, proof of Thm 5.1/5.3) Kochol-type superposition, girth 7 version.
Builds the quotient Q (106 vertices: 86 cubic + 20 vertices of degree 5 = the slots W) and expansions G = Q with every
slot replaced by a cubic 5-pole. By the flow-contraction lemma, if Q has no nowhere-zero Z2xZ2-flow then EVERY expansion
is non-3-edge-colourable (contracting each 5-pole back to a vertex maps a 3-edge-colouring = NZ Z2^2-flow of G to one of Q)."""
import itertools, networkx as nx
from snarklib import petersen, mcgee

P_n, P_E = petersen()
PG = nx.Graph(P_E)

def find_parameters():
    # independent decycling triple {u,v,w} (pairwise distance 2 = non-adjacent in Petersen)
    trip = None
    for S in itertools.combinations(range(10), 3):
        if any(PG.has_edge(a, b) for a, b in itertools.combinations(S, 2)): continue
        H = PG.copy(); H.remove_nodes_from(S)
        if nx.is_tree(H): trip = S; break
    # two edges x1x2, x3x4: endpoints of distinct edges non-adjacent, {x1..x4} decycling
    pair = None
    for e, f in itertools.combinations(P_E, 2):
        if set(e) & set(f): continue
        if any(PG.has_edge(a, b) for a in e for b in f): continue
        H = PG.copy(); H.remove_nodes_from(list(e) + list(f))
        if nx.is_tree(H): pair = (e, f); break
    # a 6-cycle whose complement is a spanning tree
    cyc = None
    for c in nx.simple_cycles(PG.to_directed()):
        if len(c) == 6:
            H = PG.copy(); H.remove_edges_from([(c[i], c[(i + 1) % 6]) for i in range(6)])
            if nx.is_tree(H): cyc = c; break
    return trip, pair, cyc

def build_Q():
    trip, pair, cyc = find_parameters()
    u, v, w = trip; (x1, x2), (x3, x4) = pair
    V = {}; E = []; W = []   # vertex labels -> ids
    def vid(lbl):
        if lbl not in V: V[lbl] = len(V)
        return V[lbl]
    def build_F(tag):
        """F = K - {u1,u3}; returns (S1 inner endpoints, S2 inner endpoints). K = P1 + (P2 - x1x2 - x3x4) + P3 with
        v1=x1 -> z1, w1=x2 -> z2, v3=x3 -> z3, w3=x4 -> z4."""
        ident = {(1, v): 'z1', (1, w): 'z2', (3, v): 'z3', (3, w): 'z4', (2, x1): 'z1', (2, x2): 'z2', (2, x3): 'z3', (2, x4): 'z4'}
        lab = lambda c, a: (tag, ident.get((c, a), (c, a)))
        S = {1: [], 3: []}
        for c in (1, 2, 3):
            for a, b in P_E:
                if c == 2 and {a, b} in ({x1, x2}, {x3, x4}): continue
                if c in (1, 3) and u in (a, b):
                    other = b if a == u else a
                    S[c].append(vid(lab(c, other))); continue
                E.append((vid(lab(c, a)), vid(lab(c, b))))
        for z in ('z1', 'z2', 'z3', 'z4'): W.append(vid((tag, z)))
        return S[1], S[3]
    # base Petersen with 6-cycle cyc = (c0..c5); e_i = c_i c_{i+1}; paper's v_i = common vertex of e_{i-1}, e_i = c_i
    c = cyc
    T = PG.copy(); T.remove_edges_from([(c[i], c[(i + 1) % 6]) for i in range(6)])
    Fs = {i: build_F('F%d' % i) for i in (1, 2, 4, 5)}   # e1,e2,e4,e5 replaced
    base = lambda a: vid(('B', a))
    for i in (0, 1, 3, 4): W.append(base(c[i]))
    # tree edges
    for a, b in T.edges(): E.append((base(a), base(b)))
    # plain cycle edges e0 = c0c1, e3 = c3c4
    E.append((base(c[0]), base(c[1]))); E.append((base(c[3]), base(c[4])))
    # superedge e_i = c_i c_{i+1}: S1 side -> c_i, S2 side -> c_{i+1}
    side = {}
    for i in (1, 2, 4, 5):
        S1, S2 = Fs[i]; side[(i, c[i])] = S1; side[(i, c[(i + 1) % 6])] = S2
    for i in (1, 2, 4, 5):
        for end in (c[i], c[(i + 1) % 6]):
            if end in (c[0], c[1], c[3], c[4]):     # a slot: attach the 3 connector edges directly
                for y in side[(i, end)]: E.append((base(end), y))
    # Z at c2 (between F1 and F2) and c5 (between F4 and F5): vertex z = base(c2) takes one edge from each connector
    for zc, (i, j) in ((c[2], (1, 2)), (c[5], (4, 5))):
        A = side[(i, zc)]; B = side[(j, zc)]
        E.append((base(zc), A[0])); E.append((base(zc), B[0]))
        E.append((A[1], B[1])); E.append((A[2], B[2]))
    n = len(V)
    return n, E, W, {'triple': trip, 'pair': pair, 'cycle': cyc}

def pole_mcgee():
    """McGee graph minus a path x-y-z; returns (k vertices, internal edges, attachment list of 5 local vertices)."""
    n, E = mcgee(); G = nx.Graph(E)
    y = 0; x, z = sorted(G[y])[:2]
    keep = [a for a in range(n) if a not in (x, y, z)]; loc = {a: i for i, a in enumerate(keep)}
    att = [loc[a] for a in G[x] if a != y] + [loc[a] for a in G[y] if a not in (x, z)] + [loc[a] for a in G[z] if a != y]
    IE = [(loc[a], loc[b]) for a, b in E if a in loc and b in loc]
    return len(keep), IE, att

def pole_tree():
    """path p-q-r with attachments p,p,q,r,r (3 vertices)."""
    return 3, [(0, 1), (1, 2)], [0, 0, 1, 2, 2]

def expand(Q, poles, perms):
    """poles[slot] = (k, IE, att); perms[slot] = permutation of the 5 Q-edges at the slot onto att positions."""
    n, E, W, _ = Q
    Wset = {s: i for i, s in enumerate(W)}
    newid = {}; nn = 0
    for a in range(n):
        if a not in Wset: newid[a] = nn; nn += 1
    base_of = {}
    NE = []
    for s in W:
        k, IE, att = poles[s]; base_of[s] = nn; nn += k
        NE += [(base_of[s] + a, base_of[s] + b) for a, b in IE]
    cnt = {s: 0 for s in W}
    # order of Q-edges at each slot = order of appearance in E
    for a, b in E:
        ends = []
        for x in (a, b):
            if x in Wset:
                k, IE, att = poles[x]; j = perms[x][cnt[x]]; cnt[x] += 1
                ends.append(base_of[x] + att[j])
            else: ends.append(newid[x])
        NE.append(tuple(sorted(ends)))
    assert all(v == 5 for v in cnt.values())
    return nn, sorted(NE)
