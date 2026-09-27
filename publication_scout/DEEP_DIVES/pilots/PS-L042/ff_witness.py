#!/usr/bin/env python3
"""PS-L042 pilot: extract an explicit interval family + Grundy colouring reaching colour k at clique <= w from the sweep
automaton (BFS with parent pointers), then check it with an INDEPENDENT checker that only sees the intervals:
it builds the intersection graph, runs First-Fit in the order of increasing assigned colour, and computes the clique
number by an endpoint sweep.  Usage: python3 ff_witness.py <w> <k> [--unit]"""
import sys, json
from collections import deque
from ff_automaton import successors


def find_path(w, k, unit=False):
    start = ()
    par = {start: None}
    q = deque([start])
    order = [start]
    while q:
        s = q.popleft()
        for kind, c, t in successors(s, w, k, unit):
            if t not in par:
                par[t] = (s, kind, c); q.append(t); order.append(t)
    # backward: states from which the empty state is reachable, with a next-move pointer
    radj = {}
    for s in order:
        for kind, c, t in successors(s, w, k, unit):
            radj.setdefault(t, []).append((s, kind, c))
    nxt = {start: None}
    q = deque([start])
    while q:
        t = q.popleft()
        for s, kind, c in radj.get(t, []):
            if s not in nxt:
                nxt[s] = (t, kind, c); q.append(s)
    target = None
    for s in order:
        if s in nxt and par[s] is not None and par[s][1] == 'open' and par[s][2] == k:
            target = s; break
    if target is None:
        return None
    moves = []
    s = target
    while par[s] is not None:
        p, kind, c = par[s]; moves.append((kind, c)); s = p
    moves.reverse()
    s = target
    while nxt[s] is not None:
        t, kind, c = nxt[s]; moves.append((kind, c)); s = t
    return moves


def moves_to_intervals(moves, unit=False):
    """replay the moves; each OPEN starts an interval at time t, CLOSE of colour c ends the open interval of colour c."""
    open_ = {}
    out = []
    for t, (kind, c) in enumerate(moves):
        if kind == 'open':
            open_[c] = len(out); out.append([t, None, c])
        else:
            out[open_.pop(c)][1] = t
    assert not open_
    return [tuple(x) for x in out]


def independent_check(intervals):
    n = len(intervals)
    adj = [[j for j in range(n) if j != i and intervals[i][0] <= intervals[j][1] and intervals[j][0] <= intervals[i][1]]
           for i in range(n)]
    order = sorted(range(n), key=lambda i: intervals[i][2])
    col = {}
    for v in order:
        used = {col[u] for u in adj[v] if u in col}
        c = 1
        while c in used:
            c += 1
        col[v] = c
    ev = sorted([(a, 1) for a, b, _ in intervals] + [(b, -1) for a, b, _ in intervals], key=lambda e: (e[0], -e[1]))
    cur = best = 0
    for _, d in ev:
        cur += d; best = max(best, cur)
    agrees = all(col[v] == intervals[v][2] for v in range(n))
    return max(col.values()), best, agrees


if __name__ == '__main__':
    w, k = int(sys.argv[1]), int(sys.argv[2]); unit = '--unit' in sys.argv
    moves = find_path(w, k, unit)
    if moves is None:
        print(f'no wall with colour {k} at clique <= {w}'); sys.exit(0)
    iv = moves_to_intervals(moves, unit)
    ffmax, clique, agrees = independent_check(iv)
    print(f"w={w} k={k}{' unit' if unit else ''}: {len(iv)} intervals; independent check: First-Fit uses {ffmax} colours, "
          f"clique number {clique}, colours reproduced exactly: {agrees}")
    json.dump({'w': w, 'k': k, 'unit': unit, 'intervals_[left,right,colour]': iv},
              open(f"wall_w{w}_k{k}{'_unit' if unit else ''}.json", 'w'))
