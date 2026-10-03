"""Assumption-based controls of t15sat encoding (K9 constraint dropped so a K9-containing graph is admissible)."""
import random, networkx as nx
import t15sat
from t15sat import KjoinDG
from pysat.solvers import Cadical153
cap = {}
orig = Cadical153
class Cap(orig):
    def __init__(self, bootstrap_with=None, **kw):
        cap['cl'] = bootstrap_with; super().__init__(bootstrap_with=[[1, -1]], **kw)
    def solve(self, assumptions=[]): return True
t15sat.Cadical153 = Cap
HE = KjoinDG(1)
_, _, pool = t15sat.solve(15, HE, "build only", extra_k9=False, budget=104)
cl = cap['cl']
# indices: 0,1 = Z; X = 2..6, Y = 7..12 (y1 = 7), p = 13, q = 14
def assign(NW, T, IW):
    rows = sorted(zip(IW, T), key=lambda r: [r[0]] + [int(v in r[1]) for v in range(15)], reverse=True)
    IW = [r[0] for r in rows]; T = [r[1] for r in rows]
    a = []
    for v in range(15):
        a.append(pool.id(('w', v)) if v in NW else -pool.id(('w', v)))
        for i in range(3): a.append(pool.id(('t', i, v)) if v in T[i] else -pool.id(('t', i, v)))
    for i in range(3): a.append(pool.id(('iw', i)) if IW[i] else -pool.id(('iw', i)))
    return a
def graph(NW, T, IW):
    G = nx.Graph(HE); G.add_nodes_from(range(19))
    for v in NW: G.add_edge(15, v)
    for i in range(3):
        for v in T[i]: G.add_edge(16 + i, v)
        if IW[i]: G.add_edge(16 + i, 15)
    return G
def col9(G):
    if max(len(c) for c in nx.find_cliques(G))>=10: return False
    order = sorted(G.nodes, key=lambda v: -G.degree(v)); col = {}
    def bt(k):
        if k == len(order): return True
        v = order[k]; used = {col[u] for u in G[v] if u in col}
        for c in range(9):
            if c not in used:
                col[v] = c
                if bt(k + 1): return True
                del col[v]
        return False
    return bt(0)
s = orig(bootstrap_with=cl)
NW = {0, 1, 2, 3, 4, 5, 6, 13}; T = [{0, 1, 2, 3, 4, 5, 6, 13}, {0, 1, 7, 8, 9, 10, 11, 12}, {0, 1, 2, 3, 4, 7, 8, 9}]; IW = [1, 1, 1]
G = graph(NW, T, IW)
print("control 1 (K10-containing, budget 104): e=", G.number_of_edges(), "omega=", max(len(c) for c in nx.find_cliques(G)),
      "9-col:", col9(G), "encoding accepts:", s.solve(assumptions=assign(NW, T, IW)), flush=True)
random.seed(1); agree = tested = noncol = 0
for _ in range(400):
    NW = set(random.sample(range(15), random.choice([6, 7]))); IW = [1, 1, 1]
    T = [set(random.sample(range(15), random.choice([8, 8, 9]))) for i in range(3)]
    G = graph(NW, T, IW)
    if G.number_of_edges() > 104 or min(d for _, d in G.degree()) < 9: continue
    c = col9(G); acc = s.solve(assumptions=assign(NW, T, IW)); tested += 1; noncol += (not c)
    agree += (acc == (not c))
print(f"control 2: {tested} random admissible graphs, {noncol} non-9-colourable, encoding agrees with independent colourer on {agree}/{tested}")
