#!/usr/bin/env python3
"""PS-L042 pilot: exact f(w) = max chi_FF(G) over interval graphs G with clique number <= w, by exhaustive search of a
finite 'sweep automaton' (exploratory, not a result).

chi_FF(G) >= k  <=>  G has a Grundy colouring using colour k (a proper colouring in which every vertex of colour c has
neighbours of all colours 1..c-1; order vertices by colour and apply First-Fit).  Sweep an interval representation
(distinct endpoints) from left to right.  State = the set of currently open intervals, each recorded as
(colour c, S = set of colours < c already seen on overlapping intervals).  Moves:
  OPEN  colour c not among the open colours, if fewer than w are open: new interval gets S = open colours below c;
        every open interval of colour > c adds c to its S;
  CLOSE an open interval whose S = {1..c-1} (support condition met).
Every finite sequence from the empty state back to the empty state is an interval graph with clique number <= w together
with a Grundy colouring, and conversely.  f(w) = the largest colour opened on a path empty -> ... -> empty.
Unit (proper) interval graphs: intervals close in the order they opened (FIFO), which gives a second, smaller automaton.
Dominance pruning is NOT used (plain reachability), so the search is exact for the colour cap K.
Usage: python3 ff_automaton.py <w> <K> [--unit]"""
import sys, time
from collections import deque


def successors(state, w, K, unit):
    # state: tuple of (c, Smask) — for unit graphs in opening order (queue), otherwise sorted by colour
    cols = [c for c, _ in state]
    out = []
    if len(state) < w:
        for c in range(1, K + 1):
            if c in cols:
                continue
            S = 0
            for c2 in cols:
                if c2 < c:
                    S |= 1 << (c2 - 1)
            new = [(c2, S2 | (1 << (c - 1)) if c < c2 else S2) for c2, S2 in state]
            new.append((c, S))
            out.append(('open', c, tuple(new) if unit else tuple(sorted(new))))
    full = lambda c: (1 << (c - 1)) - 1
    idxs = [0] if (unit and state) else range(len(state))
    for i in idxs:
        c, S = state[i]
        if S == full(c):
            out.append(('close', c, state[:i] + state[i + 1:]))
    return out


def solve(w, K, unit=False, max_states=5 * 10 ** 7):
    start = ()
    seen = {start: 0}
    order = [start]
    q = deque([start])
    edges = []          # (u_id, v_id)
    opened = []         # (state_id_after_open, colour)
    while q:
        s = q.popleft()
        sid = seen[s]
        for kind, c, t in successors(s, w, K, unit):
            if t not in seen:
                seen[t] = len(order); order.append(t); q.append(t)
                if len(order) > max_states:
                    raise MemoryError('state cap')
            edges.append((sid, seen[t]))
            if kind == 'open':
                opened.append((seen[t], c))
    # co-reachability of the empty state
    radj = [[] for _ in order]
    for u, v in edges:
        radj[v].append(u)
    good = [False] * len(order)
    good[0] = True
    q = deque([0])
    while q:
        v = q.popleft()
        for u in radj[v]:
            if not good[u]:
                good[u] = True; q.append(u)
    best = max((c for sid, c in opened if good[sid]), default=0)
    return best, len(order), len(edges)


if __name__ == '__main__':
    w, K = int(sys.argv[1]), int(sys.argv[2])
    unit = '--unit' in sys.argv
    t0 = time.time()
    best, ns, ne = solve(w, K, unit)
    print(f"{'unit ' if unit else ''}interval graphs, clique <= {w}, colour cap K = {K}: max First-Fit colour = {best}"
          f"{'  (cap reached: increase K)' if best == K else ''}; reachable states {ns}, transitions {ne}, {time.time()-t0:.1f}s")
