"""Orchestrator's own checker for PS-A03 certificates, written without reading the project's checkers.
Model (DFKM 2015, §1): undirected graph, edge costs c_e > 0; player i picks a SIMPLE s_i-t_i path; Shapley sharing
c_e / n_e; social cost = sum of costs of used edges; pure NE = no player can strictly lower its cost by switching to
another simple path (others fixed). PoS = min over NE of cost / OPT, OPT = min social cost over all profiles.
Exact rationals throughout. Usage: python3 check_orch.py CERT.json [CERT2.json ...]"""
import sys, json, itertools
from fractions import Fraction as Fr

def simple_paths(adj, s, t):
    out, stack = [], [(s, [s])]
    while stack:
        v, path = stack.pop()
        if v == t:
            out.append(path); continue
        for w in adj[v]:
            if w not in path:
                stack.append((w, path + [w]))
    return [frozenset(frozenset((p[i], p[i + 1])) for i in range(len(p) - 1)) for p in out]

def check(cert):
    cost = {}
    for key, c in cert["edges"].items():
        u, v = key.split("|"); cost[frozenset((u, v))] = Fr(c)
    adj = {}
    for e in cost:
        u, v = tuple(e); adj.setdefault(u, set()).add(v); adj.setdefault(v, set()).add(u)
    players = [tuple(p) for p in cert["players"]]
    strat = [simple_paths(adj, s, t) if s != t else [frozenset()] for s, t in players]
    profiles = list(itertools.product(*strat))
    def social(prof):
        used = set().union(*prof); return sum(cost[e] for e in used)
    def share(i, path, prof):
        tot = Fr(0)
        for e in path:
            n = 1 + sum(1 for j, p in enumerate(prof) if j != i and e in p)
            tot += cost[e] / n
        return tot
    opt = min(social(p) for p in profiles)
    ne = []
    for prof in profiles:
        stable = True
        for i in range(len(players)):
            cur = share(i, prof[i], prof)
            if any(share(i, q, prof) < cur for q in strat[i] if q != prof[i]):
                stable = False; break
        if stable:
            ne.append(prof)
    best = min(social(p) for p in ne)
    return len(profiles), len(ne), best / opt

for fn in sys.argv[1:]:
    cert = json.load(open(fn))
    nprof, nne, pos = check(cert)
    claim = Fr(cert["PoS"])
    print(f"{fn.split('/')[-1]}: profiles {nprof}, NE {nne}, PoS = {pos} ~ {float(pos):.10f}; claimed {claim}: "
          f"{'MATCH' if pos == claim else 'MISMATCH'}")
