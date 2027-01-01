"""Alternative one-prompt tie analysis and direct two-prompt checks."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations
import csv
from pathlib import Path

from .empirical import read,designs,BUDGETS,K,D
from .design import empirical_tree,product_tree
from .ties import solve


def verify(folder):
    with (folder/'refresh.csv').open(encoding='utf-8') as f:
        rows={(x['destination'],x['template'],x['fit'],x['method'],int(x['budget'])):x
              for x in csv.DictReader(f) if x['method'] in ('product','joint')}
    n1=n2=cases=0
    marks=defaultdict(list)
    for target,path in [('0.8B',folder),('2B',folder/'larger')]:
        data=read(path/'qwen_ranks.csv')
        for name,h,train,test in designs(data):
            if name=='pooled' or h=='unseen':continue
            # Enumerate ungrouped draws. Accumulate prefix inclusion probabilities
            # rather than using held-out prefix counts as a score.
            inclusion=defaultdict(Counter)
            for v in train:
                n1+=1
                for b in BUDGETS:
                    inclusion['both',1,b].update(empirical_tree([v],K,b))
            for u,v in combinations(train,2):
                n2+=1
                # Two prompts have marginal denominator two.
                p=tuple(tuple(int(i==x)+int(i==y) for i in range(3)) for x,y in zip(u,v))
                for b in BUDGETS:
                    inclusion['joint',2,b].update(empirical_tree((u,v),K,b))
                    inclusion['product',2,b].update(product_tree(p,b))
            # Every selected tree optimal for a single prompt includes the
            # matching path as far as the budget and first tail allow.
            held=Counter(v[:i] for v in test for i in range(1,D+1))
            extremes=defaultdict(list)
            for v in train:
                def active(w):
                    return int(w==v[:len(w)])
                tab=solve((),max(BUDGETS)+1,active,held.__getitem__)
                for b in BUDGETS:
                    z,l,r,_=tab[b+1]
                    assert z==1+min(b,v.index(K) if K in v else len(v))
                    extremes[b].append((l,r))
            for b in BUDGETS:
                low,high=[F(sum(a),64**2) for a in zip(*extremes[b])]
                for method in ('product','joint'):
                    rec=rows.pop((target,name,h,method,b))
                    for size,tag,den in [(1,'both',64),(2,method,2016)]:
                        counts=inclusion[tag,size,b]
                        assert sum(counts.values())==den*b
                        calc=sum(counts[w[:d]] for w in test for d in range(1,D+1))
                        assert F(calc,den*64)==F(rec['new_'+str(size)])
                        cases+=1
                    assert low<=F(rec['new_1'])<=high
                    marks[target,method].append((low,high,F(rec['source_high'])))
    assert not rows
    out=[f"Direct subset checks: {n1} single prompts and {n2} distinct pairs, {cases} means",
         "Single fresh prompt compared with best old transfer. Ties can be broken in hindsight.",
         "target method fresh_worst fresh_best old_best worst_fresh_minus_best_old strict_losses_of_old"]
    for (target,method),v in marks.items():
        assert len(v)==40
        low,high,old=[sum(a)/len(a) for a in zip(*v)]
        wins=sum(a>c for a,_,c in v)
        out.append(f"{target} {method} {low} {high} {old} {low-old} {wins}")
    return '\n'.join(out)+'\n'


if __name__=="__main__":
    if not __debug__:
        raise SystemExit('Run without -O')
    print(verify(Path(__file__).resolve().parents[1]/'evidence'),end='')
