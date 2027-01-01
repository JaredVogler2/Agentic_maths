"""Offline checks for the unbounded-degree extension. Python 3.10+, standard library."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import prod
import json


def transform(s):
    return 2*s/(2-s)


def moment_check():
    # Unordered rational branch lists, including deterministic terminal states.
    alphabet = list(product((F(i, 8) for i in (1, 2, 3, 4)),
                            (F(i, 8) for i in (0, 1, 4, 7, 8))))
    count = 0
    for d in range(1, 6):
        for pairs in combinations_with_replacement(alphabet, d):
            if sum(p for p, s in pairs) > 1:
                continue
            count += 1
            q = prod(1-p*s for p, s in pairs)
            h = transform(1-q)
            assert q >= F(1, 4) and h <= F(6, 5)
            weights = [(p*prod(1-pj*sj for j, (pj, sj) in enumerate(pairs) if j != i),
                        transform(s)) for i, (p, s) in enumerate(pairs)]
            assert sum(w*y for w, y in weights) >= h - h*h
            assert sum(w*y**8*(16-y) for w, y in weights) >= h**8*(16+2*h)
    return count


def verify_tree(edges, weights, level, threshold):
    # Edges are (parent, child), the root is vertex zero, child labels start at 1.
    n = len(edges)
    children = [[] for _ in range(n+1)]
    parent = {}
    for a, v in edges:
        children[a].append(v)
        parent[v] = a
    p = {v: F(w, 24) for v, w in enumerate(weights, 1)}
    reach = {0: F(1)}
    expand = set()
    queried, rare, large, ordinary = set(), set(), set(), set()
    for v in range(n+1):
        if v not in reach:
            continue
        if reach[v] <= F(1, 2**level):
            rare.add(v)
        elif len(children[v]) > threshold:
            large.add(v)
        elif not children[v]:
            ordinary.add(v)
        else:
            expand.add(v)
            for w in children[v]:
                queried.add(w)
                reach[w] = reach[v]*p[w]
    if not (rare or large):
        return None
    keep = rare | large
    for v in reversed(range(1, n+1)):
        if v in keep:
            keep.add(parent[v])
    # Dynamic calculation by conditioning on no ordinary winning leaf.
    no_win, s, cost = {}, {}, {}
    changes = 0
    for v in reversed(range(n+1)):
        if v in ordinary:
            no_win[v] = F(0)
        elif v in large:
            no_win[v] = F(1)
            s[v] = 1-prod(1-p[w] for w in children[v])/2
            cost[v] = len(children[v])*(1-s[v])
        elif v in rare:
            no_win[v], s[v], cost[v] = F(1), F(1), F(0)
        elif v in expand:
            no_win[v] = prod(1-p[w]+p[w]*no_win[w] for w in children[v])
            if v not in keep:
                continue
            probs = {w: p[w]*no_win[w]/(1-p[w]+p[w]*no_win[w])
                     for w in children[v] if w in keep}
            changes += sum(x != p[w] for w, x in probs.items())
            failure = prod(1-x*s[w] for w, x in probs.items())
            s[v] = 1-failure
            cost[v] = failure*sum((1-x+x*cost[w])/(1-x*s[w]) for w, x in probs.items())
    # Separate exhaustive count on original outcomes. Average over all auxiliary
    # coins analytically, including cases with more than one large stop reached.
    raw_h = raw_ok = raw_unresolved = raw_cost = cases = 0
    coins = 1 << len(large)
    for word in range(1 << n):
        reached = {0}
        possible = {0}
        cert = [0]*(n+1)
        weight = coins
        for v in range(1, n+1):
            edge = bool(word & (1 << (v-1)))
            weight *= weights[v-1] if edge else 24-weights[v-1]
            if edge and parent[v] in reached:
                reached.add(v)
            if (edge or v not in queried) and parent[v] in possible:
                possible.add(v)
        if ordinary & reached:
            continue
        raw_h += weight
        definite = any(not children[v] and v in reached for v in queried)
        unresolved = not definite and any(not children[v] for v in possible)
        raw_unresolved += unresolved*weight
        if rare & reached or any(reached.intersection(children[v]) for v in large & reached):
            continue
        fail_weight = weight >> len(large & reached)
        raw_ok += fail_weight
        cases += 1
        assert not any(not children[v] for v in reached)
        # Minimum number of failures in the original tree's failure certificate.
        for v in reversed(range(n+1)):
            cert[v] = sum(cert[w] if w in reached else 1 for w in children[v])
        failed = sum(1 for v in keep-reached if parent[v] in reached)
        failed += sum(len(children[v]) for v in large & reached)
        assert cert[0] >= failed
        raw_cost += fail_weight*failed
    assert no_win[0] == F(raw_h, coins*24**n)
    assert s[0] == 1-F(raw_ok, raw_h)
    assert cost[0] == F(raw_cost, raw_h)
    assert raw_unresolved <= 2*(raw_h-raw_ok)
    return cases, changes, bool(rare and large), len(large) >= 2


def small():
    models = [
        ([0,0,1,1,2,2,2,3,5,7], [12,12,8,12,5,7,12,12,9,11]),
        ([0,0,1,1,1,2,2,2,3,4,8], [12,11,4,8,10,3,9,12,7,9,12]),
        ([0,0,0,1,2,3,3,4,6,7], [5,7,12,12,6,10,12,6,5,10]),
        ([0,0,1,2,2,3,3,3,3,5,9,10], [12,9,11,9,12,3,4,6,11,5,7,12]),
        ([0,1,1,2,3,3,4,5,5,5,6], [11,10,10,7,10,12,3,7,6,11,12]),
    ]
    out = dict(settings=0, inputs=0, failure_certificate_checks=0,
               modified_probabilities=0, mixed_frontiers=0, several_large_stops=0)
    # The auxiliary thresholds 1, 2, 3 stress mixed frontiers without requiring
    # enormous exhaustive examples. They test the recursion, not the asymptotics.
    for parents, weights in models:
        edges = [(a, v) for v, a in enumerate(parents, 1)]
        for level in range(1, 7):
            for threshold in sorted(set((1, 2, 3, level**9))):
                res = verify_tree(edges, weights, level, threshold)
                if res:
                    out["settings"] += 1
                    out["inputs"] += 1 << len(edges)
                    for name, value in zip(tuple(out)[2:], res):
                        out[name] += value
    return out

def compressed():
    # Uneven degrees with exactly one expected passing child and a true huge-degree
    # stop. Independently update by raising full child failure probabilities to the
    # number of branches, never expanding individual edges.
    with localcontext() as context:
        context.prec = 105
        count = vertices = 0
        worst = 0
        for level in (8, 32, 128, 512, 1024):
            for cycle in ((1,), (2, 1), (1, 3, 6), (4, 12, 2, 5)):
                for huge in (False, True):
                    remaining = level
                    layers = []
                    while remaining > (level//3 if huge else 0):
                        step = cycle[len(layers) % len(cycle)]
                        layers.append((remaining, 1 << step))
                        remaining -= step
                    if remaining > 0:
                        degree = level**9+1
                        s = 1-(1-Decimal(1)/degree)**degree/2
                        cost = degree*(1-s)
                        assert cost >= Decimal(degree)/8
                    else:
                        s, cost = Decimal(1), Decimal(0)
                    for length, degree in reversed(layers):
                        other_failed = (1-s/degree)**(degree-1)
                        s, cost = 1-(1-s/degree)**degree, (degree-1+cost)*other_failed
                        h = transform(s)
                        factor = (length**2*h + length**9*h**8)/cost
                        worst = max(worst, factor)
                        assert cost >= Decimal(degree)/8
                        vertices += 1
                    count += 1
        return dict(trees=count, regular_node_types=vertices, max_length=1024,
                    max_degree=1024**9+1, max_observed_potential_to_cost=float(worst))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    print(json.dumps(dict(rational_branches=moment_check(), enumerated=small(),
                          compressed=compressed()), sort_keys=True, indent=2))

