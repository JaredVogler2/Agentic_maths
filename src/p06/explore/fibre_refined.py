#!/usr/bin/env python3
"""Refined fibre invariants for the last restriction (n,3) -> (n,2) (and (n,2) -> (n,1)).

For every base object (an (n,k-1) trapezoid) we record, over its fibre of (n,k) extensions:
  size, the Krattenthaler statistic t of the base (constant on the fibre: Gog column-1
  minima / Magog row-1 maxima), and the generating polynomial of the fibre statistic s
  (Gog: maxima d_{i,k} = i+k-1 of the new column; Magog: minima c_{k,j} = 1 of the new row).
Matching Krattenthaler's crossing (s,t) <-> (s',t') (FROZEN sec. 4.2).

The maximal number of base objects that a base bijection can match with equal invariants is
sum over invariant values of min(#Gog bases, #Magog bases); we print it as a fraction of the
number of bases for each refinement level.

  nice -n 5 python3 src/p06/explore/fibre_refined.py [NMAX=8] [--out results/P06/fibres]
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *


def gog_t(d):
    return sum(1 for r in d if r[0] == 1)


def magog_t(c):
    return sum(1 for j, v in enumerate(c[0], 1) if v == j)


def gog_s(d, k):
    return sum(1 for i, r in enumerate(d, 1) if len(r) == k and r[k - 1] == i + k - 1)


def magog_s(c, k):
    return sum(1 for v in c[k - 1] if v == 1)


def invariants(n, k):
    """Per base object: (t, size, s-polynomial as a tuple of coefficients)."""
    fg = {}
    for d in gen_gog(n, k):
        b = piG_last(d, k)
        fg.setdefault(b, Counter())[gog_s(d, k)] += 1
    fm = {}
    for c in gen_magog(n, k):
        b = piM_last(c, k)
        fm.setdefault(b, Counter())[magog_s(c, k)] += 1
    poly = lambda cnt: tuple(cnt.get(i, 0) for i in range(max(cnt) + 1))
    IG = [(gog_t(b), sum(cnt.values()), poly(cnt)) for b, cnt in fg.items()]
    IM = [(magog_t(b), sum(cnt.values()), poly(cnt)) for b, cnt in fm.items()]
    return IG, IM


def matchable(IG, IM, key):
    cg = Counter(key(x) for x in IG)
    cm = Counter(key(x) for x in IM)
    return sum(min(cg[v], cm.get(v, 0)) for v in cg), cg == cm


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 8
    out_dir = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    levels = [('size', lambda x: x[1]), ('t,size', lambda x: (x[0], x[1])),
              ('s-poly', lambda x: x[2]), ('t,s-poly', lambda x: (x[0], x[2]))]
    res = {}
    for k in (2, 3):
        for n in range(k + 1, nmax + 1):
            t0 = time.time()
            IG, IM = invariants(n, k)
            N = len(IG)
            row = {'n': n, 'k': k, 'n_base': N}
            for name, key in levels:
                m, eq = matchable(IG, IM, key)
                row[name] = dict(equal=eq, matchable=m, fraction=round(m / N, 6))
            # aggregate sanity: the joint (s,t) distribution summed over fibres
            sg = Counter(); sm = Counter()
            for t, _, p in IG:
                for s, cnt in enumerate(p):
                    sg[(s, t)] += cnt
            for t, _, p in IM:
                for s, cnt in enumerate(p):
                    sm[(s, t)] += cnt
            row['aggregate_(s,t)_equal'] = (sg == sm)
            res[f'{n},{k}'] = row
            print(f'(n,k)=({n},{k}) bases={N} ' + ' '.join(
                f'{name}:{"EQ" if row[name]["equal"] else "ne"}/{row[name]["fraction"]}' for name, _ in levels)
                + f' aggregate(s,t) equal={row["aggregate_(s,t)_equal"]} ({time.time()-t0:.1f}s)', flush=True)
    if out_dir:
        with open(os.path.join(out_dir, 'refined_fibre_invariants.json'), 'w') as f:
            json.dump(dict(meta=dict(argv=sys.argv), data=res), f, indent=1)


if __name__ == '__main__':
    main()
