"""Third, trivially simple counter: enumerate all n! perfect matchings (n <= 9)."""
import sys, itertools
from sm_parse import parse, ranks

def count(n, mpref, wpref, collect=False):
    mr, wr = ranks(mpref), ranks(wpref)
    cnt = 0; sols = []
    for perm in itertools.permutations(range(n)):  # perm[m] = woman of man m
        hus = [0]*n
        for m, w in enumerate(perm): hus[w] = m
        ok = True
        for m in range(n):
            for w in range(n):
                if mr[m][w] < mr[m][perm[m]] and wr[w][m] < wr[w][hus[w]]:
                    ok = False; break
            if not ok: break
        if ok:
            cnt += 1
            if collect: sols.append(tuple(w+1 for w in perm))
    return cnt, sols

if __name__ == '__main__':
    for p in sys.argv[1:]:
        n, mp, wp = parse(p); print(p, count(n, mp, wp)[0])
