"""Verify sharp omissions under identical three-decimal reports.

The default offline check uses the sorted forecasts in ten-thousandth cycles.
Add --source for original precision or pass --nasa and --archive as ZIP paths.
All comparisons use integers, including the proof of the lone tighter bound.
"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from io import BytesIO
from itertools import chain, permutations
import json
from math import isqrt, lcm
from pathlib import Path
from random import Random
from metrics import SCALE, TICKS, expm1_interval

ROOT = Path(__file__).resolve().parents[1]
EXCEPTION = 'FD003-transformer'


def upper_exp(e, d):
    return expm1_interval(abs(e), d*(13 if e < 0 else 10))[1]


def cost(x, y, d):
    assert len(x) == len(y)
    errors = [p-d*v for p, v in zip(x, y)]
    limits = [expm1_interval(abs(e), d*(13 if e < 0 else 10)) for e in errors]
    return sum(e*e for e in errors), sum(l for l,h in limits), sum(h for l,h in limits)


def display(score, n, d, digits=3):
    """Nearest displayed values without any intermediate floating-point rounding."""
    q, lo, hi = score
    mult = 2 * (10**digits)
    rmse = (isqrt((mult*mult*q)//(n*d*d))+1)//2
    mean = (mult*lo+n*SCALE)//(2*n*SCALE)
    assert (2*rmse-1)**2*n*d*d < mult*mult*q < (2*rmse+1)**2*n*d*d
    assert (2*mean-1)*n*SCALE < mult*lo <= mult*hi < (2*mean+1)*n*SCALE
    return rmse, mean


def shown(score, n, d):
    values = display(score,n,d,8)
    return ' '.join(f'{x//10**8}.{x%10**8:08d}' for x in values)


def minimum_cost(y, k, m):
    """Truth sequence minimizing each convex cost for at least m misses."""
    r = sum(t <= 15 for t in y)
    take = r-m
    j = k-take
    assert 0 <= take <= r and 0 <= j <= len(y)-r
    return y[:take]+y[r:r+j]+y[take:r]+y[r+j:]


def dual_lower(costs):
    """Exact Hungarian potentials, finally checked independently cell by cell."""
    n = len(costs)
    M = max(abs(a) for row in costs for a in row if a is not None)
    big = (2*n+1)*(M+1)
    a = [[v if v is not None else big for v in row] for row in costs]
    u = [0]*(n+1)
    v = [0]*(n+1)
    row = [0]*(n+1)
    prev = [0]*(n+1)
    for i in range(1, n+1):
        row[0] = i
        j = 0
        gaps = [None]*(n+1)
        seen = [False]*(n+1)
        while row[j]:
            seen[j] = True
            h = row[j]
            s = None
            for t in range(1, n+1):
                if seen[t]:
                    continue
                p = a[h-1][t-1]-u[h]-v[t]
                if gaps[t] is None or p < gaps[t]:
                    gaps[t] = p
                    prev[t] = j
                if s is None or gaps[t] < gaps[s]:
                    s = t
            z = gaps[s]
            for t in range(n+1):
                if seen[t]:
                    u[row[t]] += z
                    v[t] -= z
                else:
                    gaps[t] -= z
            j = s
        while j:
            row[j] = row[prev[j]]
            j = prev[j]
    assert sorted(row[1:]) == list(range(1,n+1))
    for i, r in enumerate(costs, 1):
        for j, w in enumerate(r, 1):
            if w is not None:
                assert u[i]+v[j] <= w
    total = sum(u[1:])+sum(v[1:])
    assert total == sum(costs[row[j]-1][j-1] for j in range(1,n+1))
    return total


def controls():
    """Check the assignment dual against enumeration with missing and negative edges."""
    rng = Random(412)
    count = 0
    for n in range(1,7):
        for _ in range(16):
            a = [[rng.randrange(-120,65) if i==j or rng.randrange(3) else None
                  for i in range(n)] for j in range(n)]
            target = min(sum(a[i][j] for i,j in enumerate(p))
                         for p in permutations(range(n))
                         if all(a[i][j] is not None for i,j in enumerate(p)))
            assert dual_lower(a) == target
            count += 1
    assert count == 96
    print('Assignment dual controls with exhaustive permutations',count)


def no_complete_miss(x, d, y, codes):
    """A score lower limit excludes the tenth miss on FD003 Transformer."""
    n = len(x)
    k = 20
    assert n == 100 and sum(z <= 15 for z in y) == 10
    assert codes == (13519, 5098)
    upper_q = ((2*codes[0]+1)**2*n*d*d)//(4*10**6)
    z = minimum_cost(y, k, 10)
    q = [[(p-d*t)**2 if i >= k or t > 15 else None for t in z]
         for i,p in enumerate(x)]
    optimum = sum(q[i][i] for i in range(n))
    # Each allowed edge i->j adds an amount relative to the baseline assignment.
    # All cycles have nonnegative total excess. Distances close a specified edge.
    inf = 10*n*max(w for r in q for w in r if w is not None)+1
    excess = [[q[i][j]-q[i][i] if q[i][j] is not None else inf
               for j in range(n)] for i in range(n)]
    dist = [r[:] for r in excess]
    for h in range(n):
        for i in range(n):
            if dist[i][h] == inf:
                continue
            for j in range(n):
                if dist[h][j] != inf:
                    dist[i][j] = min(dist[i][j], dist[i][h]+dist[h][j])
    assert all(dist[i][i] == 0 for i in range(n))
    # For each terminal j the computed distances are feasible lower potentials.
    # Along an edge i->h, d(i,j) <= w(i,h)+d(h,j) proves a path lower bound.
    for i in range(n):
        for h in range(n):
            if excess[i][h] == inf:
                continue
            for j in range(n):
                if dist[h][j] != inf:
                    assert dist[i][j] != inf and dist[i][j] <= excess[i][h]+dist[h][j]
    legal = [[q[i][j] is not None and dist[j][i] != inf and
              optimum+excess[i][j]+dist[j][i] <= upper_q
              for j in range(n)] for i in range(n)]
    # Minimize mu*Q-A at mu=61/500. Units of A and Q are totals.
    # The retained edge weights are LOWER bounds on that minimization.
    weights = [[61*q[i][j]*SCALE-500*d*d*upper_exp(x[i]-d*z[j],d)
                if legal[i][j] else None for j in range(n)] for i in range(n)]
    lower = dual_lower(weights)
    upper = Fraction(61*upper_q*SCALE-lower, 500*d*d*SCALE)
    needed = Fraction((2*codes[1]-1)*n,2000)
    assert sum(map(sum,legal)) == 4096 and upper < 503 < needed == Fraction(2039,4)
    ceiling = (10**6*upper.numerator+upper.denominator-1)//upper.denominator
    print('FD003 Transformer. Surviving edges',sum(map(sum,legal)),
          'exponential sum at most', f'{ceiling//10**6}.{ceiling%10**6:06d}',
          'display requires at least 509.75')


def check(key, x, d, y, bins, actual, witness):
    n = len(y)
    assert len(x) == n and all(a < b for a,b in zip(x,x[1:]))
    assert sorted(chain.from_iterable(bins)) == y
    codes = display(actual, n, d)
    k = (n+4)//5
    r = sum(t <= 15 for t in y)
    vals = []
    assert set(witness) == {'plain','quartiles'}
    for mode in ('plain','quartiles'):
        w = witness[mode]
        assert all(type(t) is int for t in w) and sorted(w) == y
        sc = cost(x,w,d)
        assert display(sc,n,d) == codes
        assert sc[0] < actual[0] and sc[2] < actual[1]
        misses = sum(t <= 15 for t in w[k:])
        vals.append(misses)
        if mode == 'quartiles':
            cuts = [(n*j+3)//4 for j in range(5)]
            assert all(sorted(w[l:h]) == b for l,h,b in zip(cuts,cuts[1:],bins))
            u = sum(t <= 15 for t in bins[0])
            assert misses == r-u+min(u,cuts[1]-k)
        elif key == EXCEPTION:
            assert misses == 9
            print('FD003 Transformer. Actual RMSE and exponential mean',shown(actual,n,d))
            print('Nine-miss witness. RMSE and exponential mean',shown(sc,n,d))
            no_complete_miss(x, d, y, codes)
        elif misses < r:
            q,lo,hi = cost(x,minimum_cost(y,k,misses+1),d)
            assert (4*10**6*q > (2*codes[0]+1)**2*n*d*d or
                    2000*lo > (2*codes[1]+1)*n*SCALE)
    return vals, codes


def validate(evidence, witnesses, nasa_path=None, archive_path=None, source_check=False):
    panels = json.loads((evidence/'distributions.json').read_text(encoding='ascii'))
    alt = json.loads(witnesses.read_text(encoding='ascii'))
    assert len(alt) == 20
    assert set(alt) == {name+'-'+model for name,panel in panels.items()
                        for model in panel['runs'] if model != 'tuned_transformer'}
    print('Stored forecast precision')
    totals = Counter()
    expected = {}
    for key, witness in sorted(alt.items()):
        cohort, model = key.split('-',1)
        panel = panels[cohort]
        row = panel['runs'][model]
        obs = row['score_budget']
        y = sorted(Counter(dict(panel['truth_counts'])).elements())
        bins = [sorted(Counter(dict(b)).elements()) for b in row['quartile_truth_counts']]
        actual = (obs['squared'], *obs['common'])
        vals, codes = check(key,row['forecast_ticks'],TICKS,y,bins,actual,witness)
        totals.update(dict(enumerate(vals)))
        expected[key] = vals, codes
    assert [totals[0],totals[1]] == [487,192]
    report = {key:{'plain':v[0], 'quartiles':v[1], 'rmse_thousandths':c[0],
                   'mean_score_thousandths':c[1]} for key,(v,c) in expected.items()}
    print('PASS. Sharp maxima under identical three-decimal scores',totals[0],totals[1])
    if archive_path is None and nasa_path is None and not source_check:
        return report
    from extract import archive, NASA, ZENODO, BASE, NAMES, MAIN
    from pyarrow.parquet import read_table
    nasa = archive(NASA,nasa_path)
    source = archive(ZENODO,archive_path)
    checked = set()
    print('Original archive precision')
    for cohort in sorted(panels):
        target = [min(int(v),125) for v in nasa.read('RUL_'+cohort+'.txt').split()]
        for model in NAMES:
            key = cohort+'-'+model
            path = BASE+MAIN+'/prediction_cache/'+model+'_'+cohort+'.parquet'
            data = read_table(BytesIO(source.read(path)),use_threads=False).to_pylist()
            rows = [r for r in data if r['split']=='test']
            assert [r['y_true'] for r in rows] == target
            p = [Fraction(r['y_pred']) for r in rows]
            d = lcm(*(v.denominator for v in p))
            x = [int(v*d) for v in p]
            actual = cost(x,target,d)
            ys = [t for v,t in sorted(zip(x,target))]
            n = len(ys)
            cuts = [(j*n+3)//4 for j in range(5)]
            bins = [sorted(ys[l:h]) for l,h in zip(cuts,cuts[1:])]
            result = check(key,sorted(x),d,sorted(ys),bins,actual,alt[key])
            assert result == expected[key]
            checked.add(key)
    assert checked == set(expected)
    print('PASS. Original predictions give the same reports and sharp maxima.')
    return report


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--evidence',type=Path,default=ROOT/'evidence')
    parser.add_argument('--witnesses',type=Path)
    parser.add_argument('--nasa',type=Path)
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--source',action='store_true',help='check original-precision ZIP archives')
    args = parser.parse_args()
    controls()
    validate(args.evidence,args.witnesses or args.evidence/'display_witnesses.json',
             args.nasa,args.archive,args.source)
