# Counts ideals of H(R;k,k+1) (t requires t-k and t-k-1 when >=0) by a transfer DP over a window of k+1 bits.
# Used only to generate search terms for OEIS; cross-checked by brute force for R<=14.
import sys, itertools
from functools import lru_cache
def count(R,k):
    # state: membership bits of last k+1 elements (bit j = element t-1-j)
    from collections import Counter
    st=Counter({0:1}); 
    for t in range(R):
        new=Counter()
        for s,c in st.items():
            # option exclude
            new[(s<<1)&((1<<(k+1))-1)]+=c
            ok=True
            for d in (k,k+1):
                if t-d>=0 and not (s>>(d-1))&1: ok=False
            if ok: new[((s<<1)|1)&((1<<(k+1))-1)]+=c
        st=new
    return sum(st.values())
def brute(R,k):
    n=0
    for m in range(1<<R):
        if all(not(m>>t&1) or all(t-d<0 or m>>(t-d)&1 for d in (k,k+1)) for t in range(R)): n+=1
    return n
checked=0
for k in (1,2,3):
    for R in range(0,15):
        assert count(R,k)==brute(R,k); checked+=1
print("brute-force cross-checks passed:",checked)
print("diagonal k=1..10, R=2k^2:",[count(2*k*k,k) for k in range(1,11)])
for k in (2,3,4):
    print(f"k={k}, R=0..25:",[count(R,k) for R in range(26)])
