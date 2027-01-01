"""Exact independent check for the binary learning curves, Python >=3.10."""
from fractions import Fraction as F
import json
from math import comb, gcd, lcm
from pathlib import Path


def clean(a):
    z = list(a) or [F(0)]
    while len(z)>1 and z[-1]==0:
        z.pop()
    return [F(q) for q in z]


def add(*terms):
    result = [F(0)]*max(map(len, terms))
    for t in terms:
        for j, x in enumerate(t):
            result[j] += x
    return clean(result)


def mult(*terms):
    z = [F(1)]
    for t in terms:
        y = [F(0)]*(len(z)+len(t)-1)
        for i, v in enumerate(z):
            for j, u in enumerate(t):
                y[i+j] += v*u
        z = clean(y)
    return z


def neg(z):
    return [-v for v in z]


def normalize(z):
    d = lcm(*(x.denominator for x in z))
    a = [int(d*x) for x in z]
    g = gcd(*a)
    return clean(F(x,g) for x in a) if g else clean([0])


def divide(u,v):
    assert v[-1] != 0
    ans = [F(0)]*(len(u)-len(v)+1)
    while len(u)>=len(v) and u[-1]:
        q = u[-1]/v[-1]
        i = len(u)-len(v)
        ans[i] = q
        u = add(u, mult([-q], [0]*i+v))
    return clean(ans),u


def exact(u,v):
    a,b=divide(u,clean(v))
    assert b==[0]
    return a


def ev(u,x):
    y = 0
    for v in reversed(u):
        y = y*x+v
    return y


def chain(u):
    seq = [normalize(u), normalize(clean(i*v for i,v in enumerate(u) if i))]
    while True:
        _,rem=divide(seq[-2], seq[-1])
        if rem==[0]:
            return seq
        seq.append(normalize(neg(rem)))


def roots(seq,a,b):
    def changes(x):
        v = [ev(u, x) for u in seq]
        assert v[0] != 0
        s = [w>0 for w in v if w]
        return sum(a!=b for a,b in zip(s,s[1:]))
    return changes(a)-changes(b)


def fitted(s,j,lo,hi):
    if s==0:
        return [F(0)],[F(0)],[F(1)]
    if s==1:
        return [F(1)],[F(1)],[F(1)]
    t = 1-s
    A = [sum(s**h for h in range(i+1)) for i in range(j+1)]
    U = (1+t*s**j)/A[j]
    assert U>t and U*A[j]>1 and (j==0 or U*A[j-1]<1)
    B = sum(t**i*A[i] for i in range(j))
    C = 1+s*t*sum((s*t)**i for i in range(j))
    right = s*B/C
    left = right+s*t**(2*j)*A[j]/(C*(1+(s*t)**(j+1)))
    assert (1+hi)*s*right<1<(1+lo)*s*left
    L = [s,-s]
    terms = [mult(*([L]*i)) for i in range(j+1)]
    total = add(*terms)
    num = add(mult([U],total),mult([-t],terms[-1]))
    den = add(total,mult([-s,1],add(*terms[:-1]))) if j else total
    return [U],num,den


def build(p,table):
    def excess(s):
        U,num,den=table[s]
        return add(mult(U,den),mult([s,-2-p],num))
    common=mult(*(z[2] for z in table.values()))
    def risk(n):
        terms=[mult([0,p],common)]
        for k in range(n+1):
            s=F(k,n)
            weight=mult([0]*k+[comb(n,k)],*([[1,-1]]*(n-k)))
            terms.append(mult(weight,excess(s),exact(common,table[s][2])))
        return add(*terms)
    return common,risk(4),risk(5)


def run():
    rows=[]
    for special,l,h,mid,cuts in (
        ((8,4,1),'5.04','5.06','5.05',('0.100','0.101','0.561','0.562')),
        ((3,2,0),'8.90','9.05','9',('0.151','0.156'))):
        lookup=dict(zip((F(1,5),F(1,4),F(2,5)),special))
        table = {}
        for n in (4,5):
            for i in range(n+1):
                s = F(i,n)
                table[s] = fitted(s,lookup.get(s,0),F(l),F(h))
        for p in map(F,(l,h,mid)):
            common,R4,R5=build(p,table)
            G=add(R5,neg(R4))
            P=exact(G,[0,1,-3,3,-1])
            assert len(P)==(16 if p<6 else 8)
            S=chain(P)
            num=roots(S,0,1)
            values=list(map(F,cuts))
            assert num==len(cuts)//2
            assert all(roots(S,a,b)==1 for a,b in zip(values[::2],values[1::2]))
            sign=[ev(P,x)>0 for x in values]
            assert sign==([True,False,False,True] if p<6 else [True,False])
            bounds=[]
            if p<6:
                margin=exact(add(mult([20],G),neg(R4)),[0,1])
                M=chain(margin)
                for a,b in (('0','0.05'),('0.69','0.85')):
                    assert roots(M,F(a),F(b))==0 and ev(margin,F(a))>0
                    bounds.append([a,b])
            # Uniform claim. In each root bracket check monotonicity at the price
            # endpoints as an alternative to relying on transformed power signs.
            der=clean(i*v for i,v in enumerate(P) if i)
            Sd=chain(der)
            for a,b in zip(values[::2],values[1::2]):
                assert roots(Sd,a,b)==0
            examples={}
            for x in ('0.01','0.05','0.25','0.5','0.75','0.90'):
                q=F(x)
                examples[x]=[str(ev(u,q)/ev(common,q)) for u in (R4,R5)]
            rows.append(dict(price=str(p),degree=len(P)-1,roots=num,
                             brackets=cuts,strictly_monotone_in_brackets=True,
                             strict_five_percent_intervals=bounds,examples=examples))
    return rows


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    rows=run()
    saved=Path(__file__).resolve().parents[1]/'evidence'/'sample_cross.json'
    assert json.loads(json.dumps(rows))==json.loads(saved.read_text())
    print('PASS rational inverse stock recursion and Sturm counts')
