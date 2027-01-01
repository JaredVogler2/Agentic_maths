"""Exact menu bounds for the number of successful baseline trials retained."""
from fractions import Fraction as F
import json


def sharp(n,m,g,h,d,L):
    N=n-g+1
    e=min(N,d+h)
    r=(L+e-1)//e
    return min(L*(N-1)-r*(N-e),r*d+(L-r)*m)


def best_fractional(n,g,h,d):
    N=n-g+1
    e=min(N,d+h)
    return F(N*(e-1),e)


def worst_loss(n,g,L):
    return max([F(0)]+[F(a*(n-g-a),L*a+1) for a in range(1,n-g)])


def fractions(V,g):
    # Brute force over individual pairs. V maps right credit to
    # best left credit. The objective here counts right credit.
    best=F(-1)
    for y,x in V.items():
        if x-y<g:continue
        best=max(best,y)
        for r,l in V.items():
            if l-r>=g or r<=y:continue
            p=F(x-y-g,x-y+r-l)
            best=max(best,y+(r-y)*p)
    return best


def menu(V,L):
    z={0:0}
    for j in range(1,L+1):
        w={}
        for i,a in z.items():
            for b,c in V.items():
                w[i+b]=max(w.get(i+b,-1),a+c)
        yield j,w
        z=w


def value(V,g):
    return max((b for b,a in V.items() if a-b>=g),default=-1)


def chain(blocks):
    a=b=0
    V={0:0}
    for x,y in blocks:
        a+=x
        b+=y
        V[b]=a
    return V


def single(n,m,g,h,d):
    e=min(n-g+1,d+h)
    left=g-1+e
    assert e>d and left<=n
    a=(1,0)
    b=(0,1)
    return chain([a]*left+[b]*d+[(0,e-d)]+[b,a]*(n-left)+[b]*(m-n+g-1))


def attained(n,g,L):
    if n-g<2:
        return 0
    a=max(range(1,n-g),key=lambda x:F(x*(n-g-x),L*x+1))
    high=g+a
    low_b=n-g+(L-1)*a+1
    V=chain([(1,0)]*high+[(0,1)]*low_b+[(1,0)]*(n-high)+[(0,1)]*max(0,n+1-low_b))
    t=max(i for i in V if i<=a)
    assert t==a and value(V,g)==a
    q=next(z for j,z in menu(V,L) if j==L)
    assert value(q,L*g)==L*a and fractions(V,g)-a==worst_loss(n,g,L)
    return 1


def enumerate_chains():
    # Enumerate distinct sequences of tied blocks, rather than counting
    # all permutations within a tied block again.
    def helper(n,m):
        if n+m==0:
            yield ()
            return
        for i in range(n+1):
            for j in range(m+1):
                if i+j==0:continue
                for s in helper(n-i,m-j):
                    yield ((i,j),)+s
    for n in range(1,5):
        m=n+1
        for p in helper(n,m):
            yield n,m,max(b for a,b in p),chain(p)


def check():
    tested=attain=panels=matched=0
    for n,m,h,V in enumerate_chains():
        panels+=1
        de={g:value(V,g) for g in range(1,n+1) if value(V,g)>=0}
        if not de:continue
        mu={g:fractions(V,g) for g in de}
        for g,d in de.items():
            assert mu[g]<=best_fractional(n,g,h,d)
        for L,Z in menu(V,4):
            for g,d in de.items():
                c=value(Z,g*L)
                assert L*d<=c<=sharp(n,m,g,h,d,L)
                assert F(c,L)<=mu[g]
                if h==1:
                    assert mu[g]-F(c,L)<=worst_loss(n,g,L)
                    matched+=1
                tested+=1
    for n in range(1,9):
        for m in (n+1,n+4):
            for g in range(1,n+1):
                for h in range(1,m+1):
                    for d in range(n-g+1):
                        V=single(n,m,g,h,d)
                        assert max(V)==m and V[m]==n
                        assert value(V,g)==d and fractions(V,g)==best_fractional(n,g,h,d)
                        for L,Z in menu(V,6):
                            assert value(Z,g*L)==sharp(n,m,g,h,d,L)
                            attain+=1
    losses=sum(attained(n,g,L) for n in range(2,12) for g in range(1,n) for L in range(1,8))
    return dict(chains=panels,by_denominator=tested,distinct_B=matched,
                exact_witnesses=attain,loss_witnesses=losses)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions.')
    print(json.dumps(check(),sort_keys=True,indent=2))
