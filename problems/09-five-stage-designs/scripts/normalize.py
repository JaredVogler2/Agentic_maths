"""Small exhaustive regression test of the two cutoff envelopes."""
from itertools import accumulate, product

if not __debug__:
    raise ValueError("Run with assertions")

def decide(t, cut, trajectory):
    for end, r in zip(t, cut, strict=True):
        if trajectory[end-1] <= r:
            return False, end
    return True, t[-1]

for t in ((1,2,3,4,5),(1,3,4,6,8),(2,3,5,6,7)):
    trajectories=[list(accumulate(x)) for x in product((0,1),repeat=t[-1])]
    tests=0
    for cut in product(*(range(-1,i) for i in t)):
        # Test the envelopes after ensuring a nonnegative first cutoff.
        if cut[0]<0:
            continue
        r=list(accumulate(cut,max))
        s=[max(r[j]-t[j]+t[i] for j in range(i,5)) for i in range(5)]
        assert all(0<=s[i]-s[i-1]<=t[i]-t[i-1] for i in range(1,5))
        for path in trajectories:
            a,time=decide(t,cut,path)
            b,early=decide(t,s,path)
            assert a==b and early<=time
            tests+=1
    print(t,tests,'path comparisons passed')
