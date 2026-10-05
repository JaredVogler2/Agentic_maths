#!/usr/bin/env python3
"""Red-team independent minimax for the restricted game of F02/F03 (written from the definitions, no code
shared with game.cpp).  Game(m, G, N, p/q, mono): adversary requests integer size s in [lo..G]
(lo = last size if mono else 1) while fewer than N jobs were requested; algorithm assigns it to a machine;
adversary wins as soon as  makespan/OPT >= p/q  (Fraction).  OPT by incremental bin-completion style DFS.
Prints ADVERSARY_WINS / ALGORITHM_SURVIVES and the number of game states evaluated."""
import sys
from fractions import Fraction
from functools import lru_cache
sys.setrecursionlimit(10000)
def solve(m, G, N, r, mono):
    @lru_cache(maxsize=None)
    def OPT(jobs):  # jobs: sorted tuple
        js = sorted(jobs, reverse=True); lb = max(js[0], -(-sum(js) // m)); best = [sum(js)]
        def rec(k, loads):
            if max(loads) >= best[0]: return
            if k == len(js): best[0] = max(loads); return
            seen = set()
            for i in range(m):
                if loads[i] in seen: continue
                seen.add(loads[i]); l = list(loads); l[i] += js[k]; rec(k + 1, tuple(l))
                if best[0] == lb: return
        rec(0, (0,) * m); return best[0]
    cnt = [0]
    @lru_cache(maxsize=None)
    def adv(loads, jobs):          # True iff adversary can force a win from here
        cnt[0] += 1
        if len(jobs) >= N: return False
        lo = jobs[-1] if (mono and jobs) else 1
        for s in range(lo, G + 1):
            nj = tuple(sorted(jobs + (s,))); o = OPT(nj); alg_escapes = False
            for L in sorted(set(loads)):
                nl = list(loads); nl[nl.index(L)] += s; nl = tuple(sorted(nl))
                if Fraction(max(nl), o) >= r: continue          # this choice loses at once
                if not adv(nl, nj): alg_escapes = True; break
            if not alg_escapes: return True
        return False
    w = adv((0,) * m, ())
    return w, cnt[0]
if __name__ == "__main__":
    m, G, N, p, q, mono = map(int, sys.argv[1:7])
    w, c = solve(m, G, N, Fraction(p, q), mono)
    print(f"RT m={m} G={G} N={N} ratio={p}/{q} mono={mono}: {'ADVERSARY_WINS' if w else 'ALGORITHM_SURVIVES'} states={c}")
