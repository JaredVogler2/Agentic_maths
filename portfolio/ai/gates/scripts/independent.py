"""Independent integer maximum-closure and unweighted matching checks."""
from collections import deque
from fractions import Fraction as F


def maxflow(graph, source, sink):
    """Dinic blocking flows. Each adjacency item is [neighbor, capacity, reverse index]."""
    total = 0
    while True:
        level = [-1]*len(graph)
        level[source] = 0
        q = deque([source])
        while q:
            u = q.popleft()
            for v, cap, _ in graph[u]:
                if cap and level[v] == -1:
                    level[v] = level[u]+1
                    q.append(v)
        if level[sink] < 0:
            return total, {i for i, d in enumerate(level) if d >= 0}
        cur = [0]*len(graph)

        def send(u, available):
            if u == sink:
                return available
            while cur[u] < len(graph[u]):
                edge = graph[u][cur[u]]
                v, capacity, j = edge
                if capacity and level[v] == level[u]+1:
                    f = send(v, min(capacity, available))
                    if f:
                        edge[1] -= f
                        graph[v][j][1] += f
                        return f
                cur[u] += 1
            return 0

        while send(source, 1):
            total += 1


def closure(left, right, eta):
    p, q = eta.numerator, eta.denominator
    n, m = len(left), len(right)
    source, sink = q*(n+m), q*(n+m)+1
    graph = [[] for _ in range(sink+1)]
    infinity = q*n+1

    def arc(a, b, cap):
        graph[a].append([b, cap, len(graph[b])])
        graph[b].append([a, 0, len(graph[a])-1])

    for i in range(n+m):
        for level in range(q):
            node = q*i+level
            if level:
                arc(node, node-1, infinity)
            if i < n:
                arc(source, node, 1)
            else:
                arc(node, sink, 1)
    # Build comparisons afresh using the recorded count vectors.
    for i, (t, r) in enumerate(left):
        for j, (u, s) in enumerate(right):
            if any(y > x for x, y in zip(r, s)):
                continue
            shift = 0 if t == u else p
            for level in range(shift, q):
                arc(q*i+level, q*(n+j)+level-shift, infinity)

    flow, side = maxflow(graph, source, sink)
    levels = [sum(q*i+ell in side for ell in range(q)) for i in range(n+m)]
    assert sum(levels[:n])-sum(levels[n:]) == q*n-flow

    def gate(t, r):
        cap = 0
        for (u, s), level in zip(left, levels):
            if level > cap and all(x <= y for x, y in zip(r, s)):
                cap = max(cap, level-(p if t != u else 0))
        return cap

    accepted_a = sum(gate(t, r) for t, r in left)
    accepted_b = sum(gate(t, r) for t, r in right)
    assert accepted_a-accepted_b == q*n-flow
    return F(accepted_a, q), F(accepted_b, q)


def cardinality(edges, nright):
    """Hopcroft-Karp-style layered augmentations using only incidence."""
    n = len(edges)
    mate_l, mate_r = [-1]*n, [-1]*nright
    size = 0
    while True:
        dist = [0 if v == -1 else -1 for v in mate_l]
        q = deque(i for i, t in enumerate(dist) if t == 0)
        exposed = False
        while q:
            i = q.popleft()
            for j in edges[i]:
                v = mate_r[j]
                if v < 0:
                    exposed = True
                elif dist[v] < 0:
                    dist[v] = dist[i]+1
                    q.append(v)
        if not exposed:
            return size

        def augment(i):
            for j in edges[i]:
                v = mate_r[j]
                if v == -1 or (dist[v] == dist[i]+1 and augment(v)):
                    mate_l[i], mate_r[j] = j, i
                    return True
            dist[i] = -1
            return False

        prev = size
        for i in range(n):
            if mate_l[i] == -1 and augment(i):
                size += 1
        assert size > prev
