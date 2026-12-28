"""Replay the aggregate check for Li & Zhao (2025), PMC12331061, Tables 2–4."""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from decimal import Decimal, getcontext
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import denominators as four
from three_stats import Row, bounds, choices, direct, ratios, solve


def extract(path):
    """Save only numerical columns. Keys link duplicate preferred terms."""
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('table row key a pct ror lo hi prr chi2 ebgm'.split())
    doc = ET.parse(path)
    seen = {}
    for j in (2,3,4):
        table = doc.find(f".//table-wrap[@id='pone.0329088.t00{j}']")
        for i,tr in enumerate(table.findall('.//tr')[1:],1):
            t = [''.join(col.itertext()).strip() for col in tr]
            label = (j==2, t[0])
            key = seen.setdefault(label, f'{j}.{i}')
            a = t[1]
            pct = t[2] if j==2 else ''
            r,lo,hi = re.findall(r'\d+\.\d+',t[3 if j==2 else 2])
            p,extra,*_ = re.findall(r'\d+\.\d+',t[4 if j==2 else 3])
            e = re.match(r'\d+\.\d+',t[-1])[0]
            out.writerow([j,i,key,a,pct,r,lo,hi,p,extra if j!=2 else '',e])


def scaled(s):
    n = F(s)*200
    assert n.denominator==1
    return int(n)


def half(s):
    assert re.fullmatch(r'\d+\.\d{1,2}',s)
    return 10 if len(s.split('.')[1])==1 else 1


class Record(NamedTuple):
    row: Row
    lo: int
    hi: int
    hhi: int
    e: int
    pct: int


def read():
    data = defaultdict(dict)
    with (Path(__file__).resolve().parents[1]/'results/li_zhao.csv').open() as f:
        for s in csv.DictReader(f):
            j = int(s['table'])
            assert all(half(s[k])==1 for k in ('ror','prr','lo','ebgm'))
            row = Row(int(s['a']),scaled(s['ror']),scaled(s['prr']),scaled(s['chi2'] or '0'),
                      1,half(s['chi2'] or '0.00'))
            data[j][s['key']] = Record(row,scaled(s['lo']),scaled(s['hi']),half(s['hi']),
                                       scaled(s['ebgm']),scaled(s['pct'] or '0'))
    assert [len(data[j]) for j in (2,3,4)]==[26,30,30]
    common = data[3].keys() & data[4].keys()
    assert len(common)==15 and all(data[3][k]==data[4][k] for k in common)
    return data


@lru_cache(maxsize=20000)
def factor(D,M,a,c,z):
    """Enclose exp(z sqrt(1/a+1/b+1/c+1/d)) via outward Decimal steps."""
    b,d = D-a,M-c
    q = z*z*F(D*c*d+M*a*b,a*b*c*d)
    v = Decimal(q.numerator)/Decimal(q.denominator)
    return (v.next_minus().sqrt().next_minus().exp().next_minus(),
            v.next_plus().sqrt().next_plus().exp().next_plus())


def compare(D,M,a,c,z,upper,target):
    """Compare 200 times the predicted endpoint with the scaled target."""
    if target<=0:
        return 1
    low,high = factor(D,M,a,c,z)
    u,v = 200*a*(M-c), target*(D-a)*c
    if upper:
        u,v = v,u
    # Compare u with v*factor without rounding the products.
    sign = 1 if F(high)*v < u else -1 if F(low)*v > u else 0
    assert sign, 'Increase precision to separate endpoint from rounding boundary'
    return -sign if upper else sign


def endpoints(D,M,c,t,z):
    return all(compare(D,M,t.row.a,c,z,up,y-h)>0 and compare(D,M,t.row.a,c,z,up,y+h)<0
               for up,y,h in ((False,t.lo,1),(True,t.hi,t.hhi)))


def fit(D,M,records,z):
    cs = []
    for t in records:
        for c in choices(D,M,t.row):
            if endpoints(D,M,c,t,z):
                cs.append(c)
                break
        else:
            return None
    return cs


def soc_range(D,M,t,z):
    """Tight interval of c for ROR, PRR and both ROR limits in one SOC."""
    a,r,p = t.row[:3]
    low,high = ratios(D,M,a,r,p)
    for up,y in ((False,t.lo),(True,t.hi)):
        # Each endpoint decreases strictly. Find first c below each target.
        def first_below(target):
            l,h = low,high+1
            while l<h:
                mid = (l+h)//2
                if compare(D,M,a,mid,z,up,target)<0:
                    h = mid
                else:
                    l = mid+1
            return l
        low,high = first_below(y+1),first_below(y-1)-1
    assert low<=high
    def passes(c):
        return (1<=c<M and abs(F(200*a*(M-c),(D-a)*c)-r)<=1
                and abs(F(200*a*M,D*c)-p)<=1 and endpoints(D,M,c,t,z))
    assert passes(low) and passes(high) and not passes(low-1) and not passes(high+1)
    return low,high


def check_four(records):
    """Cross-check with the earlier EBGM inversion. Allow mixed chi-square precision."""
    rows = [(*t.row[:4],t.e) for t in records]
    def match(i,D,M):
        row = records[i].row
        return any(direct(D,M,c,row) and abs(F(200*row.a*(D+M),D*(row.a+c))-records[i].e)<=1
                   for c in four.witnesses(rows[i],D,M,row.hx))
    return {(D,M) for D,M in set(four.first(rows,1)) if all(match(i,D,M) for i in range(len(rows)))}


def summarize(pairs):
    by_d = defaultdict(list)
    for D,M in pairs:
        by_d[D].append(D+M)
    for D in sorted(by_d):
        values = sorted(by_d[D])
        assert values==list(range(values[0],values[-1]+1))
        print('D',D,'N',values[0],values[-1],'pairs',len(values))


def percentages(pairs,soc):
    return {(d,m) for d,m in pairs if all(abs(F(20000*t.row.a,d)-t.pct)<=1 for t in soc)}


def main():
    data = read()
    # Put the row of largest PRR first for the finite c bound.
    pt = list((data[4]|data[3]).values())
    rows = [t.row for t in pt]
    print('PT rows 60 distinct',len(rows),'SOC rows',len(data[2]))
    print('one-decimal fields',[(k,t.row.hx,t.hhi) for k,t in (data[4]|data[3]).items()
                                if t.row.hx>1 or t.hhi>1], '(key, chi and ROR upper half-widths x 200)')
    print('D and first c bounds',bounds(rows))
    pairs = solve(rows)
    print('three statistics at printed precision',len(pairs))
    summarize(pairs)
    for j in (3,4):
        separate = sorted((t.row for t in data[j].values()), key=lambda t:-t.p)
        assert solve(separate)==pairs
        print('Table',j,'alone gives same set')
    assert pairs==check_four(pt)
    print('four-statistic inversion gives same set')
    print('uniform 0.005 pairs',len(solve([r._replace(hx=1) for r in rows])))
    print('double printed half-width pairs',len(solve([r._replace(h=2,hx=2*r.hx) for r in rows])))
    z0,z1 = F('1.96'), F('1.959963984540054')
    with_ci = {(D,M) for D,M in pairs if fit(D,M,pt,z0)}
    print('with ROR intervals z=1.96',len(with_ci))
    summarize(with_ci)
    print('with ROR intervals z=1.959963984540054',sum(bool(fit(D,M,pt,z1)) for D,M in pairs))
    strict = [t._replace(hhi=1) for t in pt]
    print('with z=1.96 and uniform 0.005 endpoint tolerance',sum(bool(fit(D,M,strict,z0)) for D,M in pairs))
    soc = list(data[2].values())
    ok = percentages(with_ci,soc)
    print('also fit all Table 2 percentages',len(ok))
    summarize(ok)
    deficits = [m-sum(soc_range(d,m,t,z0)[1] for t in soc) for d,m in ok]
    print('M minus maximum summed SOC c over surviving pairs',min(deficits),max(deficits))
    pilot = {f'3.{i}' for i in range(1,6)}
    fresh = [t for k,t in (data[4]|data[3]).items() if k not in pilot]
    assert len(fresh)==40
    new_pairs = solve([t.row for t in fresh])
    new_ci = {(d,m) for d,m in new_pairs if fit(d,m,fresh,z0)}
    new_ok = percentages(new_ci,soc)
    print('excluding five pilot rows, pairs before / after CI / after percentages',
          len(new_pairs),len(new_ci),len(new_ok))
    summarize(new_ok)
    # Only now compare with the published aggregates in Figure 1.
    D,N = 3744,54336884
    M = N-D
    assert (D,M) in ok & new_ok and (1078,18278243-1078) not in pairs
    print('Figure 1 event pair passes, report pair excluded')
    cs = fit(D,M,pt,z0)
    assert all(direct(D,M,c,t.row) for t,c in zip(pt,cs))
    print('event witness c (Table 4 then nonoverlapping Table 3 rows)',*cs)
    # Regression test. The first comparison count misses a valid endpoint fit.
    t = data[3]['3.19']
    valid = list(choices(D,M,t.row))
    assert not endpoints(D,M,valid[0],t,z0)
    print('Table 3 row 19, first point and first CI c',valid[0],fit(D,M,[t],z0)[0])
    for t,c in zip(pt,cs):
        a = t.row.a
        if t.row.hx>1:
            print('one-decimal Pearson at witness',f'{N*(a*M-D*c)**2/(D*M*(a+c)*(N-a-c)):.8f}')
        if t.hhi>1:
            print('one-decimal ROR upper at witness',f'{Decimal(a*(M-c))*factor(D,M,a,c,z0)[0]/((D-a)*c):.8f}')
    assert sum(t.row.a for t in soc)==D
    for z in (z0,z1):
        ranges = [soc_range(D,M,t,z) for t in soc]
        lo,hi = map(sum,zip(*ranges))
        print('Figure 1 SOC z',float(z),'sum c',lo,hi,'M',M,'M minus sum',M-hi,M-lo)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    getcontext().prec = 45
    if len(sys.argv)==3 and sys.argv[1]=='--extract':
        extract(sys.argv[2])
    else:
        main()
