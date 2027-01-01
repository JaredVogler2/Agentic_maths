"""Independent checks of scalar curves and the matched task subset."""
from collections import Counter, deque
from itertools import combinations, product


def matched_counts(tab, both, gate, uncertain):
    """Enumerate reachable credit counts by choosing quality rows directly.

    Bit k of reachable[j] means that some choice of j rows for the shared
    successes earns k passes. The other rows go to the other trial slots.
    """
    reachable = [1] + [0] * both
    for index, n in enumerate(tab):
        interaction, generation = divmod(index, 3)
        states = {"I": (interaction,), "G": (generation,),
                  "IG": (interaction, generation)}[gate]
        choices = {int(all(v == 0 for v in states))}
        if uncertain and 1 not in states:
            choices.add(1)
        for _ in range(n):
            for j in range(both, 0, -1):
                for credit in choices:
                    reachable[j] |= reachable[j-1] << credit
    return {k for k in range(both + 1) if (reachable[both] >> k) & 1}


def matched_control():
    """Brute force three quality rows, all target sizes and missing ratings."""
    checks = 0
    for rows in product(range(9), repeat=3):
        tab = [rows.count(i) for i in range(9)]
        for uncertain in (False, True):
            # Explicitly fill every unknown Interaction or Generation label.
            variants = []
            for row in rows:
                axes = [(0, 1) if uncertain and v == 2 else (int(v == 0),)
                        for v in divmod(row, 3)]
                variants.append([(i, g, i*g) for i, g in product(*axes)])
            complete = list(product(*variants))
            for both in range(4):
                for k, gate in enumerate(("I", "G", "IG")):
                    direct = {sum(table[r][k] for r in selected) for table in complete
                              for selected in combinations(range(3), both)}
                    assert direct == matched_counts(tab, both, gate, uncertain)
                    checks += 1
    assert checks == 17496
    return checks


def transport(rows):
    """Recover the entire lead curve by compressed min-cost matching.

    Each row is a pair of counters of success counts by rank in one cell.
    Supply enters the cell's chain at an A rank and exits at a B rank. Steps
    down in rank cost zero. A layer shared across cells costs one to enter.
    Thus a unit routed from one rank to another can match exactly when B's
    rank is no larger, and its minimum cost is the cell-mismatch indicator.
    Integer path decompositions recover actual matchings in both directions.
    """
    supply = sum(sum(a.values()) for a, b in rows)
    graph = [[], []]
    source, sink = 0, 1

    def add_node():
        graph.append([])
        return len(graph) - 1

    def edge(u, v, cost, cap=supply):
        if cap:
            graph[u].append([v, cost, cap, len(graph[v])])
            graph[v].append([u, -cost, 0, len(graph[u]) - 1])

    ranks = sorted({x for pair in rows for side in pair for x in side})
    hubs = {x: add_node() for x in ranks}
    for left, right in rows:
        last = None
        for x in ranks:
            node = add_node()
            edge(source, node, 0, left[x])
            edge(node, sink, 0, right[x])
            if last is not None:
                edge(node, last, 0)
            edge(node, hubs[x], 1)
            edge(hubs[x], node, 0)
            last = node

    # After each distance computation send a blocking flow along tight arcs.
    # Each new reverse arc is also tight, so the remaining residual paths
    # cannot have smaller marginal cost. Reverse costs may be negative.
    increments = Counter()
    previous = 0
    while True:
        infinity = len(graph) + 1
        distance = [infinity] * len(graph)
        distance[source] = 0
        todo = deque([source])
        in_queue = {source}
        while todo:
            u = todo.popleft()
            in_queue.remove(u)
            for v, cost, cap, _ in graph[u]:
                if cap and distance[u] + cost < distance[v]:
                    distance[v] = distance[u] + cost
                    if v not in in_queue:
                        todo.append(v)
                        in_queue.add(v)
        if distance[sink] == infinity:
            break
        assert distance[sink] >= previous
        previous = distance[sink]
        # Restrict tight paths to the fewest hops to avoid zero-cost cycles.
        hops = [-1] * len(graph)
        hops[source] = 0
        todo = deque([source])
        while todo:
            u = todo.popleft()
            for v, cost, cap, _ in graph[u]:
                if cap and hops[v] < 0 and distance[v] == distance[u] + cost:
                    hops[v] = hops[u] + 1
                    todo.append(v)
        assert 0 < hops[sink] < 400  # finite audit, guard recursion depth
        next_edge = [0] * len(graph)

        def send(u, units):
            if u == sink:
                return units
            while next_edge[u] < len(graph[u]):
                arc = graph[u][next_edge[u]]
                v, cost, cap, reverse = arc
                if cap and hops[v] == hops[u] + 1 and distance[v] == distance[u] + cost:
                    moved = send(v, min(units, cap))
                    if moved:
                        arc[2] -= moved
                        graph[v][reverse][2] += moved
                        return moved
                next_edge[u] += 1
            return 0

        amount = send(source, supply)
        assert amount
        while amount:
            increments[previous] += amount
            amount = send(source, supply)
    unmatched = supply - sum(increments.values())
    increments.pop(0, None)
    return unmatched, dict(increments)


def brute_force(curve):
    """Exhaust all 2-cell, 2-call, 2-rank marginal panels and linkages.

    Enumerate successful subsets and admissible credit grids directly, also
    checking a non-reciprocal value. This check does not use transport.
    """
    grids = {}
    for price, den in ((0, 1), (1, 3), (1, 2), (2, 3), (1, 1)):
        grid = range(den + 1)
        grids[price, den] = [(a, b, c, d) for a, b, c, d in product(grid, repeat=4)
                             if a >= b and c >= d and max(abs(a-c), abs(b-d)) <= price]
    options = {}
    for s, passes in product(range(3), repeat=2):
        options[s, passes] = {tuple(sum((v >= passes) == k for v in subset) for k in (0, 1))
                              for subset in combinations(range(2), s)}
    diffs = {}
    for a, b in product(options, repeat=2):
        diffs[a, b] = {(v[0]-w[0], v[1]-w[1]) for v in options[a] for w in options[b]}
    optima = {}
    for row in set().union(*diffs.values()):
        for other in set().union(*diffs.values()):
            v = row + other
            optima[v] = {key: max(sum(x*y for x, y in zip(v, g)) for g in gates)
                         for key, gates in grids.items()}

    total, linked = 0, 0
    for left, right in product(diffs, repeat=2):
        possible = [optima[r1 + r2] for r1 in diffs[left] for r2 in diffs[right]]
        total += 1
        linked += len(possible)
        for fn in (min, max):
            # At each cell both signed success counts sum to a constant.
            # Lexicographic min/max puts exactly least/most credit at rank 0.
            cdf = [[0, fn(diffs[row])[0], sum(fn(diffs[row]))] for row in (left, right)]
            base, terms = curve(cdf)
            for price, den in grids:
                lead = den * base + sum(mult * min(den, h*price) for h, mult in terms.items())
                assert lead == fn(v[price, den] for v in possible)
    return total, linked, len(grids)
