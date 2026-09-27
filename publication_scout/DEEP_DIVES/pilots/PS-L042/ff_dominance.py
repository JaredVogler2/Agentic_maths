#!/usr/bin/env python3
"""PS-L042 pilot, SECOND independent implementation of FF(w) (different algorithm from ff_automaton.py).

Model as in ff_automaton.py (open interval = (colour, seen-set)).  Invariant of every reachable state: all open
intervals pairwise overlap, so each seen-set contains all open colours below it.  Two facts are used:
 (1) dominance (same colours, every seen-set a superset) is a simulation: a dominating state can copy every move;
 (2) hence 'completable' (the empty state can be reached again) is upward-closed.
Algorithm:
 * FORWARD search keeping only MAXIMAL reachable states per colour set (antichain under dominance);
 * BACKWARD search from the empty state over reverse moves keeping only MINIMAL completable states;
 * answer = largest colour occurring in a maximal reachable state that dominates some minimal completable state.
(The first version of this file propagated completability downwards, which is invalid; it gave 8 at w = 3 and was
replaced — see README.)  Usage: python3 ff_dominance.py <w> <K>"""
import sys, time
from collections import deque


def full(c):
    return (1 << (c - 1)) - 1


def below_mask(cm, c):
    m = 0
    for c2 in cm:
        if c2 < c:
            m |= 1 << (c2 - 1)
    return m


def fwd_moves(cm, seen, w, K):
    n = len(cm)
    if n < w:
        for c in range(1, K + 1):
            if c in cm:
                continue
            items = [(c2, (s2 | (1 << (c - 1))) if c < c2 else s2) for c2, s2 in zip(cm, seen)] + [(c, below_mask(cm, c))]
            items.sort()
            yield tuple(x for x, _ in items), tuple(y for _, y in items)
    for i in range(n):
        if seen[i] == full(cm[i]):
            yield cm[:i] + cm[i + 1:], seen[:i] + seen[i + 1:]


def bwd_moves(cm, seen, w, K):
    """predecessors p with a forward move p -> (a state >= the given one); minimal choices only."""
    n = len(cm)
    # reverse CLOSE: re-insert (c, full(c)); intervals above c must have seen c (invariant)
    if n < w:
        for c in range(1, K + 1):
            if c in cm:
                continue
            items = [(c2, (s2 | (1 << (c - 1))) if c < c2 else s2) for c2, s2 in zip(cm, seen)] + [(c, full(c))]
            items.sort()
            yield tuple(x for x, _ in items), tuple(y for _, y in items)
    # reverse OPEN: an interval that has seen exactly the open colours below it can be the last one opened
    for i in range(n):
        c = cm[i]
        if seen[i] == below_mask(cm, c):
            rest = [(c2, s2 & ~(1 << (c - 1))) for j, (c2, s2) in enumerate(zip(cm, seen)) if j != i]
            yield tuple(x for x, _ in rest), tuple(y for _, y in rest)


def geq(a, b):  # a dominates b
    return all((x | y) == x for x, y in zip(a, b))


def antichain_search(start, moves, keep_max):
    kept = {start[0]: [start[1]]}
    alive = {start}
    q = deque([start])
    while q:
        st = q.popleft()
        if st not in alive:
            continue
        for cm2, s2 in moves(*st):
            lst = kept.setdefault(cm2, [])
            if keep_max:
                if any(geq(x, s2) for x in lst):
                    continue
                drop = [x for x in lst if geq(s2, x)]
            else:
                if any(geq(s2, x) for x in lst):
                    continue
                drop = [x for x in lst if geq(x, s2)]
            for x in drop:
                lst.remove(x); alive.discard((cm2, x))
            lst.append(s2); alive.add((cm2, s2)); q.append((cm2, s2))
    return kept


def run(w, K):
    fmax = antichain_search(((), ()), lambda cm, s: fwd_moves(cm, s, w, K), keep_max=True)
    bmin = antichain_search(((), ()), lambda cm, s: bwd_moves(cm, s, w, K), keep_max=False)
    best = 0
    for cm, lst in fmax.items():
        if not cm or max(cm) <= best:
            continue
        mins = bmin.get(cm, [])
        if any(geq(s, m) for s in lst for m in mins):
            best = max(cm)
    return best, sum(map(len, fmax.values())), sum(map(len, bmin.values()))


if __name__ == '__main__':
    w, K = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    best, nf, nb = run(w, K)
    print(f'[dominance] clique <= {w}, cap K = {K}: max First-Fit colour = {best}'
          f"{'  (cap reached)' if best == K else ''}; maximal reachable states {nf}, minimal completable states {nb}; "
          f'{time.time()-t0:.1f}s')
