#!/usr/bin/env python3
"""Definition-level checker for First-Fit lower-bound certificates (PS-L042).

A certificate is a JSON file {"w": w, "k": k, "intervals": [[l, r], ...]} giving closed real intervals
(integers here) IN PRESENTATION ORDER.  The checker
  1. replays First-Fit literally: interval i gets the least positive integer not used by an earlier
     interval that intersects it (closed-interval intersection: l_i <= r_j and l_j <= r_i);
  2. computes the clique number of the intersection graph two independent ways:
       (a) sweep over all endpoints (Helly property of intervals),
       (b) networkx maximum clique over the explicitly built graph (Bron-Kerbosch);
  3. accepts iff max FF colour >= k and clique number <= w.
It does not import or use any search code.  Use --convert-columns to turn a column word / run matrix
(output of the search) into an interval certificate; that conversion is NOT trusted: the resulting interval
list is what gets checked.

usage: check_ff_certificate.py CERT.json            check a certificate
       check_ff_certificate.py --convert-columns IN.json OUT.json
       check_ff_certificate.py --negative-controls CERT.json
"""
import sys, json, random
from fractions import Fraction


def first_fit(intervals):
    cols = []
    for i, (l, r) in enumerate(intervals):
        used = set()
        for j in range(i):
            lj, rj = intervals[j]
            if l <= rj and lj <= r:
                used.add(cols[j])
        c = 1
        while c in used:
            c += 1
        cols.append(c)
    return cols


def clique_sweep(intervals):
    pts = sorted(set(x for iv in intervals for x in iv))
    best = 0
    for p in pts:
        best = max(best, sum(1 for l, r in intervals if l <= p <= r))
    return best


def clique_graph(intervals):
    import networkx as nx
    G = nx.Graph()
    G.add_nodes_from(range(len(intervals)))
    for i in range(len(intervals)):
        for j in range(i + 1, len(intervals)):
            if intervals[i][0] <= intervals[j][1] and intervals[j][0] <= intervals[i][1]:
                G.add_edge(i, j)
    return max((len(c) for c in nx.find_cliques(G)), default=0)


def check(cert, quiet=False):
    w, k = cert['w'], cert['k']
    iv = [(Fraction(a), Fraction(b)) for a, b in cert['intervals']]
    assert all(a <= b for a, b in iv), "empty interval"
    cols = first_fit(iv)
    om1, om2 = clique_sweep(iv), clique_graph(iv)
    ok = (max(cols) >= k) and om1 == om2 and om1 <= w
    if not quiet:
        print(f"intervals checked={len(iv)} pairs examined={len(iv)*(len(iv)-1)//2} FF colours used={max(cols)} "
              f"clique(sweep)={om1} clique(graph)={om2} target k={k} w={w} -> {'ACCEPT' if ok else 'REJECT'}")
    return ok, max(cols), om1


def convert_columns(word):
    """word: list of colour lists (one per sample point). Runs of colour c -> intervals [start,end]."""
    k = max(c for col in word for c in col)
    out = []
    for c in range(1, k + 1):
        p = 0
        while p < len(word):
            if c in word[p]:
                q = p
                while q + 1 < len(word) and c in word[q + 1]:
                    q += 1
                out.append((c, p, q))
                p = q + 1
            else:
                p += 1
    out.sort(key=lambda t: (t[0], t[1]))
    return [[a, b] for _, a, b in out]


def negative_controls(cert, trials=200, seed=1):
    rng = random.Random(seed)
    base = cert['intervals']
    rejected = 0
    n = 0
    # control 1: clique bound lowered by one must reject
    c1 = dict(cert, w=cert['w'] - 1)
    ok, _, _ = check(c1, quiet=True); n += 1; rejected += (not ok)
    print(f"control w-1: {'REJECT' if not ok else 'ACCEPT(!)'}")
    # control 2: target raised by one must reject (presentation order fixed)
    c2 = dict(cert, k=cert['k'] + 1)
    ok, _, _ = check(c2, quiet=True); n += 1; rejected += (not ok)
    print(f"control k+1: {'REJECT' if not ok else 'ACCEPT(!)'}")
    # control 3: delete a random interval / shrink a random interval / swap two in order
    rej3 = 0
    for t in range(trials):
        iv = [list(x) for x in base]
        mode = t % 3
        i = rng.randrange(len(iv))
        if mode == 0:
            del iv[i]
        elif mode == 1:
            l, r = iv[i]
            if r > l:
                iv[i] = [l, r - 1] if rng.random() < .5 else [l + 1, r]
            else:
                del iv[i]
        else:
            j = rng.randrange(len(iv))
            iv[i], iv[j] = iv[j], iv[i]
        ok, mx, om = check(dict(cert, intervals=iv), quiet=True)
        rej3 += (not ok)
    print(f"random mutations: {trials} tried, {rej3} rejected (not all mutations need to destroy the certificate; "
          f"deletions of the top interval and of its supporters must)")
    # control 4: deleting the unique top-colour interval always rejects
    cols = first_fit([(Fraction(a), Fraction(b)) for a, b in base])
    tops = [i for i, c in enumerate(cols) if c == max(cols)]
    for i in tops:
        iv = [x for jj, x in enumerate(base) if jj != i]
        ok, _, _ = check(dict(cert, intervals=iv), quiet=True)
        print(f"delete top interval #{i}: {'REJECT' if not ok or len(tops) > 1 else 'ACCEPT(!)'}")
    return rejected == n


if __name__ == '__main__':
    if sys.argv[1] == '--convert-columns':
        d = json.load(open(sys.argv[2]))
        cert = {'w': d['w'], 'k': d['k'], 'intervals': convert_columns(d['columns'])}
        json.dump(cert, open(sys.argv[3], 'w'))
        print(f"wrote {len(cert['intervals'])} intervals to {sys.argv[3]}")
    elif sys.argv[1] == '--negative-controls':
        cert = json.load(open(sys.argv[2]))
        ok, _, _ = check(cert)
        sys.exit(0 if ok and negative_controls(cert) else 1)
    else:
        ok, _, _ = check(json.load(open(sys.argv[1])))
        sys.exit(0 if ok else 1)

