"""Optional fresh search for all the upper certificates. Pure Python integers.

This is discovery code. scripts/links.py verifies the results without using
the solver. Multiple optima are allowed. No data or evidence file is modified.
"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict, deque

if __package__:
    from . import links
else:
    import links

INF = 10**12


class Network:
    def __init__(self):
        self.ids, self.edges, self.original = {}, [], []
        self.start, self.end = self.node("source"), self.node("sink")

    def node(self, key):
        if key not in self.ids:
            self.ids[key] = len(self.edges)
            self.edges.append([])
        return self.ids[key]

    def add(self, u, v, cost, cap, label=None):
        forward = [v, cost, cap, None]
        back = [u, -cost, 0, forward]
        forward[3] = back
        self.edges[u].append(forward)
        self.edges[v].append(back)
        self.original.append((u, forward, label))

    def distances(self):
        """Queue relaxation for signed residual costs."""
        dist = [INF] * len(self.edges)
        dist[self.start] = 0
        queue, waiting = deque([self.start]), set([self.start])
        while queue:
            u = queue.popleft()
            waiting.remove(u)
            for v, price, cap, _ in self.edges[u]:
                if cap and dist[v] > dist[u] + price:
                    dist[v] = dist[u] + price
                    if v not in waiting:
                        waiting.add(v)
                        queue.append(v)
        return dist

    def augment(self, dist):
        """Batch all shortest augmentations with a level graph on tight arcs."""
        sent = 0
        while True:
            levels = [-1] * len(self.edges)
            levels[self.start] = 0
            queue = deque([self.start])
            while queue:
                u = queue.popleft()
                for v, price, cap, _ in self.edges[u]:
                    if cap and levels[v] < 0 and dist[v] == dist[u] + price:
                        levels[v] = levels[u] + 1
                        queue.append(v)
            if levels[self.end] < 0:
                assert sent
                return sent
            at = [0] * len(self.edges)

            def push(u, amount):
                if u == self.end:
                    return amount
                while at[u] < len(self.edges[u]):
                    edge = self.edges[u][at[u]]
                    v, price, cap, rev = edge
                    if cap and levels[v] == levels[u] + 1 and dist[v] == dist[u] + price:
                        used = push(v, min(amount, cap))
                        if used:
                            edge[2] -= used
                            rev[2] += used
                            return used
                    at[u] += 1
                return 0

            while (amount := push(self.start, INF)):
                sent += amount

    def solve(self):
        curve = []
        while True:
            dist = self.distances()
            price = dist[self.end]
            if price == INF:
                return curve
            assert not curve or curve[-1][0] < price
            curve.append((price, self.augment(dist)))

    def decompose(self):
        """All active original arcs form a DAG for the search costs here."""
        adj = [[] for _ in self.edges]
        for u, edge, label in self.original:
            flow = edge[3][2]
            if flow:
                adj[u].append([edge[0], flow, label])
        pairs = Counter()
        while adj[self.start]:
            path, labels = [], []
            u = self.start
            while u != self.end:
                edge = adj[u][-1]
                path.append((u, edge))
                u, _, label = edge
                if label is not None:
                    labels.append(label)
                assert len(path) <= len(adj)
            assert len(labels) == 2
            amount = min(edge[1] for _, edge in path)
            pairs[tuple(labels)] += amount
            for u, edge in path:
                edge[1] -= amount
                if not edge[1]:
                    adj[u].pop()
        assert not any(adj)
        return [[i, j, n] for (i, j), n in sorted(pairs.items())]


def add_order(graph, vectors, costs):
    """Compress comparisons by mask. A chain within each mask can finish the descent."""
    levels = defaultdict(list)
    for mask, z in sorted(vectors):
        levels[mask].append(z)
    for (mask, z), u in vectors.items():
        for other, zs in levels.items():
            diff = other & ~mask
            if diff not in costs:
                continue
            # Strict decrease on a single chain. Cross-mask edges may keep the same rank.
            index = (bisect_left(zs, z) if mask == other else bisect_right(zs, z)) - 1
            if index >= 0:
                graph.add(u, vectors[other, zs[index]], costs[diff], INF)


def witness(data, req):
    kind, p, q, a, b, _, _ = req
    total = 795 * p + 732 * q
    graph = Network()
    resources = {}
    for side in (0, 1):
        rows, quotas = links.supplies(data, side, p, q, kind == "binary")
        cells = []
        for k, cap in enumerate(quotas):
            node = graph.node(("quota", side, k))
            cells.append(node)
            if side:
                graph.add(node, graph.end, 0, cap)
            else:
                graph.add(graph.start, node, 0, cap)
        for i, (cell, profile, count) in enumerate(rows):
            node = graph.node(("rank", profile))
            resources[profile] = node
            if side:
                graph.add(node, cells[cell], 0, count, i)
            else:
                graph.add(cells[cell], node, 0, count, i)
    if p:
        resources[0, 0] = node = graph.node(("rank", (0, 0)))
        graph.add(graph.start, node, 0, 3 * p, -1)
    # Minimize the N and X charges at interior prices a,b. Break ties by
    # minimizing the number of pairs paying either charge.
    scale = total + 1
    costs = {0: 0, 1: a * scale + 1, 2: b * scale + 1, 3: (a + b) * scale + 1}
    add_order(graph, resources, costs)
    curve = graph.solve()
    assert sum(count for price, count in curve) == total
    pairs = graph.decompose()
    _, single, both = links.verify(data, req, pairs)
    assert sum(cost * n for cost, n in curve) == single * costs[1] + both * costs[3]
    return pairs


def solve():
    data = links.panel()
    return {key: witness(data, req) for key, req in links.requests()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    found = solve()
    print("PASS", len(found), "freshly optimized and directly verified certificates")
