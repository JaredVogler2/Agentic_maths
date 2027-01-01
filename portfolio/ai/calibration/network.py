"""Offline finite-panel arithmetic. Raw counts used only through the CC BY score table."""
from collections import Counter, deque
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent / 'evidence'
M = 'ACDGLV'
E = tuple(''.join(x) for x in combinations(M, 2))
CUTS = tuple(''.join(x) for i in range(1, len(M)) for x in combinations(M, i))
W = json.loads((ROOT / 'witnesses.json').read_bytes())


@dataclass(frozen=True)
class Cell:
    q: int
    turn: int
    e: str
    label: str
    w: int
    t: int
    l: int

    @property
    def count(self):
        return self.w + self.t + self.l

    @property
    def auto(self):
        return F({'W': 2, 'T': 1, 'I': 1, 'L': 0}[self.label], 2)

    def human(self, flexible=False):
        if self.count == 0:
            return F(0), F(1)
        if flexible:
            vals = [v for v, n in zip((F(1), F(1, 2), F(0)), (self.w, self.t, self.l)) if n]
            return min(vals), max(vals)
        x = F(2*self.w+self.t, 2*self.count)
        return x, x


def cells():
    with (ROOT / 'scores.csv').open(encoding='ascii', newline='') as f:
        source = csv.reader(f)
        assert next(source) == 'question turn pair auto wins ties losses'.split()
        return tuple(Cell(int(q), int(t), e, l, int(w), int(a), int(b))
                     for q, t, e, l, w, a, b in source)


class Panel:
    def __init__(self, rows, flexible=False, edits=None):
        self.n, self.fixed, self.cap, self.auto, self.inc = (Counter() for _ in range(5))
        for cell in rows:
            e = cell.e
            a, b = cell.human(flexible)
            self.fixed[e] += a
            self.cap[e] += b - a
            self.auto[e] += cell.auto
            self.n[e] += 1
            self.inc[e] += int(cell.label == 'I')
        for e, count in (edits or {}).items():
            assert type(count) is int and abs(count) <= self.inc[e]
            self.auto[e] -= F(count, 2)
        self.j = self.totals(self.auto)
        self.obs = Counter()
        for e in E:
            u, v = e
            self.obs[u] += self.fixed[e]
            self.obs[v] += self.n[e] - self.fixed[e] - self.cap[e]

    def totals(self, first):
        a = Counter()
        for e in E:
            u, v = e
            a[u] += first[e]
            a[v] += self.n[e] - first[e]
        return a

    def gap(self, S):
        return (sum(self.j[x] - self.obs[x] for x in S) -
                sum(self.cap[e] for e in E if e[0] in S or e[1] in S))

    def check_completion(self, first):
        for e in E:
            assert self.fixed[e] <= first[e] <= self.fixed[e] + self.cap[e]
        h = self.totals(first)
        assert sum(h.values()) == sum(self.n.values()) == sum(self.j.values())
        return sum(abs(h[x] - self.j[x]) for x in M)/2

    def complete(self):
        """Edmonds-Karp on pair and model nodes. Returns a closest score vector in TV."""
        f = Counter()
        for e in E:
            f['s', e] = self.cap[e]
            for x in e:
                f[e, x] = self.cap[e]
        for x in M:
            f[x, 't'] = max(0, self.j[x] - self.obs[x])
        residual = f.copy()
        adj = {x: [] for x in ('s', 't', *M, *E)}
        for x, y in f:
            adj[x].append(y)
            adj[y].append(x)
        while True:
            prev = {'s': None}
            queue = deque(['s'])
            while queue and 't' not in prev:
                u = queue.popleft()
                for v in adj[u]:
                    if residual[u, v] > 0 and v not in prev:
                        prev[v] = u
                        queue.append(v)
            if 't' not in prev:
                break
            path = []
            x = 't'
            while x != 's':
                path.append((prev[x], x))
                x = prev[x]
            amount = min(residual[pair] for pair in path)
            for u, v in path:
                residual[u, v] -= amount
                residual[v, u] += amount
        # Send leftover points to first endpoint. All its useful capacity is exhausted.
        first = {e: self.fixed[e] + self.cap[e] - residual[e[1], e] for e in E}
        tv = self.check_completion(first)
        assert tv == sum(residual[x, 't'] for x in M)
        return tv, first
