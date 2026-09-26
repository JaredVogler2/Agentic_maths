"""Validate checker 1 (pg2.py) and checker 2 (checker2.gp, PARI/GP) on the 10 published PG(2,13) arcs of
Daskalov-Wassermann, against their printed secant distributions; plus mutation tests (every one-point extension
must violate the line bound iff the arc is complete)."""
import json, subprocess, time
from pg2 import pg2, check_arc, normalise

def gp_check(q, pts):
    prog = 'read("checker2.gp"); print(arccheck(%d, %s));' % (q, str([list(p) for p in pts]).replace(' ', ''))
    out = subprocess.run(['gp', '-q', '-f'], input=prog, capture_output=True, text=True, timeout=120).stdout.strip()
    return out

if __name__ == '__main__':
    t0 = time.time()
    q = 13
    arcs = json.load(open('data/daskalov13_arcs.json'))
    pts13, lines13, pol, ltp, pindex = pg2(q)
    for a in arcs:
        n, r, P = a['n'], a['r'], [tuple(p) for p in a['points']]
        n1, mx1, spec1 = check_arc(P, q)
        tau = [spec1.get(i, 0) for i in range(q + 2)]
        ok1 = (n1 == n and mx1 == r and tau == a['secant_distribution'])
        g = gp_check(q, P)
        ok2 = g.replace(' ', '') == ('[%d,%d,%d,%s]' % (n, r, q*q+q+1, str(a['secant_distribution']))).replace(' ', '')
        # mutation: add each outside point
        S = {pindex[normalise(p, q)] for p in P}
        ext = 0
        for i in range(len(pts13)):
            if i in S: continue
            if all(sum(1 for k in pol[j] if k in S) < r for j in ltp[i]):
                ext += 1
        print(f"({n},{r})-arc PG(2,13): checker1 {'OK' if ok1 else 'MISMATCH'} spec={tau[:r+1]}; "
              f"checker2 {'OK' if ok2 else 'MISMATCH '+g}; one-point extensions keeping <= r per line: {ext}")
    print(f"time {time.time()-t0:.1f}s")
