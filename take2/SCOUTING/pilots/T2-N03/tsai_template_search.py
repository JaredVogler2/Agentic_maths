#!/usr/bin/env python3
"""Exhaustive search of Tsai-template graphs (T2-N03 pilot, 2026-09-26).

H4 = House of Graphs 51085 (Tsai's 30-vertex core; unique plane embedding since suppressing its four degree-2
vertices gives a 3-connected graph). Its four degree-2 vertices lie on the unique 12-face. A *template filling*
puts k new vertices and new edges inside that 12-face so that every new face has size 5, 8 or 11
(= 2 mod 3; this is what Tsai's Grinberg argument for G7 needs), and the result has minimum degree >= 3.
All fillings with k <= KMAX are enumerated by recursive face splitting (chords, or a new vertex joined to >= 2
vertices of the face), deduplicated with nauty-labelg and filtered with ./hypo_check -f.
Validation: k = 4 must reproduce Tsai's G7, G8 (HoG 51071, 51073).
Usage: tsai_template_search.py KMAX
"""
import itertools, json, os, subprocess, sys
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tsai_template'); os.makedirs(OUT, exist_ok=True)
OK = {5, 8, 11}


def load(i):
    al = json.load(open(os.path.join(HERE, 'data', f'hog_{i}.json')))['adjacencyList']
    G = nx.Graph(); G.add_nodes_from(range(len(al)))
    for u, nb in enumerate(al):
        for w in nb:
            G.add_edge(u, w)
    return G


def canon(lines):
    if not lines:
        return []
    return subprocess.run(['nauty-labelg', '-q'], input='\n'.join(lines) + '\n', capture_output=True,
                          text=True).stdout.split()


def main():
    KMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    H = load(51085); n0 = H.number_of_nodes()
    ok, emb = nx.check_planarity(H); seen = set(); faces = []
    for u, w in emb.edges():
        if (u, w) not in seen:
            faces.append(emb.traverse_face(u, w, mark_half_edges=seen))
    big = [f for f in faces if len(f) == 12]; assert len(big) == 1
    base = set(frozenset(e) for e in H.edges())
    finals = {k: [] for k in range(KMAX + 1)}
    stats = {'nodes': 0}

    def rec(todo, added, nnew):
        stats['nodes'] += 1
        if not todo:
            G = H.copy(); G.add_nodes_from(range(n0, n0 + nnew)); G.add_edges_from(tuple(e) for e in added)
            if min(d for _, d in G.degree()) >= 3:
                finals[nnew].append(nx.to_graph6_bytes(G, header=False).decode().strip())
            return
        f, rest = todo[0], todo[1:]; s = len(f)
        if s < 5:
            return                                   # can never be split into faces of size >= 5
        if s in OK:
            rec(rest, added, nnew)                   # keep f as a final face
        for i in range(s):                           # chord f[i]-f[j]
            for j in range(i + 2, s):
                if i == 0 and j == s - 1:
                    continue
                e = frozenset((f[i], f[j]))
                if len(e) < 2 or e in base or e in added or j - i + 1 < 5 or s - (j - i) + 1 < 5:
                    continue                         # exact pruning: a part of size < 5 is dead
                rec([f[i:j + 1], f[j:] + f[:i + 1]] + rest, added | {e}, nnew)
        if nnew < KMAX:                              # new vertex x joined to f[p] for p in P (|P| >= 2)
            x = n0 + nnew
            for d in range(2, s // 3 + 1):          # every gap >= 3 (else a dead face of size < 5)
                for P in itertools.combinations(range(s), d):
                    if len({f[p] for p in P}) < d:
                        continue
                    if any(((P[(t + 1) % d] - P[t]) % s or s) < 3 for t in range(d)):
                        continue
                    nf = []
                    for t in range(d):
                        p, q = P[t], P[(t + 1) % d]
                        seg = f[p:q + 1] if q > p else f[p:] + f[:q + 1]
                        nf.append(seg + [x])
                    rec(nf + rest, added | {frozenset((x, f[p])) for p in P}, nnew + 1)

    rec([list(big[0])], frozenset(), 0)
    known = dict(zip(canon([nx.to_graph6_bytes(load(i), header=False).decode().strip()
                            for i in (51071, 51073, 51074, 51092)]), ('51071', '51073', '51074', '51092')))
    lines = [f'H4 = HoG 51085: n={n0}, 12-face = {big[0]}', f'recursion nodes: {stats["nodes"]}']
    allhits = []
    for k in range(KMAX + 1):
        u = sorted(set(canon(finals[k])))
        r = subprocess.run([os.path.join(HERE, 'hypo_check'), '-f'], input='\n'.join(u) + '\n', capture_output=True, text=True)
        hits = canon(r.stdout.split()); allhits += hits
        lines.append(f'k={k} (order {n0 + k}): fillings={len(finals[k])} non-isomorphic={len(u)} :: {r.stderr.strip()} '
                     f':: hypohamiltonian non-isomorphic={len(set(hits))} known HoG ids among them={[known[h] for h in set(hits) if h in known]}')
    open(os.path.join(OUT, 'hits.g6'), 'w').write('\n'.join(sorted(set(allhits))) + '\n')
    open(os.path.join(OUT, 'summary.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
