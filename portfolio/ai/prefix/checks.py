"""Independent exact finite certificates and randomized controls on small prefix trees."""
from fractions import Fraction as F
from random import Random
from itertools import permutations
from math import factorial
from quickcheck import price,value
from reference import direct,subset,construct,score
from exchange import block_exchange


def parts(n,limit):
    if n==0:
        yield ()
    for i in range(1,min(n,limit)+1):
        for rest in parts(n-i,i):
            yield (i,)+rest


def exact():
    total=0
    for n in range(1,41):
        maximum=F(0)
        for sol in parts(n,n):
            total+=1
            maximum=max(maximum,value(sol))
        assert maximum==price(n)[0]
    print('PASS',total,'integer partitions, all sizes 1 to 40')
    # Supporting line test by discrete marginal costs. Also applies at huge n.
    for n in list(range(1,10001))+[10**k+j for k in (6,12,30,60,120) for j in (-1,0,1)]:
        r,vec=price(n)
        p,q=r.numerator,r.denominator
        assert sum(vec)==n and r==value(vec)
        used=max((a-1)*q+i*p for i,a in enumerate(vec,1))
        free=min(a*q+i*p for i,a in enumerate(vec+(0,),1))
        assert used<=free and len(vec)<=3
    print('PASS 10,015 marginal certificates including 120-digit scales')


def generate(rng,n,style):
    alphabet=rng.randint(2,4)
    fixed=rng.randint(2,9)
    words=[]
    for i in range(n):
        if i and style=='duplicates' and rng.random()<.5:
            w=rng.choice(words)
        elif style=='nested':
            w=[0]*rng.randrange(1,12)
        else:
            d=fixed if style=='flat' else rng.randrange(1,18)
            w=[rng.randrange(alphabet) for _ in range(d)]
        words.append(w)
    weights={}
    for w in words:
        for i in range(1,len(w)+1):
            weights[tuple(w[:i])]=1 if style=='flat' else rng.randrange(1,160)
    def common(x,y):
        length=0
        for i,(a,b) in enumerate(zip(x,y)):
            if a!=b:
                break
            length+=weights[tuple(x[:i+1])]
        return length
    return [common(w,w) for w in words],[[common(x,y) for y in words] for x in words]


def controls():
    rng=Random(1193027)
    budgets=[F(0),F(1,100),F(1,20),F(1,4),F(1),F(3)]
    cases=orders=0
    for n in range(2,13):
        for i in range(48 if n<8 else (10 if n==8 else 4)):
            h,L=generate(rng,n,('ordinary','flat','duplicates','nested')[i%4])
            optimum=subset(h,L)
            W,D,O,T,U,V,S=optimum
            if n<=8:
                assert optimum==direct(h,L)
                orders+=factorial(n)
            assert F(D,O)<=price(n)[0]
            assert O>=sum(h) and D<=sum(h)+F(n*W,2)
            assert O>=n*min(h)+F((W-min(h))**2,2*max(h))
            for delta in budgets:
                order=construct(h,L,delta)
                work,delay=score(h,L,order)
                assert work<=W*(1+delta) and O<=delay<=D
                if not delta:
                    assert (work,delay)==(W,D)
                else:
                    ratio=max(2,1+1/delta)
                    assert delay*(ratio-1)<=O*ratio**2
                if delta in budgets[1:3]:
                    assert (U if delta==budgets[1] else V)<=delay
            d,w,first,a,last,b,k=block_exchange(h,L)
            assert (d,w)==(D,W) and U<=last<=first<=D and max(a,b)*100<=101*W
            cases+=1
    print('PASS',cases,'seeded trees,',orders,'permutations,',cases*len(budgets),'budget controls')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    exact()
    controls()
