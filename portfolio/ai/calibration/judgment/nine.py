"""Independent Python check of the nine-plan obstruction in BLIND.md.

The two banks contain 16 and 32 subset sums. Every compatible pair of
entries is an allowed row. Eliminate from the low end of the row instead
of the high end. Count all compatible partitions even when the cheap
subset-count test dismisses them.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys

@lru_cache(12000)
def subsets(values):
    sums=[0]
    for a in values:sums+=[x+a for x in sums]
    bins={}
    for m,s in enumerate(sums):bins.setdefault(s,[]).append(m)
    return bins


def rank(w):
    lo=subsets(w[:4])
    hi=subsets(w[4:])
    basis={}
    for s,arr in lo.items():
        for m in hi.get(57-s,()):
            for j in arr:
                row=j+16*m
                while row:
                    bit=row & -row
                    if bit not in basis:
                        basis[bit]=row
                        break
                    row^=basis[bit]
    return len(basis)


def verify():
    # Count subsets of weight j in the j-th 9-bit field. At most 2^8
    # subsets of nine positive entries can have a given weight, by pairing
    # sets differing in the last entry. There are no carries.
    effort=Counter()
    counts=[0]*9
    shifts=[9*(57-w) for w in range(58)]
    def extend(prefix,mass,left,maximum):
        if left==2:
            low=(mass+1)//2
            high=min(maximum,mass-1)
            if high<low:return
            effort['total']+=high-low+1
            base=(acc[-1]>>513)&511
            if mass<=57:base+=(acc[-1]>>shifts[mass])&511
            for a in range(low,high+1):
                b=mass-a
                number=base+((acc[-1]>>shifts[a])&511)+((acc[-1]>>shifts[b])&511)
                if number>=9:
                    k=rank(prefix+(a,b))
                    assert k<9
                    counts[k]+=1
            return
        top=min(maximum,mass-left+1)
        for v in range((mass-1)//left+1,top+1):
            acc.append((acc[-1]+(acc[-1]<<(9*v)))&limit)
            extend(prefix+(v,),mass-v,left-1,v)
            acc.pop()
    limit=(1<<522)-1
    acc=[1]
    extend((),157,9,57)
    return ' '.join(map(str,(effort['total'],sum(counts),*counts)))+'\n'


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    result=verify()
    assert result==(Path(__file__).resolve().parents[1]/'evidence/jb_nine.txt').read_text()
    print(result,end='')
