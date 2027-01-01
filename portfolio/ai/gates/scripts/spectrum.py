"""Exact minimum cross-task costs and the gate comparison curve."""
from collections import deque
from fractions import Fraction as F


def links(left, right, features=(0, 1, 2, 3)):
    return [[(j, int(task != alt)) for j, (alt, s) in enumerate(right)
             if all(s[d] <= r[d] for d in features)] for task, r in left]


def costs(edges, nright):
    """Successive shortest augmentations with 0/1 forward and 0/-1 reverse costs."""
    n = len(edges)
    partner = [-1]*n
    reverse = [-1]*nright
    paid = [0]*n
    result = [0]
    infinity = n + nright + 1
    while True:
        dist = [infinity]*n
        todo = deque()
        queued = [False]*n
        for i, j in enumerate(partner):
            if j < 0:
                dist[i] = 0
                todo.append(i)
                queued[i] = True
        reached = [infinity]*nright
        pred = [None]*nright
        # A state is an unmatched left vertex, possibly exposed by undoing one edge.
        while todo:
            i = todo.popleft()
            queued[i] = False
            for j, c in edges[i]:
                d = dist[i] + c
                if d >= reached[j] or j == partner[i]:
                    continue
                pred[j], reached[j] = (i, c), d
                u = reverse[j]
                if u >= 0 and d-paid[u] < dist[u]:
                    dist[u] = d-paid[u]
                    if not queued[u]:
                        todo.append(u)
                        queued[u] = True
        best, j = min(((reached[v], v) for v in range(nright) if reverse[v] == -1),
                      default=(infinity, -1))
        if best == infinity:
            break
        changed = set()
        while j >= 0:
            i, c = pred[j]
            assert i not in changed
            changed.add(i)
            reverse[j], paid[i], partner[i], j = i, c, j, partner[i]
        result.append(result[-1]+best)
        assert sum(paid) == result[-1]
    assert all(result[i]-result[i-1] <= result[i+1]-result[i] for i in range(1, len(result)-1))
    return result


def spectrum(c):
    return [x-y for x, y in zip(c[1:], c) if x > y]


def value(n, c, eta):
    return n+1-len(c)+sum(min(F(1), eta*a) for a in spectrum(c))


def gap(n, c):
    ticks = sorted({F(0), F(1)} | {F(1, a) for a in spectrum(c)})
    d0 = value(n, c, F(0))
    d1 = value(n, c, F(1))
    intervals = [(value(n, c, t)-(1-t)*d0-t*d1, t) for t in ticks]
    return max(intervals)


def threshold(left, right, j):
    """Best univariate inclusive threshold in favor of the first arm, and its counts."""
    candidates = sorted({r[j] for task, r in left} | {-1})
    best = (0, -1, 0, 0)
    for x in candidates:
        a = sum(r[j] <= x for task, r in left)
        b = sum(r[j] <= x for task, r in right)
        if a-b > best[0]:
            best = a-b, x, a, b
    return best


def rectangle(left, right):
    """An exact best common rectangle. Bits encode accepted successes in the two arms."""
    points = [r for _, r in left + right]
    all_bits = (1 << len(points))-1
    a_bits = (1 << len(left))-1
    b_bits = all_bits ^ a_bits
    partial = {all_bits: ()}
    for j in range(4):
        thresholds = []
        for x in sorted({r[j] for _, r in left}):
            mask = sum(1 << i for i, r in enumerate(points) if r[j] <= x)
            thresholds.append((x, mask))
        fresh = {}
        for mask, caps in partial.items():
            for x, keep in thresholds:
                nxt = mask & keep
                if nxt & a_bits and nxt not in fresh:
                    fresh[nxt] = caps + (x,)
        partial = fresh
    best = (0, None, 0, 0)
    for mask, caps in partial.items():
        a, b = (mask & a_bits).bit_count(), (mask & b_bits).bit_count()
        if a-b > best[0]:
            best = a-b, caps, a, b
    return best
