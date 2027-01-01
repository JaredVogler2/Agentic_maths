"""Whole disagreement intervals certified by endpoint sums only. Python 3.11+."""
from pathlib import Path
from collections import Counter
import json

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'evidence'


def spectrum(size,group):
    evidence=json.loads((BASE/f'arena_{size}_{group}_frontier.json').read_text())
    prices=json.loads((BASE/f'arena_{size}_loss.json').read_text())
    answer=[]
    for sign in (1,-1):
        totals=prices[group+str(sign)]['half_points']
        base=0
        gaps=[]
        balance=Counter()
        support=1
        for (u,v,h,n,items),chosen in zip(evidence,totals,strict=True):
            low,high=next((a,b) for r,a,b in items if r==chosen)
            balance[u]+=chosen-h
            balance[v]-=chosen-h
            base+=low
            if high>low:
                gaps.append(high-low)
            support=(support << low) | (support << high)
        assert not any(balance.values())
        width=0
        for diff in sorted(gaps):
            assert diff<=width+1
            width+=diff
        assert support==((1<<(1+width))-1)<<base
        answer.append(dict(low=base,high=base+width,positive_gaps=len(gaps),
                           unit_gaps=gaps.count(1),max_gap=max(gaps)))
    assert answer[0]['high']>=answer[1]['low']-1
    return answer


def check():
    return {s+'_'+g:spectrum(s,g) for s in ('100k','140k') for g in ('small','all')}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run without -O")
    print(json.dumps(check(),indent=2))
