"""Finite rank checks through eight plans for SUPPORT.md. Python standard library."""
from pathlib import Path
from nine import subsets

CASES=[(4,3,8),(5,4,11)]+[(8,m,(11*m+1)//4) for m in range(25,42,4)]


def basis(w,m):
    # Construct all admissible rows by pairing sums from opposite halves.
    r=len(w)//2
    left,right=subsets(w[:r]),subsets(w[r:])
    bits=[a+(b<<r) for j,arr in left.items() for a in arr for b in right.get(m-j,())]
    if len(bits)<len(w):return None
    if m==4:
        # Here an admissible minor must have determinant +/-4.
        # Ordinary integer elimination gives the rational rank.
        vectors={}
        for z in bits:
            row=[(z>>j)&1 for j in range(len(w))]
            for j in range(len(w)):
                if row[j]==0:continue
                if j not in vectors:
                    vectors[j]=row
                    break
                v=vectors[j]
                row=[v[j]*a-row[j]*b for a,b in zip(row,v)]
        return len(vectors)
    pivots={}
    for x in bits:
        while x:
            pivot=x&-x
            if pivot in pivots:x^=pivots[pivot]
            else:
                pivots[pivot]=x
                break
    return len(pivots)


def trial(k,m,d):
    # Partition in nonincreasing order. Counts in [0,8) slots would
    # overflow, so each coefficient gets a whole byte (max 2**7).
    mask=(1<<(8*(m+1)))-1
    total=0
    ranks=[0]*k
    def partitions(w,a,j,remaining,poly):
        nonlocal total
        if j==1:
            if not (1<=remaining<=a):return
            total+=1
            n=((poly>>(8*m))&255)+((poly>>(8*(m-remaining)))&255)
            if n<k:return
            r=basis(w+(remaining,),m)
            assert r is not None and r<k
            ranks[r]+=1
            return
        for x in range((remaining+j-1)//j,min(a,remaining-j+1)+1):
            partitions(w+(x,),x,j-1,remaining-x,(poly+(poly<<(8*x)))&mask)
    partitions((),m,k,d,1)
    return ' '.join(map(str,[k,m,d,total,sum(ranks),*ranks]))+'\n'


def run():
    return ''.join(trial(*p) for p in CASES)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    text=run()
    assert text==(Path(__file__).resolve().parents[1]/'evidence/jb_small.txt').read_text()
    print(text,end='')
