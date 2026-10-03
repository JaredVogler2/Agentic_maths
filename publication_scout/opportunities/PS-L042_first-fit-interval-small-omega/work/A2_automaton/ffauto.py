#!/usr/bin/env python3
"""Exact decision procedure (finite automaton reachability) for
   "is there an interval graph with clique number <= w on which First-Fit can be forced to use colour k?"
(PS-L042, attack A2).  No bound on the number of intervals / columns is needed.

Model (deep_dive.md, Lemmas L1-L3): a wall is a finite word T_1 ... T_P of subsets of {1..k} with |T_p| <= w
(colours present at sample point p); a colour-c interval is a maximal run of consecutive columns containing c;
support = each run of colour c contains, for every j < c, a column containing j.

Automaton state after reading T_1..T_p:  for each colour c in T_p, the bitmask of lower colours seen so far in the
current run of c; plus a flag 'k seen'.  The empty state () is both initial and (with flag) accepting.
Transition by next column T: every c in T_p \\ T closes its run, legal only if its mask contains all of 1..c-1;
every c in T gets mask (old mask if c in T_p else 0) | (bits of T below c).
Closing into the empty column is the same transition with T = {}.

Dominance pruning: state s' dominates s if same colour set, masks superset-wise, flag >=.
Every continuation legal from s is legal from s' (the only constraints are mask-completeness at closure),
so keeping only undominated states preserves the answer.

usage: ffauto.py w k   -> prints ACCEPT/REJECT, #states explored, and (if ACCEPT) a witness word.
"""
import sys, itertools, time, json


def decide(w, k, want_witness=True, verbose=False):
    colours = list(range(1, k + 1))
    cols = [frozenset(T) for r in range(0, w + 1) for T in itertools.combinations(colours, r)]
    full = {c: (1 << (c - 1)) - 1 for c in colours}  # bits 0..c-2 represent colours 1..c-1

    def step(state, T):
        cur, flag = state
        curd = dict(cur)
        for c, m in cur:
            if c not in T and m != full[c]:
                return None
        bitsT = 0
        for c in T:
            bitsT |= 1 << (c - 1)
        new = []
        for c in sorted(T):
            m = (curd.get(c, 0) | bitsT) & full[c]
            new.append((c, m))
        return (tuple(new), flag or (k in T))

    start = ((), False)
    # store per (colour set, flag) the list of undominated mask tuples
    seen = {}
    parent = {}

    def dominated(st):
        key = (tuple(c for c, _ in st[0]), st[1])
        masks = tuple(m for _, m in st[0])
        lst = seen.get(key, [])
        for ms in lst:
            if all((a | b) == b for a, b in zip(masks, ms)):
                return True
        # also dominated by flag=True version
        if not st[1]:
            for ms in seen.get((key[0], True), []):
                if all((a | b) == b for a, b in zip(masks, ms)):
                    return True
        return False

    def add(st):
        key = (tuple(c for c, _ in st[0]), st[1])
        masks = tuple(m for _, m in st[0])
        lst = seen.setdefault(key, [])
        lst[:] = [ms for ms in lst if not all((a | b) == a for a, b in zip(masks, ms))]
        lst.append(masks)

    frontier = [start]
    add(start)
    parent[start] = None
    explored = 0
    t0 = time.time()
    while frontier:
        nxt = []
        for st in frontier:
            explored += 1
            # colours whose run cannot close yet must continue into T (pure speed-up: step() would reject anyway)
            must = frozenset(c for c, m in st[0] if m != full[c])
            for T in cols:
                if not must <= T:
                    continue
                ns = step(st, T)
                if ns is None:
                    continue
                if ns == ((), True):
                    parent[ns] = (st, T)
                    word = []
                    x = ns
                    while parent[x] is not None:
                        p, TT = parent[x]
                        word.append(sorted(TT))
                        x = p
                    word.reverse()
                    return True, explored, [c for c in word if c]
                if dominated(ns):
                    continue
                add(ns)
                parent[ns] = (st, T)
                nxt.append(ns)
        frontier = nxt
        if verbose:
            print(f"  layer done: frontier={len(frontier)} explored={explored} t={time.time()-t0:.1f}s", flush=True)
    return False, explored, None


if __name__ == '__main__':
    w, k = int(sys.argv[1]), int(sys.argv[2])
    t = time.time()
    ok, n, word = decide(w, k, verbose='-v' in sys.argv)
    print(f"w={w} k={k} {'ACCEPT' if ok else 'REJECT'} states_expanded={n} time={time.time()-t:.2f}s")
    if ok:
        print("witness columns:", json.dumps(word))
        if len(sys.argv) > 3 and sys.argv[3].endswith('.json'):
            json.dump({'w': w, 'k': k, 'columns': word}, open(sys.argv[3], 'w'))
