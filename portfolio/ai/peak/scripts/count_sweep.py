"""Minimal fixed readings via two sweeps over adjacent threshold pairs.

Rows are aggregate.groups records. No tree information is accessed.
One-overrun calculation accepts arbitrary integer private charges. For
several overruns the fast candidate generator uses the two charges of
the complete-page formula. No simultaneous-subset fit is required.
"""
from itertools import accumulate


def _selections(items, budget):
    """Yield total complete pages, longest path and total private charge."""
    n = min(budget, len(items))
    if n == 1:
        for a, v in items:
            yield a, a, v
        return
    if n == len(items):
        yield sum(a for a, v in items), max(a for a, v in items), sum(v for a, v in items)
        return
    classes = {}
    for a, v in items:
        classes.setdefault(v, []).append(a)
    if len(classes) > 2:
        raise ValueError("Multiple overruns require the two private-charge classes.")
    v, w = min(classes), max(classes)
    x = sorted(classes[v], reverse=True)
    y = [] if v == w else sorted(classes[w], reverse=True)
    sx = list(accumulate(x, initial=0))
    sy = list(accumulate(y, initial=0))
    for k in range(max(0, n - len(y)), min(n, len(x)) + 1):
        z = n - k
        yield sx[k] + sy[z], max(x[0] if k else 0, y[0] if z else 0), k*v + z*w


def rule(rows, C, budget=1):
    """First index of each necessary block, zero-based in ascending deadline order."""
    if not isinstance(C, int) or not isinstance(budget, int) or budget < 1:
        raise ValueError("Use an integer page budget and a positive integer overrun budget.")
    n = len(rows)
    H = [0]
    block = [0]
    cap = [C]
    for j, (_, p, b, m, A, u, items) in enumerate(rows):
        h = u - m + A
        H.append(H[-1] + h)
        block.append(j+1 if h else block[j])
        cap.append(min(cap[-1], C - p - m))
    if cap[-1] < 0:
        raise ValueError("No nominally feasible tree.")
    cap = cap[1:] + [0]
    for j in reversed(range(n)):
        cap[j] = min(cap[j], cap[j+1] + H[j+1] - H[j])

    # First sweep. Keep only points undominated by earlier groups.
    before = None
    keep = []
    for j, (_, p, b, m, A, u, items) in enumerate(rows):
        this = []
        for total, longest, v in _selections(items, budget):
            l = max(0, C + 1 - b - v - max(A, longest))
            r = max(0, C + 1 - b - v - A - total)
            assert 0 <= l - r <= H[j+1] - H[j]
            if l > cap[j] or r > cap[j+1]:
                continue
            if l == 0:
                return ()
            end = H[j+1] + r if r else H[j] + l
            if before is None or (l, end) <= before:
                this.append((l, end))
        if this:
            before = min(this)
        keep.append(this)

    # Second sweep. Ties may describe the same vector from adjoining groups.
    after = None
    hit = [False] * (n+1)
    for j in reversed(range(n)):
        this = [(end, l) for l, end in keep[j]
                if after is None or (end, l) <= after]
        if not this:
            continue
        after = min(this)
        if H[j] == H[j+1]:
            hit[block[j]] = True
            continue
        end, l = after
        if end < H[j+1] + l:
            hit[block[j]] = True
        l, end = min((ll, yy) for yy, ll in this)
        if end > H[j] + l:
            hit[block[j+1]] = True
    assert not hit[block[n]]
    return tuple(j for j in range(n) if hit[j])
