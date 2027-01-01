"""Min-cut oracle in quarter-point units. Only the standard library is needed."""
from collections import Counter, deque
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import csv

BASE = Path(__file__).resolve().parents[1] / 'evidence'


def cut(delta, arcs, verify=False):
    """Return residual positive mass and a maximizing set, using integral Dinic flow."""
    assert sum(delta) == 0
    n = len(delta)
    src, sink = n, n+1
    c = [[0]*(n+2) for _ in range(n+2)]
    for u, v, w in arcs:
        assert u != v and w >= 0
        c[u][v] += w
    for i, a in enumerate(delta):
        c[src][i] = max(a,0)
        c[i][sink] = max(-a,0)
    total = left = sum(c[src])
    original = [r[:] for r in c] if verify else None
    adj = [[j for j in range(n+2) if c[i][j] or c[j][i]] for i in range(n+2)]

    def push(u, rem):
        if u == sink:
            return rem
        while pos[u] < len(adj[u]):
            v = adj[u][pos[u]]
            if c[u][v] and depth[v] == depth[u]+1:
                sent = push(v, min(rem, c[u][v]))
                if sent:
                    c[u][v] -= sent
                    c[v][u] += sent
                    return sent
            pos[u] += 1
        return 0

    while True:
        depth = [-1]*(n+2)
        depth[src] = 0
        q = deque([src])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if c[u][v] and depth[v] < 0:
                    depth[v] = depth[u]+1
                    q.append(v)
        if depth[sink] < 0:
            break
        pos = [0]*(n+2)
        while (sent := push(src, total)):
            left -= sent
    S = frozenset(i for i in range(n) if depth[i] >= 0)
    assert left == sum(delta[i] for i in S)-sum(w for u,v,w in arcs if u in S and v not in S)
    if verify:
        for i in range(n+2):
            assert min(c[i]) >= 0
            assert all(original[i][j] + original[j][i] == c[i][j]+c[j][i] for j in range(n+2))
            expected = total-left if i==src else left-total if i==sink else 0
            assert sum(original[i])-sum(c[i]) == expected
    return left, S


class Graph:
    def __init__(self, size, policy='ties', minimum=0):
        with (BASE/f'arena_{size}_{policy}.csv').open(encoding='utf-8', newline='') as fp:
            reader = csv.reader(fp)
            self.names = next(reader)[6:]
            rows = [(u, v, *map(int, vals)) for u,v,*vals in reader]
        while True:
            counts = Counter()
            for u,v,n,*_ in rows:
                counts[u] += n
                counts[v] += n
            if min(counts.values()) >= minimum:
                break
            rows = [r for r in rows if min(counts[r[0]],counts[r[1]]) >= minimum]
        self.models = sorted(counts)
        idx = {u:i for i,u in enumerate(self.models)}
        self.m = m = len(idx)
        self.J = k = len(self.names)
        self.N = sum(r[2] for r in rows)
        self.d = [[0]*m for _ in range(k)]
        self.human = []
        self.flex = {t:([0]*m, []) for t in ['pair','battle']}
        for a, b, n, h, l, r, *js in rows:
            assert a < b and n >= 1 and len(js)==k and 0 <= h <= n*4
            assert 0 <= l <= min(js) <= max(js) <= r <= n*4
            u,v = idx[a],idx[b]
            self.human.extend([(u,v,4*n-h),(v,u,h)])
            for j, c in enumerate(js):
                self.d[j][u] += c-h
                self.d[j][v] -= c-h
            for name, lo, hi in [('pair',min(js),max(js)),('battle',l,r)]:
                d, arcs = self.flex[name]
                d[u] += lo-h
                d[v] -= lo-h
                arcs.append((v,u,hi-lo))

    def fixed(self, mix, q=F(1), verify=False):
        """mix maps judge index to probability. q denotes retained human mass."""
        assert 0 <= q <= 1 and sum(mix.values()) == 1 and min(mix.values()) >= 0
        denom = lcm(q.denominator, *(x.denominator for x in mix.values()))
        n = int((1-q)*denom)
        vec = [sum(int(x*denom)*self.d[j][i] for j,x in mix.items()) for i in range(self.m)]
        a, s = cut(vec, [(u,v,w*n) for u,v,w in self.human if w*n], verify)
        return F(a, 4*denom), s

    def adaptive(self, which, q=F(1), verify=False):
        denom = q.denominator
        d, arcs = self.flex[which]
        caps = [(u,v,w*denom) for u,v,w in arcs]
        caps += [(u,v,w*(denom-q.numerator)) for u,v,w in self.human]
        a, s = cut([x*denom for x in d], caps, verify)
        return F(a, 4*denom), s

    def row(self, S, q):
        """Cut value for every pure judge, in points."""
        x = (1-q)*sum(w for u,v,w in self.human if u in S and v not in S)
        return tuple(F(sum(d[u] for u in S)-x,4) for d in self.d)

    def test_mix(self, q, weights, cuts):
        value, _ = self.fixed(weights, q, True)
        assert sum(t for t, s in cuts)==1 and min(t for t,s in cuts)>=0
        assert all(all(0 <= i < self.m for i in s) for t,s in cuts)
        z = [0]*self.J
        for t, s in cuts:
            z = [x+t*y for x,y in zip(z,self.row(s,q))]
        assert value == min(z)
        return value
