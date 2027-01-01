"""Apply the dated sales check using exact decimal arithmetic throughout."""
import csv,gzip,io,json,hashlib
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from decimal import Decimal

ROOT=Path(__file__).resolve().parents[1]/'evidence'
MONTHS=(6,7,8,9)
YEARS=(2019,2026)
VARIABLES=('whs_sales','rtl_sales')


def load(folder):
    records={}
    data=gzip.decompress((folder/'sales.csv.gz').read_bytes())
    ledger=json.loads((folder/'sales_source.json').read_text())
    assert hashlib.sha256(data).hexdigest()==ledger['data_sha256']
    checks=Counter()
    months={(int(x['calendar_year']),int(x['cal_month_num'])):
            int(x['records']) for x in ledger['months']}
    assert 2026==max(y for y,m in months)
    assert {m for y,m in months if y==2026}==set(MONTHS+(11,))
    for row in csv.DictReader(io.StringIO(data.decode('utf8'))):
        y,m=int(row['calendar_year']),int(row['cal_month_num'])
        key=(y,m,row['item_code'])
        assert key not in records and y in YEARS and m in MONTHS+(11,)
        checks[y,m]+=1
        for name in VARIABLES:
            v=Decimal(row[name]) if row[name] else Decimal('NaN')
            row[name]=F(v) if v.is_finite() else None
        records[key]=row
    assert checks==Counter({(y,m):months[y,m] for y,m in product(YEARS,MONTHS+(11,))})
    return records


def profile(records,y,channel):
    union={code for a,m,code in records if a==y and m in MONTHS}
    counts=Counter(union=len(union))
    hits=[]
    shapes=Counter()
    for code in sorted(union):
        row=[records.get((y,m,code)) for m in MONTHS]
        if None in row:
            counts['incomplete']+=1
            continue
        counts['complete']+=1
        v=[r[channel] for r in row]
        if None in v:
            counts['invalid']+=1
            continue
        if min(v)<0:
            counts['negative']+=1
            continue
        counts['eligible']+=1
        change=len({r['item_type'] for r in row})>1
        counts['type_change']+=int(change)
        a,b,c,z=sorted(v)
        if a==z:
            counts['constant']+=1
            continue
        counts['varying']+=1
        d=b-a
        if d>0 and b==c:
            shapes[(z-a)/d]+=1
        if d<=0 or c!=b or z!=a+6*d:continue
        counts['matches']+=1
        counts['start_zero']+=int(a==0)
        counts['type_change_matched']+=int(change)
        later=records.get((y,11,code),{}).get(channel)
        ok=(later is not None and later>=0)
        counts['november']+=int(ok)
        counts['outside']+=int(ok and later not in v)
        hits.append((code,a,d))
    c=counts
    assert c['union']==c['incomplete']+c['complete']
    assert c['complete']==c['negative']+c['invalid']+c['eligible']
    assert c['eligible']==c['constant']+c['varying']
    assert c['matches']==shapes[6]==len(hits)
    names=('union complete incomplete invalid negative eligible type_change constant '
           'varying matches start_zero type_change_matched november outside').split()
    out={k:c[k] for k in names}
    out.update(sum_d=str(sum(d for _,a,d in hits)),
               fraction_eligible=str(F(len(hits),c['eligible'])),
               fraction_varying=str(F(len(hits),c['varying'])),
               matched_item_codes=[s for s,_,_ in hits])
    return out,sorted(shapes.items(),key=lambda p:-p[1])


def exact(d,s,target):
    """Generate from an empty system. Positive demand, orders and costs are in one unit."""
    def carry(stock,law):
        x,*rest=stock
        if not rest:
            return sum(max(F(0),x-u) for u in law)/len(law)
        return sum(carry((max(F(0),x-u)+rest[0],*rest[1:]),law)
                   for u in law)/len(law)
    return target-carry(s,d)


def simulate(d,lead,target,path):
    assert min(d)>=0 and target>=0
    state=(F(0),)*lead
    orders=[]
    costs=[]
    for case in path:
        y=state[0]-d[case]
        costs.append(max(y,0)+F(5,2)*max(0,-y))
        q=exact(d,state,target)
        assert q>=0
        orders.append(q)
        a,b,*rest=(*state,q)
        state=(max(0,a-d[case])+b,*rest)
    return orders,costs


def transformations():
    # On the first L sales there is nothing to satisfy demand. Costs here
    # include the price of all unfilled sales, including a constant shift.
    d=(F(0),F(1),F(1),F(6))
    a=F(7,3)
    r=F(2,5)
    count=0
    for lead in (1,2,3):
        for u in (F(0),F(5,4),F(23,16),F(3)):
            for seq in product((0,1,3),repeat=4):
                path=seq+seq[::-1]
                q,c=simulate(d,lead,u,path)
                new=tuple(a+r*j for j in d)
                x,y=simulate(new,lead,a+r*u,path)
                assert all(z==a+r*t for z,t in zip(x,q,strict=True))
                assert all(z==r*t+(F(5,2)*a if j<lead else 0)
                           for j,(z,t) in enumerate(zip(y,c,strict=True)))
                count+=1
    return count


def inequality_checks():
    # Convexity is for cumulative forecasts (equivalently concavity of
    # total orders), not for the realized finite-horizon costs.
    count=0
    x=(F(1),F(1,2),F(4))
    y=(F(0),F(9,4),F(6,5))
    r=F(3,7)
    z=tuple(a*r+b*(1-r) for a,b in zip(x,y))
    for L in (1,2,3):
        for a,b in [(F(3,2),F(2)),(F(0),F(5)),(F(3),F(1,4))]:
            for path in product(range(3),repeat=4):
                q=sum(simulate(x,L,a,path)[0])
                v=sum(simulate(y,L,b,path)[0])
                w=sum(simulate(z,L,a*r+b*(1-r),path)[0])
                assert w>=q*r+v*(1-r)
                count+=1
    return count


def run(folder=ROOT):
    r=load(folder)
    prices=json.loads((folder/'price_turns.json').read_text())['price_comparisons']
    # In units of d. The price certificate uses the half-sized law.
    shock={key:[str(2*F(x)) for x in c['2.50']['difference']]
           for key,c in prices.items()}
    assert F(shock['1'][1])<F(-28,1000) and F(shock['2'][0])>F(27,1000)
    counts={str(y):{f:profile(r,y,f)[0] for f in VARIABLES} for y in YEARS}
    return dict(profiles=counts,normalized_gaps=shock,translation_paths=transformations(),
                convexity_paths=inequality_checks())


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    answer=run()
    assert answer==json.loads((ROOT/'sales.json').read_text())
    print('PASS sales shape and empirical-law transformations')
