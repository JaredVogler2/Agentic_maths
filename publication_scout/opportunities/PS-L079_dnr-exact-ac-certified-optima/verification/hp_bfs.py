"""High-precision (mpmath, 50 digits) backward/forward sweep from exact rational data, to arbitrate tiny float
discrepancies. Prints loss in kW and the final update size. Usage: python3 hp_bfs.py <case.m> 'a,b,c,d,e' ..."""
import sys, os
import mpmath as mp
mp.mp.dps = 50
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'work', 'common'))
from mpcase import load
d = load(sys.argv[1]); n = d['n']; br = d['branches']; m = len(br)
F = lambda q: mp.mpf(q.numerator) / q.denominator
S = [mp.mpc(F(d['Pd'][i]), F(d['Qd'][i])) for i in range(n)]
Z = [mp.mpc(F(b[2]), F(b[3])) for b in br]; E = [(b[0], b[1]) for b in br]
for arg in sys.argv[2:]:
    opens = set(int(t) - 1 for t in arg.split(','))
    adj = [[] for _ in range(n)]
    for k in range(m):
        if k not in opens:
            u, v = E[k]; adj[u].append((v, k)); adj[v].append((u, k))
    order = [0]; par = [-1]*n; pbr = [-1]*n; seen = [False]*n; seen[0] = True
    for u in order:
        for v, k in adj[u]:
            if not seen[v]: seen[v] = True; par[v] = u; pbr[v] = k; order.append(v)
    V = [mp.mpc(1)]*n
    for it in range(20000):
        I = [mp.conj(S[i]/V[i]) for i in range(n)]
        for u in reversed(order[1:]): I[par[u]] += I[u]
        Vn = [mp.mpc(1)]*n
        for u in order[1:]: Vn[u] = Vn[par[u]] - Z[pbr[u]]*I[u]
        dv = max(abs(Vn[i]-V[i]) for i in range(n)); V = Vn
        if dv < mp.mpf('1e-40'): break
    I = [mp.conj(S[i]/V[i]) for i in range(n)]
    for u in reversed(order[1:]): I[par[u]] += I[u]
    loss = sum(Z[pbr[u]].real*abs(I[u])**2 for u in order[1:]) * F(d['baseMVA'])*1000
    print(sorted(k+1 for k in opens), 'loss_kW', mp.nstr(loss, 20), 'iters', it, 'last dv', mp.nstr(dv, 3))
