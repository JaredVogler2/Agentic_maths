"""Independent TU stress-test, including all signed 3x4 matrices up to column operations."""
from itertools import combinations,combinations_with_replacement,product
from collections import defaultdict,Counter
from math import factorial
import json


def tu(cols):
    for a,b in combinations(cols,2):
        if any(abs(a[i]*b[j]-a[j]*b[i])>1 for i,j in ((0,1),(1,2),(0,2))):
            return False
    for a,b,c in combinations(cols,3):
        det=sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3]) for i in range(3))
        if abs(det)>1:
            return False
    return True


def systems():
    cols=[c for c in product((-1,0,1),repeat=3) if next((a for a in c if a),1)>0]
    count=Counter()
    F=set()
    for A in combinations_with_replacement(cols,4):
        count['canonical_matrices']+=1
        if not tu(A): continue
        count['tu']+=1
        if any(all(v) for v in A):
            count['tu_with_dense_column']+=1
        den=1
        for z in Counter(A).values():
            den*=factorial(z)
        count['tu_labelled_signed']+=factorial(4)//den * 2**sum(any(v) for v in A)
        seen=defaultdict(list)
        for x in range(16):
            b=tuple(sum(v[i] for j,v in enumerate(A) if x>>j&1) for i in range(3))
            seen[b].append(x)
        for fam in seen.values():
            F.add(tuple(sorted(fam)))
    out=defaultdict(set)
    for f in F:
        for m in range(1,5):
            for take in combinations(range(4),m):
                p={sum(((a>>i)&1)<<j for j,i in enumerate(take)) for a in f}
                for sign in range(1<<m):
                    # Flipping a column and complementing its 0-1 assignment
                    # preserves the fiber after shifting b by the old column.
                    out[m].add(tuple(sorted(x^sign for x in p)))
    return count,out


def check():
    c,systems_by_size=systems()
    for m,F in sorted(systems_by_size.items()):
        c['projected_families']+=len(F)
        masks=range(1<<m)
        for H in sorted(F):
            D=[0]*(m+1)
            lists={a:[] for a in H}
            for I in masks:
                minimum=min((I&a).bit_count() for a in H)
                for a in H:
                    if (I&a).bit_count()==minimum:
                        lists[a].append(I)
                j=I.bit_count()
                D[j]=max(D[j],minimum)
            pred=[0]
            for n in range(1,5):
                prev=pred
                pred=[max(prev[s-j]+D[j] for j in range(max(0,s-len(prev)+1),min(s,m)+1)) for s in range(n*m+1)]
                basis=[(n+1)**j for j in range(m)]
                powers={}
                for a,W in lists.items():
                    # All count vectors realizable by n lists sharing this
                    # optimizer. No turn carries in base n+1.
                    shifts=[sum(b for j,b in enumerate(basis) if I>>j&1) for I in W]
                    reach=1
                    for _ in range(n):
                        old=reach
                        for t in shifts:
                            reach|=old<<t
                    powers[a]=reach
                attained=[0]*(n*m+1)
                for label,x in enumerate(product(range(n+1),repeat=m)):
                    x=x[::-1]
                    value={a:sum(x[i] for i in range(m) if a>>i&1) for a in H}
                    v=min(value.values())
                    assert all((powers[a]>>label)&1 for a in H if value[a]==v)
                    c['common_optimizer_checks']+=1
                    attained[sum(x)]=max(attained[sum(x)],v)
                # Check every total size, even when not divisible by n.
                assert attained==pred,(m,H,n,attained,pred)
                c['integer_total_values']+=n*m+1
                c['equal_budget_values']+=m+1
    return c


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization.')
    print(json.dumps(check(),indent=2,sort_keys=True))
