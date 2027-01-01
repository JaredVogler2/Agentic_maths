"""Independent rational state-balance and interpolation test for SAMPLE.md.
The main script uses a closed form for the renewal cycle. This check solves
balance equations for probability-weighted clipped stock, enumerates binary
training strings, and interpolates on interior nodes without expanding products.
"""
import json
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]/'evidence'


def elimination(matrix):
    """Exact linear system on an augmented matrix."""
    n=len(matrix)
    for i in range(n):
        j=next(k for k in range(i,n) if matrix[k][i])
        matrix[i],matrix[j]=matrix[j],matrix[i]
        a=matrix[i][i]
        matrix[i]=[v/a for v in matrix[i]]
        for k in range(n):
            if k==i:continue
            c=matrix[k][i]
            if c:matrix[k]=[u-c*v for u,v in zip(matrix[k],matrix[i],strict=True)]
    return [row[-1] for row in matrix]


def balance(u,s,j,r):
    """State = number of preceding zeros, capped at the reset time."""
    if j==0:
        assert u+s-1>=1
        return F(1)
    # Track extreme possible values of m over all preceding states.
    low=u+s-1
    high=u
    for _ in range(j):
        assert 0<=low<=high<1
        low,high=u+s*low,u+s*high
    assert low==1<=high
    shares=[r*(1-r)**k for k in range(j)]+[(1-r)**j]
    assert sum(shares)==1
    rows=[[F(int(i==k)) for k in range(j+1)]+[F(0)] for i in range(j+1)]
    for k in range(j+1):rows[0][k]+=r*(1-s)
    rows[0][-1]=u*r
    for k in range(1,j):
        rows[k][k-1]=-(1-r)*s
        rows[k][-1]=shares[k]*u
    rows[j][-1]=shares[j]
    states=elimination(rows)
    assert all(0<=a<=b for a,b in zip(states,shares,strict=True))
    return sum(states)


@lru_cache(None)
def costs(n,r,price,tab):
    mean=F(0)
    z=F(0)
    values={}
    for row in product((0,1),repeat=n):
        count=sum(row)
        mass=r**count*(1-r)**(n-count)
        z+=mass
        if count not in values:
            s=F(count,n)
            if count==0:
                values[count]=price*r
            else:
                u,j=next((a,b) for q,a,b in tab if q==s)
                m=balance(u,s,j,r)
                bought=u-(r*(u-(1-s)*m)+(1-r)*(u+s*m))+s*m
                assert bought==r*m
                held=r*(u-(1-s)*m-m)+(1-r)*(u+s*m)
                lost=r*(1-m)
                assert held>=0 and lost>=0
                values[count]=held+price*lost
        mean+=mass*values[count]
    assert z==1
    return mean


def evaluate(tab,r,p,mode):
    a,b=(costs(k,r,p,tab) for k in (4,5))
    scale=F(1)
    for q,u,j in tab:
        x=q*(1-r)
        scale*=1+r*(1-q)*(1-x**j)/(1-x)
    if mode=='gap':
        return scale*(b-a)/(r*(1-r)**3)
    return scale*(20*b-21*a)/r


def verify():
    records=json.loads((HERE/'sample.json').read_text())
    systems,signs,sites=0,0,0
    for rec in records:
        tab=tuple((F(s),F(v['target']),v.get('reset',0)) for s,v in rec['targets'].items())
        for x,values in rec['cases'].items():
            for n,y in zip((4,5),values,strict=True):
                assert costs(n,F(x),F(rec['price']),tab)==F(y)
        for check in rec['checks']:
            p=F(check['price'])
            grid=['0.100','0.101','0.561','0.562'] if p<6 else ['0.151','0.156']
            for x,y in zip(grid,check['test_signs'],strict=True):
                assert evaluate(tab,F(x),p,'gap')==F(y)
            tasks=[('gap',F(0),F(1),check['cut_coefficients'])]
            if p<6:
                for (a,b),sgn in zip((('0','0.05'),('0.69','0.85')),check['five_percent'],strict=True):
                    tasks.append(('margin',F(a),F(b),sgn))
            for mode,a,b,sgn in tasks:
                rows=[]
                d=len(sgn)-1
                for i in range(d+1):
                    x=F(i+1,d+2)
                    rows.append([x**j*(1-x)**(d-j) for j in range(d+1)]+
                                [evaluate(tab,a+(b-a)*x,p,mode)])
                v=elimination(rows)
                assert ''.join('+' if x>0 else '-' if x<0 else '0' for x in v)==sgn
                for x in (F(1,23),F(22,23)):
                    assert sum(q*x**j*(1-x)**(d-j) for j,q in enumerate(v))==evaluate(tab,a+(b-a)*x,p,mode)
                    sites+=1
                systems+=1
                signs+=len(v)
    return {'systems':systems,'signs':signs,'off_grid':sites,'training_strings_per_site':48}


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(verify(),sort_keys=True))
