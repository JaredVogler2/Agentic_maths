"""Sharp factor tests. Plain Python. Place beside third.py and tickets.py."""
from bisect import bisect_left
from fractions import Fraction
from itertools import combinations
import json
from third import enumerate_feasible
from tickets import deterministic


def partitions(total, largest, prefix=()):
    if not total:
        yield prefix
    for i in range(1,min(total,largest)+1):
        yield from partitions(total-i,i,prefix+(i,))


def threshold_curve(x,v):
    # Hidden failure assignments meeting sum(x_i y_i)>=v. The maximizing
    # j entries have the largest weights. Given them, all remaining entries
    # can fail for free, and the heaviest reviewed ones fail first.
    p=[0]
    for i in x:
        p.append(p[-1]+i)
    return [bisect_left(p,v-p[-1]+size) for size in p]


def table(D,n,k):
    # Optimize the split of nk review opportunities over n lists by max-convolution.
    N=n*k
    if n==1:
        return D[k]
    cap=len(D)-1
    y=D
    for i in range(2,n+1):
        out=[0]*(min(N,i*cap)+1)
        for j in range(max(0,N-(n-i)*cap),len(out)):
            out[j]=max(y[j-h]+D[h] for h in range(max(0,j-len(y)+1),min(j,cap)+1))
        y=out
    return y[N]


def exhaust(limit=16):
    # For any menu worth v, enlarging the hidden family to all assignments
    # meeting x.y>=v can only shrink D. Drop unreviewed items, since their
    # inclusion cannot weaken a guarantee achievable using the support.
    # This tests the extremal ratio for all finite families, up to the
    # total slot limit. Check the threshold curve by raw subset enumeration.
    counts=dict(capacities=0,inclusion_vectors=0,thresholds=0,brute_curves=0)
    for N in range(1,limit+1):
        for n in range(1,N+1):
            if N%n:
                continue
            k=N//n
            best=Fraction()
            counts['capacities']+=1
            for x in partitions(N,n):
                counts['inclusion_vectors']+=1
                for v in range(1,N+1):
                    counts['thresholds']+=1
                    D=threshold_curve(x,v)
                    if N<=6:
                        family=[a for a in range(1<<len(x)) if sum(h for j,h in enumerate(x) if a>>j&1)>=v]
                        assert D==deterministic(family,len(x))[0]
                        counts['brute_curves']+=1
                    score=table(D,n,k)
                    best=max(best,Fraction(v,score))
            assert best==min(n,(N+3)//4),(n,k,best)
    return counts


def bounded_exhaust(limit=10):
    # Truncate the threshold family to at most d failures. For fixed j, a
    # candidate t hits pays at most the top t inside and top d-t outside.
    # Exchanging a smaller reviewed for a larger unreviewed weight can only
    # reduce this maximum for a given hit *cap*. Thus a heaviest j-set wins.
    counts=dict(triples=0,thresholds=0,brute_curves=0)
    for N in range(1,limit+1):
        for n in range(1,N+1):
            if N%n:
                continue
            k=N//n
            for d in range(1,min(n,(N+3)//4)+2):
                best=Fraction()
                counts['triples']+=1
                for x in partitions(N,n):
                    p=[0]
                    for y in x:
                        p.append(p[-1]+y)
                    m=len(x)
                    for v in range(1,p[min(d,m)]+1):
                        counts['thresholds']+=1
                        D=[next(t for t in range(min(d,j)+1)
                                if p[t]+p[min(m,j+d-t)]-p[j]>=v)
                           for j in range(m+1)]
                        if N<=6:
                            family=[a for a in range(1<<m) if a.bit_count()<=d
                                    and sum(h for j,h in enumerate(x) if a>>j&1)>=v]
                            assert D==deterministic(family,m)[0]
                            counts['brute_curves']+=1
                        best=max(best,Fraction(v,table(D,n,k)))
                assert best==min(d,n,(N+3)//4),(d,n,k,best)
    return counts


def sparse(n,k,d=None):
    N=n*k
    q=min(n,(N+3)//4,d or n)
    if d is None:
        d=q
    assert q>=2
    h=2*q-2
    A=list(range(N-q))
    c=len(A)
    slots=iter(range(c+1,c+1+h*(q-1)))
    groups=[tuple(next(slots) for j in range(q-1)) for i in range(h)]
    m0=c+1+h*(q-1)
    pad=N+d-q if d>q else 0
    m=m0+pad
    T=[('P','V'+str(i),'W'+str(i)) for i in range(m)]
    T += [('R','V'+str(i),'W'+str(i)) for i in A]
    T += [('S','V'+str(i),'W'+str(i)) for i in range(m0,m)]
    b={'P':d,'R':N-2*q+h*q,'V'+str(c):h,'W'+str(c):h}
    if pad:
        b['S']=N
    for i,G in enumerate(groups):
        for j,a in enumerate((c,)+G):
            row='U%d.%d'%(i,j)
            v='X%d.%d'%(i,j)
            w='Y%d.%d'%(i,j)
            z='Y%d.%d'%(i,(j+1)%q)
            T.extend([(row,'V'+str(a),w),(row,v,z),('R',v,'W'+str(a))])
    assert len(T)==2*N+8*q*q-12*q+3+2*pad and len(set(T))==len(T)
    b.update({x:1 for t in T for x in t if x not in b})
    H=set(combinations(A,q))|{(c,)+G for G in groups}
    H={y+x for y in H for x in combinations(range(m0,m),d-q)}
    sols=enumerate_feasible(T,b)
    assert len(sols)==len(H)
    assert {tuple(i for i in chosen if i<m) for chosen in sols}==H
    inclusions=tuple([q]+[1]*len(A))
    assert min(sum(q if i==c else int(i<c) for i in y) for y in H)==q
    assert table(threshold_curve(inclusions,q),n,k)==1
    # Preserve the extra B_i's in a second check using independent group splits.
    # In a group with q-1 extra positions, distributing a total d among h
    # groups maximizes the minimum number selected at floor(d/h).
    D=[]
    for j in range(m0+1):
        D.append(max(min(max(0,t+q-len(A)),center+(j-center-t)//h)
                     for center in range(2) for t in range(len(A)+1)
                     if 0<=j-center-t<=h*(q-1)))
    if pad:
        D=[max(D[j-i]+max(0,i-N) for i in range(max(0,j-m0),min(j,pad)+1)) for j in range(m+1)]
    assert D.index(1)==N-2*q+2 and D.index(2)==N+1 and table(D,n,k)==1
    if m<=12:
        assert deterministic({sum(1<<a for a in sol) for sol in H},m)[0]==D
    return dict(n=n,k=k,d=d,ratio=q,labels=m,triples=len(T),assignments=len(sols))


def check():
    return dict(universal=exhaust(),bounded=bounded_exhaust(),sparse=[sparse(*x) for x in
        [(2,3),(2,4),(3,2),(3,3),(3,4),(4,2),(4,3),(5,1),(6,1),(7,1),(8,1),(9,1),(5,1,3),(3,2,3),(4,3,2),(9,1,2)]])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization.')
    print(json.dumps(check(),indent=2))
