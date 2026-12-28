"""Exact envelopes on the two published ERCOT audits plus finite DP checks."""
import json
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

eta=F(22,25)
names=('scarcity_primary','calm','scarcity_confirm')

def controls():
    # Small whole-unit storage, unequal one-step limits. No clipping is used
    # by this independent exhaustive value recursion.
    count=0
    for prices in product((-2,0,3),repeat=4):
        low=min(p for p in prices for p in (F(p),F(p)/eta))
        high=max(p for p in prices for p in (F(p),F(p)/eta))
        for terminal in range(6):
            V={terminal:F(0)}
            for t in reversed(range(4)):
                W={}
                for s in range(6):
                    options=[v+(s-y)*prices[t]*(1 if s>=y else 1/eta)
                             for y,v in V.items() if -1-t%2<=y-s<=2-t%2]
                    if options: W[s]=max(options)
                V=W
                for i in V:
                    for j in V:
                        if i<j:
                            assert low*(j-i)<=V[j]-V[i]<=high*(j-i)
                            count+=1
    print('integer path value comparisons',count)

def report(path,field):
    data=json.loads(path.read_text(),parse_float=F)[field]
    net=pos=neg=F(0)
    for key in names:
        x,y=data[key]['baseline'],data[key]['corrected']
        assert min(x['liquidation'],y['liquidation'])>0
        net+=sum(y['revenue_'+k]-x['revenue_'+k] for k in ('as','energy'))
        value=y['liquidation']-x['liquidation']
        pos+=max(0,value)
        neg+=min(0,value)
    print(path.name,'nonterminal revenue change, USD',f'{float(net):.6f}')
    assert pos>0>neg
    for floor,cap in ((0,1),(0,2),(F(-1,10),2),(F(-1,4),2)):
        # Relative bounds on energy prices, scaled by each final LMP.
        lo,hi=min(floor,floor/eta),cap/eta
        print('range',floor,cap,'USD envelope',f'{float(net+lo*pos+hi*neg):.6f}',
              f'{float(net+hi*pos+lo*neg):.6f}')
    print('upper bound reaches zero at nonnegative price cap',f'{float(-net*eta/pos):.9f}')
    slope=(-net-2*pos/eta)/neg
    floor=slope*eta if slope<0 else slope
    print("upper bound reaches zero at floor with cap 2",f"{float(floor):.9f}")

controls()
root=Path(sys.argv[1])/'data/audit'
report(root/'w7_fern.json','phase2_panels')
report(root/'w5r_run.json','panels')
