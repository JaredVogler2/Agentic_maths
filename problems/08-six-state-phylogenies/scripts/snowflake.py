"""The 18-leaf snowflake obstruction, checked directly by state spans.

Python 3.10+, standard library only. No insertion or quartet routines.
"""
from collections import Counter, defaultdict
from itertools import permutations, product

C = range(3)
# Fixed names on the original tree. The 'tip' index is independent of color.
TIPS = [(i, t) for i in C for t in range(2)]
TAXA = {f'L{i}{t}{k}' for i, t in TIPS for k in C}


def make_tree(arm, tip, twig, swapped=False):
    """Map each edge to its color, or None for a pendant edge.

    Center X, arm vertices A, roots B of the six 3-leaf branches,
    and cherry parents P. The new arms are named by the omitted color.
    """
    edges = {('X', f'A{i}'): arm[i] for i in C}
    inv = {color: i for i, color in enumerate(arm)}
    for i, t in TIPS:
        owner = inv[3-arm[i]-tip[i, t]] if swapped else i
        name = f'{i}{t}'
        root, parent = 'B'+name, 'P'+name
        edges[f'A{owner}', root] = tip[i, t]
        edges[root, parent] = twig[i, t]
        edges[root, 'L'+name+'0'] = None
        edges[parent, 'L'+name+'1'] = None
        edges[parent, 'L'+name+'2'] = None
    return edges


def graph(edges, omit=-1):
    adj = defaultdict(set)
    for (x, y), color in edges.items():
        if color != omit:
            adj[x].add(y)
            adj[y].add(x)
    return adj


def component(adj, root):
    seen, todo = {root}, [root]
    while todo:
        for v in adj[todo.pop()] - seen:
            seen.add(v)
            todo.append(v)
    return seen


def check_tree(edges):
    adj = graph(edges)
    assert len(edges) == len(adj)-1 == 33 and component(adj, 'X') == set(adj)
    assert {v for v in adj if len(adj[v]) == 1} == TAXA
    assert all(len(adj[v]) == 3 for v in adj.keys()-TAXA)
    for v in adj:
        colors = [color for e, color in edges.items() if v in e and color is not None]
        assert len(colors) == len(set(colors))
    assert Counter(edges.values()) == {None: 18, 0: 5, 1: 5, 2: 5}
    return adj


def character(edges, color):
    adj = graph(edges, omit=color)
    groups = {frozenset(component(adj, leaf) & TAXA) for leaf in TAXA}
    assert len(groups) == 6
    return groups


def span(adj, group):
    """Prune every unmarked leaf until only the Steiner subtree remains."""
    live = set(adj)
    while True:
        remove = {v for v in live-group if len(adj[v] & live) <= 1}
        if not remove:
            return live
        live -= remove


def disjoint(adj, groups):
    used = set()
    for group in groups:
        vertices = span(adj, group)
        if not used.isdisjoint(vertices):
            return False
        used.update(vertices)
    return True


def splits(adj):
    result = set()
    for u in adj:
        for v in adj[u]:
            reduced = dict(adj)
            reduced[u] = adj[u] - {v}
            result.add(frozenset(component(reduced, u) & TAXA))
    return result


def enumerate_colorings():
    # All color permutations on the three central edges. Both orders of the
    # two remaining colors are possible at each arm. Each twig then has two
    # choices, since only its own tip color is forbidden there.
    for arm in permutations(C):
        for orders in product(*(permutations([c for c in C if c != a]) for a in arm)):
            tip = {(i, t): orders[i][t] for i, t in TIPS}
            for choices in product(*([c for c in C if c != tip[e]] for e in TIPS)):
                yield arm, tip, dict(zip(TIPS, choices, strict=True))


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    total = balanced = checked = 0
    for arm, tip, twig in enumerate_colorings():
        total += 1
        if Counter(twig.values()) != {0: 2, 1: 2, 2: 2}:
            continue
        balanced += 1
        old = make_tree(arm, tip, twig)
        new = make_tree(arm, tip, twig, swapped=True)
        a, b = check_tree(old), check_tree(new)
        assert splits(a) != splits(b)
        for c in C:
            groups = character(old, c)
            assert groups == character(new, c)
            assert disjoint(a, groups) and disjoint(b, groups)
        checked += 1
    assert total == 6 * 2**3 * 2**6 and checked == balanced > 0
    print('Proper colorings:', total)
    print('Five edges of each color:', balanced)
    print('Colorings with a distinct compatible alternative:', checked, 'of', balanced)
    print('PASS. All three partitions preserved and vertex spans disjoint on both trees.')


if __name__ == '__main__':
    main()
