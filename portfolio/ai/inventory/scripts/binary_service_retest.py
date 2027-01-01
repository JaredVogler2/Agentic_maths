"""Independent evaluations and rational interpolation for BINARY.md."""
from fractions import Fraction as R
from math import comb
from pathlib import Path
from itertools import product
import json

DIR=Path(__file__).resolve().parents[1]/'evidence'
D=26


def inverse():
    """Inverse of the Bernstein evaluation matrix on the uniform rational grid."""
    rows=[]
    for j in range(D+1):
        entries=[R(comb(D,i)*j**i*(D-j)**(D-i),D**D) for i in range(D+1)]
        entries.extend(R(int(i==j)) for i in range(D+1))
        rows.append(entries)
    for i in range(D+1):
        rows[i]=[a/rows[i][i] for a in rows[i]]
        for j in range(D+1):
            if j!=i:
                fac=rows[j][i]
                rows[j]=[a-fac*b for a,b in zip(rows[j],rows[i],strict=True)]
    return [r[D+1:] for r in rows]


def values(interval,i,rates):
    a,c=interval
    out=[]
    for j in range(D+1):
        s=a+(c-a)*j/D
        t=1-s
        u=1/(1+s)
        b=s*t
        A=1+b+b*b
        excess=b*b*u/A
        m=u-excess
        z1=(u-t)/(m-t)
        z2=(2-s-u)/(1-m)
        assert 1<z1<1/s<z2
        z=(z1,2*s,z2)[i]
        v=(A-t*t,1,(1+s)*A-(1+b))[i]
        assert v>0
        # Evaluate finite expected positive parts including every
        # zero-demand event. The geometric tail is added separately.
        law=[R(1)]
        pairs=[]
        for k in range(1,15):
            law=[x*t+y*s for x,y in zip(law+[0],[0]+law,strict=True)]
            assert sum(law)==1
            pairs.extend((R(x,k),p) for x,p in enumerate(law))
        column=[]
        for r in rates:
            carry=sum((r-f)*p for f,p in pairs if f<r)+r*t**15/s
            price=z/s-1
            cop=carry+price*(s-r)
            pil=u-s*m+price*s*(1-m)
            column.append((cop-pil)*s*(1+s)*A*v)
        out.append(column)
    return out


def steps():
    totals=0
    for s in (R(1,10),R(8,17),R(1,2),R(2,3),R(25,33),R(9,10)):
        b=s*(1-s)
        for U in (1-s,1/(1+s),2-s):
            pop=[(R(0),R(1))]
            for n in range(9):
                nxt=[]
                for x,w in pop:
                    # Directly compute the expected carry and order.
                    order=U-(1-s)*x-s*max(0,x-1)
                    assert order>=0
                    for d in (0,1):
                        y=max(0,x-d)+order
                        assert y==U+(s-d)*min(x,1)
                        nxt.append((y,w*(s if d else 1-s)))
                        totals+=1
                assert sum(x*w for x,w in nxt)==U
                if U==1-s:assert all(x<=1 for x,w in nxt)
                if U==2-s:assert all(x>=1 for x,w in nxt)
                if U==1/(1+s):
                    e=sum(max(0,x-1)*w for x,w in nxt)
                    assert e==b*sum(max(min(x,1)-U,0)*w for x,w in pop)
                pop=nxt
    return totals


def verify():
    stored=json.loads((DIR/'binary_service.json').read_text())
    transform=inverse()
    # Generate all reduced fractions by the mediant rule.
    seq=[R(0),R(1)]
    for den in range(2,15):
        for j in range(len(seq)-1,0,-1):
            l,h=seq[j-1],seq[j]
            if l.denominator+h.denominator==den:
                seq.insert(j,R(l.numerator+h.numerator,den))
    assert len(seq)==65
    intervals=[(R(8,17),R(2,3)),(R(2,3),R(25,33)),(R(8,17),R(25,33))]
    count=0
    for i,interval in enumerate(intervals):
        record=stored['tests'][i]
        table=values(interval,i,seq)
        smallest=None
        for r,y in zip(seq,zip(*table,strict=True),strict=True):
            for j,w in enumerate(transform):
                score=sum(a*b for a,b in zip(y,w,strict=True))
                assert score>0
                count+=1
                if smallest is None or score<smallest[0]:smallest=score,r,j
        assert smallest==(R(record['minimum']),R(record['rate']),record['index'])
    assert count==5265
    print('PASS interpolation on',count,'coefficients and',steps(),'finite transitions')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    verify()
