"""Count subcubic shapes by cherries minus close pairs, via dissymmetry.

Python 3.10+. No input data or external libraries. See SEVEN_COUNTS.md.
"""
from collections import Counter
from itertools import product
from math import comb, prod


def sizes(total, length, first=1):
    """Nondecreasing positive parts."""
    if length == 1:
        if total >= first:
            yield (total,)
        return
    for size in range(first, total // length + 1):
        for rest in sizes(total - size, length - 1, size):
            yield (size, *rest)


def groups(table, total, degree):
    """Unordered branch multisets with multiplicity of unlabelled choices."""
    for parts in sizes(total, degree):
        for keys in product(*(table[i] for i in parts)):
            if keys != tuple(sorted(keys)):
                continue
            multiplicities = Counter(keys)
            ways = prod(comb(table[k[0]][k] + r - 1, r)
                        for k, r in multiplicities.items())
            yield keys, ways


def branch_table(limit):
    # Key = (internal vertices, partial score, number of terminal children).
    # The missing parent edge contributes to degree, but the parent's
    # possible terminal status does not yet contribute to the score.
    table = [Counter() for _ in range(limit + 1)]
    table[1][1, 1, 0] = 1
    for size in range(2, limit + 1):
        for count in (1, 2):
            for keys, ways in groups(table, size - 1, count):
                t = sum(a == 1 for a, _, _ in keys)
                score = sum(s for _, s, _ in keys) - comb(t, 2)
                table[size][size, score, t] += ways
    return table


def unrooted(table, order):
    # All vertices here are INTERNAL vertices of the phylogenetic tree.
    # In this smaller tree, "terminal" means degree one (a cherry parent).
    vertices, edges, oriented = Counter(), Counter(), Counter()
    for degree in (1, 2, 3):
        for keys, ways in groups(table, order - 1, degree):
            t = sum(a == 1 for a, _, _ in keys)
            score = sum(s for _, s, _ in keys) - comb(t, 2)
            if degree == 1:
                score += 1 - keys[0][2]
            vertices[score] += ways
    for (left, right), ways in groups(table, order, 2):
        a, s, k = left
        b, u, j = right
        score = s + u - (k if b == 1 else 0) - (j if a == 1 else 0)
        edges[score] += ways
        # Two orientations except for an identical pair of actual shapes.
        same = table[a][left] if left == right else 0
        oriented[score] += 2 * ways - same
    result = vertices + edges
    result.subtract(oriented)
    assert all(v >= 0 for v in result.values())
    return +result


def canonical(adj):
    """Only used by the small check. Minimize the encoding over all roots."""
    def rooted(i, parent):
        return '(' + ''.join(sorted(rooted(j, i) for j in adj[i] if j != parent)) + ')'
    return min(rooted(i, -1) for i in range(len(adj)))


def small_check(table):
    trees = {'(())': ((1,), (0,))}
    for order in range(2, 13):
        direct = Counter()
        for adj in trees.values():
            terminals = sum(len(row) == 1 for row in adj)
            pairs = sum(comb(sum(len(adj[j]) == 1 for j in row), 2) for row in adj)
            direct[terminals - pairs] += 1
        assert direct == unrooted(table, order)
        if order == 12:
            break
        larger = {}
        for adj in trees.values():
            for i, row in enumerate(adj):
                if len(row) < 3:
                    new = adj[:i] + (row + (order,),) + adj[i+1:] + ((i,),)
                    larger[canonical(new)] = new
        trees = larger


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    table = branch_table(30)
    small_check(table)
    print("Direct generation agrees in every score bin at internal orders 2 through 12.")
    print("leaves  all_shapes  score_le_5  required")
    total = 0
    for n in range(22, 34):
        counts = unrooted(table, n - 2)
        all_shapes = sum(counts.values())
        small = sum(v for s, v in counts.items() if s <= 5)
        required = all_shapes if n < 28 else small
        total += required
        print(f"{n:6d} {all_shapes:11d} {small:11d} {required:9d}")
    print("Total required:", total)


if __name__ == '__main__':
    main()
