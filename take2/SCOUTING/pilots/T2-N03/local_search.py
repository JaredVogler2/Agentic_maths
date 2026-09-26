#!/usr/bin/env python3
"""Constructive-side pilot for T2-N03 (2026-09-26): systematic one-step local modifications of every known small
planar hypohamiltonian graph (House of Graphs data in data/), filtered by the exact checker ./hypo_check -f.

Operations (all applied inside the planar embedding, planarity re-checked by networkx afterwards):
  C1  contract one edge                                      (n-1)
  C2  contract two edges (only for seeds with n <= 34)       (n-2)
  DV  delete a vertex, add one edge between two former neighbours   (n-1)
  FV  new vertex inside a face joined to 3 or 4 boundary vertices   (n+1)
  SJ  subdivide a face edge, join the new vertex to another vertex of that face   (n+1)
  RG  subdivide two edges of one face and join the two new vertices ("rung")      (n+2)
Candidates must be planar, have minimum degree >= 3; they are deduplicated by nauty canonical labelling (labelg).
Output: local_search/candidates_<op>.g6 (not kept if large), local_search/hits.g6 and local_search/summary.txt.
"""
import itertools, json, os, subprocess, sys, time
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'local_search'); os.makedirs(OUT, exist_ok=True)


def load(path):
    al = json.load(open(path))['adjacencyList']
    G = nx.Graph(); G.add_nodes_from(range(len(al)))
    for u, nb in enumerate(al):
        for w in nb:
            G.add_edge(u, w)
    return G


def faces_of(G):
    ok, emb = nx.check_planarity(G)
    assert ok
    seen = set(); fs = []
    for u, w in emb.edges():
        if (u, w) not in seen:
            fs.append(emb.traverse_face(u, w, mark_half_edges=seen))
    return fs


def ok_graph(H):
    return min(d for _, d in H.degree()) >= 3 and nx.check_planarity(H)[0]


def g6(H):
    H = nx.convert_node_labels_to_integers(H)
    return nx.to_graph6_bytes(H, header=False).decode().strip()


def ops(G, name, allow_c2):
    n = G.number_of_nodes(); fs = faces_of(G)
    for u, v in G.edges():                              # C1 (+ C2)
        H = nx.contracted_nodes(G, u, v, self_loops=False)
        H = nx.Graph(H)
        if ok_graph(H):
            yield 'C1', H
        if allow_c2:
            for a, b in list(H.edges()):
                K = nx.Graph(nx.contracted_nodes(H, a, b, self_loops=False))
                if ok_graph(K):
                    yield 'C2', K
    for v in list(G.nodes()):                           # DV
        nb = list(G[v])
        for a, b in itertools.combinations(nb, 2):
            if G.has_edge(a, b):
                continue
            H = G.copy(); H.remove_node(v); H.add_edge(a, b)
            if ok_graph(H):
                yield 'DV', H
    for f in fs:
        fv = list(dict.fromkeys(f)); fe = [(f[i], f[(i + 1) % len(f)]) for i in range(len(f))]
        for k in (3, 4):                                # FV
            for T in itertools.combinations(fv, k):
                H = G.copy(); x = n; H.add_node(x); H.add_edges_from((x, t) for t in T)
                if ok_graph(H):
                    yield 'FV', H
        for (a, b) in fe:                               # SJ
            for c in fv:
                if c in (a, b):
                    continue
                H = G.copy(); x = n; H.remove_edge(a, b); H.add_edges_from([(a, x), (x, b), (x, c)])
                if ok_graph(H):
                    yield 'SJ', H
        for (a, b), (c, d) in itertools.combinations(fe, 2):   # RG
            H = G.copy(); x, y = n, n + 1
            H.remove_edge(a, b); H.remove_edge(c, d)
            H.add_edges_from([(a, x), (x, b), (c, y), (y, d), (x, y)])
            if ok_graph(H):
                yield 'RG', H


def canon(lines):
    if not lines:
        return []
    r = subprocess.run(['nauty-labelg', '-q'], input='\n'.join(lines) + '\n', capture_output=True, text=True)
    return r.stdout.split()


def main():
    t0 = time.time()
    seeds = sorted(f for f in os.listdir(os.path.join(HERE, 'data')) if f.startswith('hog_'))
    known = {}; cand = []; perop = {}
    for f in seeds:
        G = load(os.path.join(HERE, 'data', f))
        if not ok_graph(G):          # skip non-seeds (e.g. H4 with degree-2 vertices)
            continue
        known[f] = G.number_of_nodes()
        for op, H in ops(G, f, allow_c2=G.number_of_nodes() <= 34):
            cand.append(g6(H)); perop[op] = perop.get(op, 0) + 1
    known_canon = set(canon([g6(load(os.path.join(HERE, 'data', f))) for f in known]))
    uniq = sorted(set(canon(cand)))
    t1 = time.time()
    r = subprocess.run([os.path.join(HERE, 'hypo_check'), '-f'], input='\n'.join(uniq) + '\n', capture_output=True, text=True)
    hits = r.stdout.split()
    byn = {}
    for h in hits:
        byn.setdefault(ord(h[0]) - 63, []).append(h)
    open(os.path.join(OUT, 'hits.g6'), 'w').write('\n'.join(hits) + ('\n' if hits else ''))
    lines = [f'seeds (hypohamiltonian, planar, from House of Graphs): {json.dumps(known)}',
             f'candidates generated per operation (before dedup): {json.dumps(perop)}',
             f'unique candidates after nauty canonical labelling: {len(uniq)}',
             f'hypo_check: {r.stderr.strip()}',
             f'hypohamiltonian hits by order: { {k: len(v) for k, v in sorted(byn.items())} }',
             f'hits that are themselves seeds: {len(set(hits) & known_canon)}',
             f'time: generation+dedup {t1 - t0:.1f}s, checking {time.time() - t1:.1f}s']
    open(os.path.join(OUT, 'summary.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
