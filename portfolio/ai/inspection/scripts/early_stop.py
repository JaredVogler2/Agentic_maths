"""Cross-check the possible-union states for stopping variable-support dice."""
from itertools import product
from collections import Counter
import json


def run():
    counts=Counter()
    for grid in product(range(1,8),repeat=4):
        counts['support_patterns']+=1
        supports=[tuple(c for c in (1,2,4) if x&c) for x in grid]
        full=list(product(*supports))
        for tested in range(16):
            counts['subsets']+=1
            # Direct oracle from all complete outcomes consistent with the
            # actual observations. Count the microstates as equiprobable.
            setups={}
            for x in full:
                key=tuple(c if tested>>i&1 else 0 for i,c in enumerate(x))
                setups.setdefault(key,[]).append(x[0]|x[1]|x[2]|x[3])
            valid=0
            for x,possible in setups.items():
                seen=x[0]|x[1]|x[2]|x[3]
                counts['patterns_examined']+=1
                ordinary=seen!=7 and tested!=15
                early=seen!=7 and 7 in possible
                assert not early or ordinary
                counts['different_stopping_rules']+=int(ordinary!=early)
                valid+=early*len(possible)
            def rec(left,right):
                if left+1==right:
                    s=supports[left]
                    if tested>>left&1:
                        return Counter(s),{0}
                    return Counter({0:len(s)}),set(s)
                mid=(left+right)//2
                a,u=rec(left,mid)
                b,v=rec(mid,right)
                law=Counter()
                for i,r in a.items():
                    for j,t in b.items():
                        law[i|j]+=r*t
                return law,{x|y for x in u for y in v}
            mass,subset=rec(0,4)
            assert sum(mass.values())==len(full)
            assert valid==sum(t for x,t in mass.items() if x!=7 and any(x|y==7 for y in subset))
    assert counts['different_stopping_rules']>0
    return dict(counts)


if __name__=='__main__':
    assert __debug__
    print(json.dumps(run(),indent=2))
