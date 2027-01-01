"""Solver-free check of all observed 0.8B scores and the dispatch example."""
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
import csv

if not __debug__:
    raise RuntimeError('Run without -O.')
HERE=Path(__file__).resolve()
ROOT=HERE.parents[1]
def rows(name):
    with (ROOT/'evidence'/name).open(encoding='utf-8') as stream:
        yield from csv.DictReader(stream)

def needs_sibling(tree):
    return any(s.endswith('2') and s[:-1]+'1' not in tree for s in tree)

def designs():
    groups=defaultdict(list)
    for row in rows('qwen_ranks.csv'):
        assert int(row['end_position'])==7
        path=''.join(str(min(int(row['rank_'+str(i)]),3)) for i in range(1,7))
        groups[row['task']].append(path)
    print('Distinct six-position paths under labels 1, 2, pooled remainder')
    for key,v in groups.items():
        print(key,len(set(v)))
    misses=Counter(); advantage=Counter()
    count=0
    for r in rows('designs.csv'):
        x=set(r['tree_rank_strings'].split())
        assert len(x)==int(r['budget']) and all(len(s)==1 or s[:-1] in x for s in x)
        misses[r['method']]+=needs_sibling(x)
        fold=r['training_half']
        task=r['task']
        if fold=='unseen':
            test=groups[task]
        else:
            test=[]
            for label,paths in groups.items():
                if task in (label,'pooled'):test.extend(paths[64:] if fold=='first' else paths[:64])
        empirical=Fraction(sum(w.startswith(v) for w in test for v in x),len(test))
        assert empirical==Fraction(r['test_observed'])
        if task!='pooled' and fold!='unseen' and r['method'] in ('robust','product'):
            advantage[task]+=(1 if r['method']=='robust' else -1)*empirical/10
        count+=1
    assert count==280 and dict(misses)=={'robust':22,'product':21,'tv':21,'joint':31}
    assert advantage['sort']==Fraction(-59,640) and advantage['dispatch']==Fraction(1,32)
    assert advantage['total']==advantage['json']==0
    print('Designs verifying at least one second choice without its first sibling',dict(misses))
    print('Within-template differences in observed means')
    for key,v in advantage.items():print(key,v)
    return groups

def small(group):
    # Width two and four nodes. Only the first four depths can contribute.
    trees={frozenset()}; options=set(trees)
    for _ in range(4):
        trees={tr|{p+j} for tr in trees for p in ('',*tr) for j in '12' if p+j not in tr}
        options.update(trees)
    assert len(options)==64
    marg=[Counter(v[d] for v in group) for d in range(4)]
    assert marg==[Counter({'2':35,'3':29}),Counter({'1':64}),
                  Counter({'1':29,'2':20,'3':15}),Counter({'1':29,'3':35})]
    for radius,law in [(0,{'3111':29,'2123':20,'2133':15}),
                       (4,{'2123':8,'2133':19,'2313':4,'3111':21,'3121':8,'3123':4})]:
        # One admissible joint law per radius supplies a simultaneous upper bound.
        assert sum(law.values())==64
        for d in range(4):
            h=Counter()
            for v,mass in law.items():h[v[d]]+=mass
            assert sum(abs(h[j]-marg[d][j]) for j in '123')<=2*radius
        def hits(tr):return sum(n for w,n in law.items() for v in tr if w.startswith(v))
        free_upper=max(map(hits,options))
        limited_upper=max(hits(t) for t in options if not needs_sibling(t))
        # Trees 2/21/211/212 and 1/2/21/211. Lower bounds by intersection.
        first=35-radius
        second=first-radius
        third=max(0,second-(15+radius))
        assert free_upper==first+second+third and limited_upper==first+second
        print('Dispatch, training first half, B=4, TV radius',str(Fraction(radius,64)),
              'free and required-sibling guarantees',Fraction(free_upper,64),Fraction(limited_upper,64))

if __name__=='__main__':
    small(designs()['dispatch'][:64])
    print('PASS. Replayed all held-out means and certified both sibling examples.')
