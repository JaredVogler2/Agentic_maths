"""Implementation A: backward/forward sweep (BFS) for a radial configuration, constant-power loads,
pure-Python complex arithmetic. Returns losses (p.u.), min/max |V|, iterations."""
import sys, json, time
sys.path.insert(0, '../common'); sys.path.insert(0, 'common')
from mpcase import load

def setup(d):
    n = d['n']
    S = [complex(float(d['Pd'][i]), float(d['Qd'][i])) for i in range(n)]
    Z = [complex(float(b[2]), float(b[3])) for b in d['branches']]
    E = [(b[0], b[1]) for b in d['branches']]
    return n, S, Z, E

def bfs(n, S, Z, E, closed, V0=1.0, tol=1e-13, maxit=200):
    adj = [[] for _ in range(n)]
    for k in closed:
        u, v = E[k]; adj[u].append((v, k)); adj[v].append((u, k))
    order = [0]; par = [-1] * n; pbr = [-1] * n; seen = [False] * n; seen[0] = True
    for u in order:
        for v, k in adj[u]:
            if not seen[v]:
                seen[v] = True; par[v] = u; pbr[v] = k; order.append(v)
    if len(order) != n:
        return None
    V = [complex(V0)] * n
    for it in range(1, maxit + 1):
        I = [(S[i] / V[i]).conjugate() for i in range(n)]  # load current drawn
        for u in reversed(order[1:]):
            I[par[u]] += I[u]
        # now I[u] (u != 0) = current in branch par[u]->u
        Vn = [complex(V0)] * n
        for u in order[1:]:
            Vn[u] = Vn[par[u]] - Z[pbr[u]] * I[u]
        dv = max(abs(Vn[i] - V[i]) for i in range(n)); V = Vn
        if dv < tol:
            break
    Ib = [(S[i] / V[i]).conjugate() for i in range(n)]
    for u in reversed(order[1:]):
        Ib[par[u]] += Ib[u]
    loss = sum(Z[pbr[u]].real * abs(Ib[u]) ** 2 for u in order[1:])
    vm = [abs(x) for x in V]
    return loss, min(vm), max(vm), it, V

if __name__ == '__main__':
    case, trees, out = sys.argv[1:4]
    d = load(case); n, S, Z, E = setup(d); m = len(E); base = float(d['baseMVA']) * 1000
    T = json.load(open(trees)); t0 = time.time(); res = []
    for opens in T:
        s = set(o - 1 for o in opens)
        loss, vmin, vmax, it, _ = bfs(n, S, Z, E, [k for k in range(m) if k not in s])
        res.append([opens, loss * base, vmin, vmax, it])
    json.dump(res, open(out, 'w'))
    res.sort(key=lambda r: r[1])
    print('BFS: configurations evaluated', len(res), 'time %.1fs' % (time.time() - t0), 'max iters', max(r[4] for r in res))
    for r in res[:10]:
        print(r[0], '%.6f kW' % r[1], 'Vmin %.6f' % r[2])
