"""Optional numerical counterexample search for the small-n claim, independent of the proof."""
from functools import lru_cache
from itertools import product

import numpy as np
from scipy.optimize import linprog

from quickcheck import price


@lru_cache(None)
def hierarchies(labels):
    """Unordered splits by assigning the smallest label to the left."""
    if len(labels)==1:
        return (labels[0],)
    choices=[]
    for m in range(1<<(len(labels)-1)):
        x=[labels[0]]
        y=[]
        for i,v in enumerate(labels[1:]):
            (x if m & (1<<i) else y).append(v)
        if y:
            choices.extend(product(hierarchies(tuple(x)),hierarchies(tuple(y))))
    return choices


def linear_program(tree,n,equal):
    sets=[]
    pairs=[]

    def visit(t):
        i=len(sets)
        sets.append([])
        if type(t) is int:
            sub=[t]
        else:
            left=visit(t[0])
            right=visit(t[1])
            pairs.append((left,right))
            sub=sorted(sets[left[0]]+sets[right[0]])
        sets[i]=sub
        return list(range(i,len(sets)))

    visit(tree)
    m=len(sets)
    width=m+len(pairs)
    # Cost variables for all vertices' incoming edges (including a possible stem)
    # followed by one lower envelope variable per sibling pair.
    coef=[sum(n-i for i in p if i-1 not in p) for p in sets]
    target=np.array(coef+[0]*len(pairs))
    obj=np.array([len(p) for p in sets]+[1]*len(pairs))
    lhs=np.zeros((len(pairs)*2,width))
    for j,(a,b) in enumerate(pairs):
        lhs[2*j:2*j+2,m+j]=1
        lhs[2*j,a]=-len(sets[b[0]])
        lhs[2*j+1,b]=-len(sets[a[0]])
    eq=target[None,:]
    if equal:
        paths=np.zeros((n,width))
        for i in range(n):
            for j,p in enumerate(sets):
                paths[i,j]=int(i in p)
        eq=np.vstack([target,paths[1:]-paths[0]])
    result=linprog(-obj,lhs,np.zeros(len(lhs)),eq,np.eye(len(eq))[0],method='highs')
    assert result.success
    return -result.fun


def run():
    count=0
    for n,flat in enumerate((1,1,1,31/29,11/10,29/26),2):
        ts=hierarchies(tuple(range(n)))
        for equal in (False,True):
            maximum=max(linear_program(t,n,equal) for t in ts)
            expected=flat if equal else float(price(n)[0])
            assert abs(maximum-expected)<1e-7
            print(n,'equal' if equal else 'free',len(ts),round(maximum,10),flush=True)
            count+=len(ts)
    assert count==22928
    print('PASS',count,'numerical LPs')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    run()
