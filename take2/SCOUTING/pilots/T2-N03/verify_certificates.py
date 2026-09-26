#!/usr/bin/env python3
"""Independent verification of known planar hypohamiltonian graphs (T2-N03 pilot, 2026-09-26).

For each graph (House of Graphs adjacency lists in data/hog_<id>.json, plus controls):
  1. structure (networkx): simple/symmetric, planarity (check_planarity), vertex connectivity, girth (own BFS),
     degree sequence, face-size multiset of the (unique, 3-connected) planar embedding;
  2. method A: C program ./hypo_check -c (exhaustive DFS; emits a Hamiltonian cycle of every G - v);
     every emitted cycle is re-checked here edge by edge;
  3. method B: OR-tools CP-SAT AddCircuit (1 worker): G must be INFEASIBLE (no Hamiltonian cycle),
     every G - v must be FEASIBLE; the CP-SAT cycles are re-checked edge by edge as well.
Writes certificates/<name>.hypo_check.txt and certificates/summary.json.
"""
import json, os, subprocess, sys, time
from collections import deque
import networkx as nx
from ortools.sat.python import cp_model

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, 'certificates'); os.makedirs(CERT, exist_ok=True)


def load_hog(i):
    d = json.load(open(os.path.join(HERE, 'data', f'hog_{i}.json')))
    al = d['adjacencyList']
    G = nx.Graph(); G.add_nodes_from(range(len(al)))
    for u, nb in enumerate(al):
        for w in nb:
            assert u in al[w], f'asymmetric adjacency {u}-{w}'
            assert w != u
            G.add_edge(u, w)
    return G


def girth(G):
    best = float('inf')
    for s in G:
        dist = {s: 0}; par = {s: None}; q = deque([s])
        while q:
            u = q.popleft()
            for w in G[u]:
                if w not in dist:
                    dist[w] = dist[u] + 1; par[w] = u; q.append(w)
                elif par[u] != w:
                    best = min(best, dist[u] + dist[w] + 1)
    return best


def faces(G):
    ok, emb = nx.check_planarity(G)
    if not ok:
        return None
    seen = set(); sizes = []
    for u, w in emb.edges():
        if (u, w) in seen:
            continue
        f = emb.traverse_face(u, w, mark_half_edges=seen)
        sizes.append(len(f))
    hist = {}
    for s in sizes:
        hist[s] = hist.get(s, 0) + 1
    return dict(sorted(hist.items()))


def is_ham_cycle(G, cyc, removed=None):
    target = set(G.nodes()) - ({removed} if removed is not None else set())
    if len(cyc) != len(target) or set(cyc) != target:
        return False
    return all(G.has_edge(cyc[k], cyc[(k + 1) % len(cyc)]) for k in range(len(cyc)))


def cpsat_ham(G, removed=None, tlimit=600.0):
    nodes = [v for v in G.nodes() if v != removed]
    idx = {v: k for k, v in enumerate(nodes)}
    m = cp_model.CpModel(); arcs = []; lit = {}
    for u, w in G.edges():
        if removed in (u, w):
            continue
        for a, b in ((u, w), (w, u)):
            x = m.NewBoolVar(f'x{a}_{b}'); lit[(a, b)] = x; arcs.append((idx[a], idx[b], x))
    m.AddCircuit(arcs)
    s = cp_model.CpSolver(); s.parameters.num_workers = 1; s.parameters.max_time_in_seconds = tlimit
    st = s.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        succ = {a: b for (a, b), x in lit.items() if s.Value(x)}
        cyc = [nodes[0]]
        while len(cyc) < len(nodes):
            cyc.append(succ[cyc[-1]])
        return 'FEASIBLE', cyc
    return s.StatusName(st), None


def run_c(G, name):
    g6 = nx.to_graph6_bytes(G, header=False).decode().strip()
    exe = os.path.join(HERE, 'hypo_check')
    out = subprocess.run([exe, '-c'], input=g6 + '\n', capture_output=True, text=True, timeout=1200).stdout
    open(os.path.join(CERT, f'{name}.hypo_check.txt'), 'w').write(f'graph6: {g6}\n' + out)
    ham = None; cyc_ok = True; none = []
    for line in out.splitlines():
        if line.startswith('graph '):
            ham = 'hamiltonian=1' in line
            if ham:
                cyc = list(map(int, line.split('cycle:')[1].split()))
                cyc_ok &= is_ham_cycle(G, cyc)
        elif line.strip().startswith('G-'):
            v = int(line.split(':')[0].strip()[2:]); rest = line.split(':')[1].split()
            if rest == ['NONE']:
                none.append(v)
            else:
                cyc_ok &= is_ham_cycle(G, list(map(int, rest)), removed=v)
    return g6, ham, none, cyc_ok


def main():
    names = sys.argv[1:] or ['hog_51071', 'hog_51073', 'hog_17030', 'hog_17052', 'hog_1431', 'petersen', 'dodecahedron']
    res = {}
    for name in names:
        if name.startswith('hog_'):
            G = load_hog(int(name[4:]))
        elif name == 'petersen':
            G = nx.petersen_graph()
        else:
            G = nx.dodecahedral_graph()
        G = nx.convert_node_labels_to_integers(G)
        r = {'n': G.number_of_nodes(), 'm': G.number_of_edges(),
             'planar': nx.check_planarity(G)[0], 'connectivity': nx.node_connectivity(G), 'girth': girth(G),
             'degrees': dict(sorted({d: sum(1 for _, x in G.degree() if x == d) for _, d in G.degree()}.items())),
             'faces': faces(G)}
        t0 = time.time(); g6, hamA, noneA, cycA = run_c(G, name); r['methodA_seconds'] = round(time.time() - t0, 2)
        r.update({'graph6': g6, 'A_G_hamiltonian': hamA, 'A_vertices_without_cycle': noneA, 'A_all_cycles_valid': cycA})
        t0 = time.time(); stG, cyc = cpsat_ham(G)
        r['B_G_status'] = stG
        if cyc is not None:
            r['B_G_cycle_valid'] = is_ham_cycle(G, cyc)
        bad = []
        for v in G.nodes():
            st, cyc = cpsat_ham(G, removed=v)
            if st != 'FEASIBLE' or not is_ham_cycle(G, cyc, removed=v):
                bad.append((v, st))
        r['B_vertices_without_cycle'] = bad; r['methodB_seconds'] = round(time.time() - t0, 2)
        r['HYPOHAMILTONIAN_A'] = (hamA is False) and not noneA and cycA
        r['HYPOHAMILTONIAN_B'] = (stG == 'INFEASIBLE') and not bad
        res[name] = r
        print(name, json.dumps(r), flush=True)
    json.dump(res, open(os.path.join(CERT, 'summary.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
