"""Count unlabelled unrooted binary shapes by leaves and cherries, n=19..23.

A leaf-weighted centroid is either a unique degree-three vertex with each
branch strictly smaller than half the leaves, or a unique equal-split edge.
At these sizes no cherry can straddle the center. Combine unordered branches
using combinations with repetition within each (size, cherries) bin.
"""
from collections import Counter
from itertools import combinations_with_replacement
from math import comb, prod

branch = {(1, 0): 1}


def join(n, degree):
    counts = Counter()
    for parts in combinations_with_replacement(branch, degree):
        if sum(s for s, c in parts) != n:
            continue
        if degree == 3 and 2 * max(s for s, c in parts) >= n:
            continue
        ways = prod(comb(branch[k]+m-1, m) for k, m in Counter(parts).items())
        counts[sum(c for s,c in parts) + int(n == 2)] += ways
    return counts


for n in range(2, 12):
    branch.update({(n, c): count for c, count in join(n, 2).items()})
for n in range(19, 24):
    counts = join(n, 3)
    if n % 2 == 0:
        half = {k: v for k, v in branch.items() if k[0] == n//2}
        for a, b in combinations_with_replacement(half, 2):
            counts[a[1]+b[1]] += half[a]*half[b] if a != b else comb(half[a]+1, 2)
    total = sum(counts.values())
    if n <= 21:
        assert total == {19: 5098, 20: 11020, 21: 23846}[n]
    print(n, "total", total, "up to 8 cherries", sum(counts[c] for c in range(2,9)),
          "by cherry count", dict(sorted(counts.items())))
