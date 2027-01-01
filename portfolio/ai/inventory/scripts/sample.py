"""Exact service curves after fitting on four or five Bernoulli draws."""
from fractions import Fraction as F
import json
from pathlib import Path
if __package__:
    from .binary_service import P
else:
    from binary_service import P

HERE=Path(__file__).resolve().parents[1]/'evidence'
R=P([0,1])
BANDS=[('5.04','5.06',(8,1,4)),('8.90','9.05',(3,0,2))]
CASES=(F(1,5),F(2,5),F(1,4))


def data(q,j):
    """Target at a reset after j zero demands and stationary clipped stock."""
    if j==0:
        return 2-q,P(1),P(1)
    v=1-q
    a=[(1-q**(k+1))/v for k in range(j+1)]
    u=(1+v*q**j)/a[j]
    assert v<u and u*a[j-1]<1<u*a[j]
    f=1-R
    n=f**j+R*u*sum(f**k*a[k] for k in range(j))
    d=1+R*v*sum((f*q)**k for k in range(j))
    return u,n,d


def choice(q,j,lo,hi):
    v=1-q
    if j==0:
        assert (1+lo)*q*q>1+v*q
        return {'target':str(2-q),'full':True}
    u,n,d=data(q,j)
    x=1+q*v*sum((v*q)**k for k in range(j))
    a=sum(v**k*sum(q**i for i in range(k+1)) for k in range(j))
    b=v**(2*j+1)*sum(q**i for i in range(j+1))
    left=(1+lo)*q*q*(a+b)/x
    right=(1+hi)*q*q*a/x
    assert right<1<left
    return dict(target=str(u),reset=j,left=str(left),right=str(right))


def evaluate(p,z):
    y=0
    for x in reversed(p):y=y*z+x
    return y


def curves(price,parameters):
    # Express both curves divided by r over the same positive denominator.
    den=P(1)
    gs=[]
    for q,j in zip(CASES,parameters,strict=True):
        u,n,d=data(q,j)
        num=u*d+(q-(2+price)*R)*n
        gs=[v*d for v in gs]+[num*den]
        den=den*d
    a,b,c=gs
    z=den*(2-(2+price)*R)
    h=1-R
    four=price*den+(4-6*R+4*R**2-R**3)*z+4*h**3*(c-z)
    cut=5*h*a+10*R*b-4*c-6*R*z
    five=four+h**3*cut
    return den,four,five,cut


def signs(poly,a=0,b=1):
    n=len(poly)-1
    X=P([a,b])
    Z=P([1,1])
    v=sum(z*X**i*Z**(n-i) for i,z in enumerate(poly))
    assert len(v)==n+1
    return ''.join('+' if x>0 else '-' if x<0 else '0' for x in v)


def run():
    results=[]
    for l,h,params in BANDS:
        vals=[]
        choices={str(q):choice(q,j,F(l),F(h)) for q,j in zip(CASES,params,strict=True)}
        for q in (F(1,2),F(3,5),F(3,4),F(4,5),F(1)):
            choices[str(q)]=choice(q,0,F(l),F(h))
        for p in (F(l),F(h)):
            den,four,five,cut=curves(p,params)
            row={'price':str(p),'cut_coefficients':signs(cut)}
            if p<6:
                row['five_percent']=[signs(20*(five-four)-four,F(a),F(b)) for a,b in
                                     [(0,'0.05'),('0.69','0.85')]]
                row['test_signs']=[str(evaluate(cut,F(x))) for x in ('0.100','0.101','0.561','0.562')]
            else:
                row['test_signs']=[str(evaluate(cut,F(x))) for x in ('0.151','0.156')]
            if p<6:
                assert row['cut_coefficients']=='++--------++++++'
                assert all(set(v)=={'+'} for v in row['five_percent'])
                expected=(1,-1,-1,1)
            else:
                assert row['cut_coefficients']=='+-------'
                expected=(1,-1)
            assert all(F(x)*k>0 for x,k in zip(row['test_signs'],expected,strict=True))
            vals.append(row)
        midpoint=F('5.05') if F(l)<6 else F(9)
        d,a,b,z=curves(midpoint,params)
        cases={}
        for x in ('0.01','0.05','0.25','0.5','0.75','0.90'):
            r=F(x)
            cases[x]=[str(r*evaluate(v,r)/evaluate(d,r)) for v in (a,b)]
        results.append(dict(targets=choices,checks=vals,price=str(midpoint),cases=cases))
    return results


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),indent=2,sort_keys=True))
