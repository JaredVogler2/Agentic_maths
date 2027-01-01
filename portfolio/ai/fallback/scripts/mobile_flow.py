"""Construct optimal reached-mismatch schedules with arbitrary stopping payoffs.

Call schedule(goals, arms, budget, payoffs). Labels are positions 0,...,m-1.
arms[i][j] is a binary success flag. payoffs[i] is the value of first success
at arm i and payoffs[-1] is the value of total failure. The integer budget
caps the number of requests crossing goal classes by the stopping time.
Returns the exact total over m requests and an explicit list of label tuples.
"""
from fractions import Fraction as F
from itertools import permutations, product
from math import lcm
from random import Random


class Network:
    def __init__(self):
        self.nodes = 0
        self.edges = []

    def node(self):
        self.nodes += 1
        return self.nodes-1

    def edge(self, u, v, cap, cost=0):
        self.edges.extend(([u, v, cap, cost], [v, u, 0, -cost]))
        return len(self.edges)-2

    def paths(self, source):
        """Bellman-Ford. With no source this also certifies residual optimality."""
        dist = [0 if source is None or u == source else None for u in range(self.nodes)]
        pred = [None]*self.nodes
        for _ in range(self.nodes):
            changed = False
            for j, (u, v, cap, cost) in enumerate(self.edges):
                if cap and dist[u] is not None and (dist[v] is None or dist[u]+cost < dist[v]):
                    dist[v] = dist[u]+cost
                    pred[v] = j
                    changed = True
            if not changed:
                return dist, pred
        raise RuntimeError("Negative-cost cycle")

    def solve(self, s, t, demand):
        cost = 0
        while demand:
            dist, pred = self.paths(s)
            if pred[t] is None:
                raise ValueError("No feasible completion")
            path = []
            v = t
            while v != s:
                j = pred[v]
                path.append(j)
                v = self.edges[j][0]
            amount = min(demand, min(self.edges[j][2] for j in path))
            for j in path:
                self.edges[j][2] -= amount
                self.edges[j ^ 1][2] += amount
            demand -= amount
            cost += dist[t]*amount
        self.paths(None)
        return cost


def evaluate(goals, arms, terminal, table):
    value = crossed = 0
    for row in table:
        for j, label in enumerate(row):
            if arms[j][label]:
                break
        else:
            j = len(arms)
        value += terminal[j]
        crossed += len({goals[k] for k in row[:j+1]}) > 1
    return value, crossed


def schedule(goals, arms, budget, payoffs):
    m, h = len(goals), len(arms)
    values = tuple(map(F, payoffs))
    if m < 1 or h < 2 or len(values) != h+1 or not isinstance(budget, int) or budget < 0:
        raise ValueError("Check dimensions and nonnegative integer budget")
    if any(len(arm) != m or not set(arm) <= {0, 1} for arm in arms):
        raise ValueError("Each arm needs one binary outcome per label")
    den = lcm(*(p.denominator for p in values))
    groups = {}
    for i, tag in enumerate(goals):
        groups.setdefault(tag, []).append(i)

    net = Network()
    source, sink, bypass = (net.node() for _ in range(3))
    terminals = [net.node() for _ in values]
    base = [net.node() for _ in values]
    for j, pay in enumerate(values):
        cap = sum(arms[j]) if j < h else m
        net.edge(terminals[j], base[j], cap, -int(den*pay))
        if j < h:
            net.edge(base[j+1], base[j], m-cap)
    net.edge(base[0], sink, m)

    # Store local exits so an optimal integral flow can be decoded to permutations.
    exits = []
    for group in groups.values():
        u = net.node()
        net.edge(source, u, len(group))
        for j, arm in enumerate(arms):
            v = net.node()
            cap = sum(arm[i] for i in group)
            exits.append((net.edge(u, terminals[j], cap), group, j))
            net.edge(u, v, len(group)-cap)
            u = v
        exits.append((net.edge(u, terminals[-1], len(group)), group, h))
    net.edge(source, bypass, min(m, budget))
    for j, node in enumerate(terminals):
        exits.append((net.edge(bypass, node, m), range(m), j))
    optimum = F(-net.solve(source, sink, m), den)

    available = [set(range(m)) for _ in arms]
    table = []
    for link, group, terminal in exits:
        for _ in range(net.edges[link+1][2]):
            row = [None]*h
            for j in range(min(terminal+1, h)):
                i = next(x for x in group if x in available[j] and arms[j][x] == (j == terminal))
                available[j].remove(i)
                row[j] = i
            table.append(row)
    for row in table:
        for j, x in enumerate(row):
            if x is None:
                row[j] = min(available[j])
                available[j].remove(row[j])
    laws = tuple(sorted(tuple(row) for row in table))
    assert all(sorted(column) == list(range(m)) for column in zip(*laws))
    value, actual = evaluate(goals, arms, values, laws)
    assert value == optimum and actual <= budget
    return optimum, laws


def check():
    """Exhaust complete schedules on small inputs and check wider cascades."""
    from mobile_policy import envelope
    rng = Random(20270101)
    exact = extended = 0
    for m, h in ((2, 4), (3, 3), (3, 4), (3, 5), (4, 3), (7, 6), (12, 8)):
        for _ in range(12):
            goals = [rng.randrange(m) for _ in range(m)]
            arms = [[rng.choice((0, 0, 0, 1)) for _ in range(m)] for _ in range(h)]
            if m <= 4:
                values = [rng.randrange(-8, 9) for _ in range(h+1)]
                all_points = [evaluate(goals, arms, values, tuple(zip(range(m), *cols)))
                              for cols in product(permutations(range(m)), repeat=h-1)]
                for k in range(m+1):
                    best = max(v for v, c in all_points if c <= k)
                    assert schedule(goals, arms, k, values)[0] == best
                    exact += 1
            price = F(rng.randrange(11), 10)
            result = envelope([(goals, arms)])
            for k in range(m+1):
                score = [0]*(h-1)+[1-price, -price]
                best, _ = schedule(goals, arms, k, score)
                assert result.net(price, k) == best
                extended += 1
    print("Independent flow. Exhaustive payoff tests", exact, "and analytic comparisons", extended)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    check()
    print("Example total and label tuples",
          schedule("abc", ((0, 0, 1), (0, 0, 1), (0, 1, 1)), 1, [0, 0, F(3, 4), F(-1, 4)]))
