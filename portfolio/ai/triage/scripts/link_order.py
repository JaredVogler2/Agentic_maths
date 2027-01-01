"""Small exact checks of the two linked-list arguments.

The hardness exercise compares every subset choice with urgent relocations.
The near-agreement exercise compares explicit enumeration with permutations.
"""
from itertools import combinations, permutations, product
from random import Random
import json
from math import comb


def example(a, target):
    m = len(a)
    assert m >= 2 and all(x>0 for x in a) and 0<=target<=sum(a)
    A = sum(a)+2
    items = [A*3**i+v for i,x in enumerate(a) for v in (0,x)]
    want = target+sum(items[::2])
    dummy = [sum(items)+j+1 for j in range(m-2)]
    tilt = want+sum(dummy)
    B = 2*(1+tilt+sum(items))
    p = 3*m-1
    n = 20*p
    low = [(-B-j,-B-j) for j in range(4*p)]
    middle = [(z,-z) for z in items]+[(-z,z) for z in dummy]
    peak = (B+tilt,B-tilt)
    high = [(3*B+j,3*B+j) for j in range(15*p)]
    points = low+middle+[peak]+high
    assert len(points)==n
    scale = 4*B+n
    assert all(abs(v)<scale for pair in points for v in pair)
    for j in (0,1):
        order = sorted(range(n),key=lambda i:points[i][j])
        assert len({a[j] for a in points})==n
        assert set(order[:4*p])==set(range(4*p))
        assert all(set(order[:t*p])==set(range(t*p)) for t in (5,10,15))
    assert [sum(v[j] for v in [low[0],*middle[2*m:],peak]) for j in (0,1)]==[want,-want]
    # Every candidate omitting all urgent units uses rows outside the first fifth.
    # Any inclusion of a high row or the peak violates the sum of the two bounds.
    # The following exhaustive check retains the negative dummy rows.
    hits = majorization = 0
    for proposed in combinations(middle,m):
        if sum(w[0] for w in proposed)!=want:
            continue
        hits+=1
        assert all(w[0]>0 for w in proposed)
        for j in (0,1):
            before = sorted([low[0][j],peak[j]]+[w[j] for w in middle[2*m:]],reverse=True)
            after = sorted([w[j] for w in proposed],reverse=True)
            assert sum(before)==sum(after)
            assert all(sum(before[:k])>sum(after[:k]) for k in range(1,m))
            majorization += m-1
    original = sum(sum(t)==target for t in product(*[(0,b) for b in a]))
    assert original==hits
    return comb(len(middle),m),hits,majorization


def hard_check():
    counts = dict(instances=0, exams=0, solutions=0, strict_prefixes=0, failures=0)
    for m in (2,3,4):
        for a in product((1,2,4), repeat=m):
            for target in range(sum(a)+1):
                k,h,b = example(a,target)
                counts['instances']+=1
                counts['exams']+=k
                counts['solutions']+=h
                counts['strict_prefixes']+=b
                counts['failures']+=int(not h)
    assert counts['solutions'] and counts['failures']
    return counts


def order_candidates(x,labels,cap):
    """Unrestricted bins, one common capacity, threshold zero."""
    n = len(labels)
    orders = [sorted(range(n), key=s.__getitem__) for s in x]
    rank = [{i:t for t,i in enumerate(o)} for o in orders]
    discordant = set()
    for a,b in combinations(orders[0],2):
        if any(p[a]>p[b] for p in rank):
            discordant.update([a,b])
    active = sorted(discordant)
    u = sorted(y for y in labels if y<=0)
    v = sorted(y for y in labels if y>0)
    fixed_in = [i for i in orders[0][:cap] if i not in discordant]
    fixed_out = [i for i in orders[0][cap:] if i not in discordant]
    for status in product((False,True), repeat=len(active)):
        urgent = {i for i,t in zip(active,status) if t}
        remain = len(u)-len(urgent)
        for inside in range(len(fixed_in)+1):
            if not 0<=remain-inside<=len(fixed_out):
                continue
            which = urgent|set(fixed_in[:inside])|set(fixed_out[:remain-inside])
            target = [None]*n
            for sel,values in ((True,u),(False,v)):
                for i,y in zip((j for j in orders[0] if (j in which)==sel),values):
                    target[i]=y
            anc = [i for i in active if i in which]
            rest = [i for i in active if i not in which]
            for s in permutations(anc):
                for t in permutations(rest):
                    result=target.copy()
                    for i,j in zip(anc+rest,s+t):
                        result[i]=target[j]
                    yield tuple(result)


def easy_check():
    rng = Random(6134)
    counts = dict(scenarios=0, full_permutations=0, reduced_assignments=0, changed_sets=0,
                  different_acceptance=0)
    for n,m in ((4,12),(5,20),(6,24),(7,7)):
        for trial in range(m):
            # Different values and a restricted region of rank reversals
            rows = list(range(n))
            rng.shuffle(rows)
            cap = rng.randrange(1,n)
            urgent = rng.randrange(1,n)
            labels = list(range(1-urgent,1+n-urgent))
            rng.shuffle(labels)
            xs = []
            for j in range(2+trial%2):
                pos = rows.copy()
                if j:
                    for t in range(trial%4):
                        a = rng.randrange(n-1)
                        pos[a],pos[a+1]=pos[a+1],pos[a]
                xs.append(tuple(4*p+rng.randrange(4)-8 for p in pos))
            picks=[set(sorted(range(n),key=z.__getitem__)[:cap]) for z in xs]
            counts['different_acceptance']+=int(picks[0]!=picks[1])
            def cost(ys):
                return tuple(t for x in xs for t in (
                    sum((a-b)**2 for a,b in zip(x,ys)),
                    sum(max(a-b,2*(b-a)) for a,b in zip(x,ys))))
            ceilings=cost(labels)
            def attainable(seq,how):
                out=set()
                for y in seq:
                    counts[how]+=1
                    if all(t<=v for t,v in zip(cost(y),ceilings)):
                        out.add(tuple(sum(y[i]<=0 for i in picked) for picked in picks))
                return out
            before=counts['reduced_assignments']
            whole=attainable(permutations(labels),"full_permutations")
            smaller=attainable(order_candidates(xs,labels,cap),"reduced_assignments")
            assert whole==smaller and whole
            counts['changed_sets']+=int(len(whole)>1)
            counts['scenarios']+=1
            assert counts['reduced_assignments']>before
    return counts


def run():
    return dict(subset_reduction=hard_check(),rank_parameter=easy_check())


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    print(json.dumps(run(), indent=2))
