#!/usr/bin/env python3
"""Second, independent implementation of the exhaustive upper-bound search for PS-L042 (written 2026-10-03,
shares no code with work/A2_automaton/ffauto.{cpp,py} or verification/check_invariant.c).

Model (deep_dive.md section 3, Lemma C): FF(w) >= k  iff  there is a finite word T_1..T_P of NONEMPTY subsets of
{1..k}, |T_p| <= w, containing colour k somewhere, such that every maximal run of consecutive columns containing a
colour c contains, for every j < c, a column containing j.

State after reading T_1..T_p (p >= 1): frozenset of pairs (c, frozenset(lower colours seen in current run of c))
for c in T_p, plus a boolean 'k seen'.  Represented with Python frozensets (no bitmasks), exhaustive BFS over ALL
nonempty columns of size <= w (no incomparability restriction, no dominance pruning).
Accepting = a state in which every current run is complete and k has been seen (the word can end there).

usage: ff_upper_bfs.py w k     prints the number of reachable states and ACCEPT/REJECT (+ witness word if ACCEPT).
"""
import sys, itertools
from collections import deque


def run(w, k):
    alphabet = [frozenset(T) for r in range(1, w + 1) for T in itertools.combinations(range(1, k + 1), r)]

    def complete(c, seen):
        return all(j in seen for j in range(1, c))

    def successor(state, T):
        runs, kseen = state
        d = dict(runs)
        # a colour leaving the column ends its run: its run must be complete
        for c, seen in runs:
            if c not in T and not complete(c, seen):
                return None
        new = []
        for c in T:
            prev = d.get(c, frozenset())
            new.append((c, prev | frozenset(j for j in T if j < c)))
        return (frozenset(new), kseen or (k in T))

    def start(T):
        return (frozenset((c, frozenset(j for j in T if j < c)) for c in T), k in T)

    parent = {}
    q = deque()
    for T in alphabet:
        s = start(T)
        if s not in parent:
            parent[s] = (None, T)
            q.append(s)
    transitions = 0
    while q:
        s = q.popleft()
        runs, kseen = s
        if kseen and all(complete(c, seen) for c, seen in runs):
            word = []
            x = s
            while x is not None:
                p, T = parent[x]
                word.append(sorted(T))
                x = p
            return True, len(parent), transitions, word[::-1]
        for T in alphabet:
            t = successor(s, T)
            transitions += 1
            if t is not None and t not in parent:
                parent[t] = (s, T)
                q.append(t)
    return False, len(parent), transitions, None


if __name__ == '__main__':
    w, k = int(sys.argv[1]), int(sys.argv[2])
    ok, n, tr, word = run(w, k)
    print(f"w={w} k={k} reachable_states={n} transitions_tried={tr} -> {'ACCEPT (colour k forceable)' if ok else 'REJECT (FF(w) < k)'}")
    if ok:
        print("witness word:", word)
