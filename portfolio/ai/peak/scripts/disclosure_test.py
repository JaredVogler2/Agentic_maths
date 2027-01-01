"""Retest release-count certificates by explicit indistinguishable launches."""
from itertools import combinations,combinations_with_replacement,product,chain
from collections import Counter
import json
if __package__:
    from . import aggregate,aggregate_test,disclosure
else:
    import aggregate,aggregate_test,disclosure

OUT=aggregate.sharing.BASE/'disclosure_test.json'


def verify(batch,B,counts):
    a,d=zip(*batch)
    n=len(a)
    rows=aggregate.groups(a,d,B)
    dates=sorted(set(d))
    lengths=tuple(x//B for x in a)
    answers={}
    for tr in aggregate_test.assignments(lengths):
        def load(t,ext=-1):
            active=[i for i in range(n) if d[i]+int(i==ext)>=t]
            p=len({v for i in active for v in tr[i]})
            return p,p+sum((a[i]%B+t+B-1)//B for i in active)
        cases=[load(t) for t in dates]
        nominal=max(v[1] for v in cases)
        curve=tuple(v[0] for v in cases)+(0,)
        robust=max([nominal]+[load(t+1,i)[1] for i,t in enumerate(d)])
        answers.setdefault(curve,set()).add((nominal,robust))
    m=len(dates)
    subsets=list(chain.from_iterable(combinations(range(m),k) for k in range(m+1)))
    for curve,case in answers.items():
        nominal=min(case)[0]
        for C in (nominal,nominal+1):
            if any((v+t+B)//B>C for v,t in batch):continue
            counts['launches']+=1
            expected={}
            for shown in subsets:
                entries={r for y,z in answers.items() if all(y[i]==curve[i] for i in shown)
                         for p,r in z if p<=C}
                mark='positive' if min(entries)>C else 'zero' if max(entries)<=C else 'unknown'
                assert disclosure.direct(rows,curve,C,shown)==mark
                expected[shown]=mark
                counts['all_subsets']+=1
            typ,certificate=disclosure.flag(rows,curve,C)
            assert typ==expected[tuple(range(m))]
            if typ!='unknown':
                assert expected[certificate]==typ
                assert len(certificate)==min(len(s) for s in expected if expected[s]==typ)
                counts['minimum_'+typ+'_'+str(len(certificate))]+=1
            else:counts['unresolved']+=1


def run():
    c=Counter()
    for n in range(1,5):
        for seq in combinations_with_replacement(product((0,1,2,3),range(1,4)),n):
            verify(seq,2,c)
    a=aggregate.groups([3,3,3,3],[1,1,4,4],2)
    assert disclosure.flag(a,[3,2,0],8)==('positive',(0,1))
    for other in [[3,1,0],[2,2,0]]:
        assert aggregate.maxima(a,other)[2]==8
    return dict(c)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),indent=2,sort_keys=True))
