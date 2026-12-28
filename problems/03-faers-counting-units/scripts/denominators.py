"""Recover the full feasible set of integer margins under the stated four-statistic model.
Input: Wang et al., Front. Pharmacol. 2025, PMC11851071, tables 4-6 (Europe PMC XML).
"""
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path
import math
import re

def records(table):
    for row in list(table.iter('tr'))[1:]:
        cells = [''.join(c.itertext()).split(' (')[0].strip() for c in row.iter('td')]
        a,r,p,x,_,e = map(F,cells[-6:])
        assert a.denominator==1 and min(r,p,e)>1 and all((y*100).denominator==1 for y in (r,p,x,e))
        yield int(a),*[int(y*200) for y in (r,p,x,e)]

def ceil(n,d):
    return -(-n//d)

def first(rows,h):
    # R=P+(R-1)a/D and E=(a+cP)/(a+c). Integers r,p,e are scaled by 200.
    low=max([max(a for a,*_ in rows)+1]+[ceil(a*(r+h-200),r-p+2*h) for a,r,p,_,_ in rows])
    high=min(a*(r-h-200)//(r-p-2*h) for a,r,p,_,_ in rows if r-p>2*h)
    a,r,p,x,e=rows[0]
    assert p-e>2*h
    cmin=max(1,ceil(a*(e-h-200),p-e+2*h))
    cmax=a*(e+h-200)//(p-e-2*h)
    for D in range(low,high+1):
        for c in range(cmin,cmax+1):
            # M=N-D, d=M-c. Intersect three linear inequalities in M.
            lo=max(c+1,ceil(c*((r-h)*(D-a)+200*a),200*a),
                   ceil(c*(p-h)*D,200*a),ceil((a+c)*(e-h)*D,200*a)-D)
            hi=min(c*((r+h)*(D-a)+200*a)//(200*a),
                   c*(p+h)*D//(200*a),(a+c)*(e+h)*D//(200*a)-D)
            for M in range(lo,hi+1):
                yield D,M

def witnesses(row,D,M,h):
    a,r,p,x,e=row
    N=D+M
    lo=max(1,ceil(200*a*M,(r+h)*(D-a)+200*a),ceil(200*a*M,(p+h)*D),
           ceil(200*a*N,(e+h)*D)-a)
    hi=min(M-1,200*a*M//((r-h)*(D-a)+200*a),200*a*M//((p-h)*D),
           200*a*N//((e-h)*D)-a)
    for c in range(lo,hi+1):
        den=D*M*(a+c)*(N-a-c)
        if abs(200*N*(a*M-D*c)**2-x*den)<=h*den:
            yield c

def check(row,D,M,c,h):
    a,*values=row
    b,d,N=D-a,M-c,D+M
    assert min(a,b,c,d)>0
    exact=[F(a*d,b*c),F(a*(c+d),c*(a+b)),F((a*d-b*c)**2*N,(a+b)*(c+d)*(a+c)*(b+d)),
           F(a*N,(a+c)*(a+b))]
    assert all(abs(y*200-u)<=h for y,u in zip(exact,values))

def solve(rows,h):
    for D,M in sorted(set(first(rows,h))):
        cs=[]
        for row in rows:
            c=next(witnesses(row,D,M,h),None)
            if c is None: break
            cs.append(c)
        else:
            yield D,M,cs

def endpoints(table):
    for row in list(table.iter('tr'))[1:]:
        r=''.join(list(row.iter('td'))[-5].itertext())
        _,lo,hi=map(float,re.findall(r'\d+(?:\.\d+)?',r))
        yield lo,hi

def ci_match(rows,ends,D,M,h,z):
    # CI endpoints are diagnostics in floating arithmetic, with fixed tolerance.
    choices=[]
    for row,ci in zip(rows,ends):
        a=row[0]
        b=D-a
        for c in witnesses(row,D,M,h):
            d=M-c
            margin=z*math.sqrt(1/a+1/b+1/c+1/d)
            if all(abs(a*d/(b*c)*math.exp(t)-target)<=.005
                   for t,target in zip([-margin,margin],ci)):
                choices.append(c)
                break
        else:
            return None
    return choices

def controls():
    # Test the inversion over small synthetic tables, including tied endpoints.
    count=0
    for a in range(2,8):
        for b in range(1,7):
            for c in range(1,6):
                for d in range(6,16):
                    D,M,N=a+b,c+d,a+b+c+d
                    values=[F(a*d,b*c),F(a*M,D*c),F((a*d-b*c)**2*N,D*M*(a+c)*(b+d)),
                            F(a*N,(a+c)*D)]
                    row=(a,*[2*round(100*z) for z in values])
                    if min(values)<=1.1 or row[2]-row[4]<=2 or row[1]-row[2]<=2:
                        continue
                    assert (D,M) in first([row],1)
                    assert c in witnesses(row,D,M,1)
                    check(row,D,M,c,1)
                    count+=1
    return count

def main(path):
    data=Path(path).read_bytes()
    tables=list(ET.fromstring(data).iter('table'))
    assert len(tables)==6
    print('synthetic',controls())
    print('table rows tolerance pairs D_range N_range distinct_N CI_1.96 CI_normal_quantile')
    for j,table in enumerate(tables[3:],4):
        rows=list(records(table))
        ends=list(endpoints(table))
        assert len(rows)==[50,11,25][j-4]
        if j==4:
            assert rows[:2]==[(5,72766,72692,331344,66652),(52,14024,13878,689180,13646)]
        for h in (1,2):
            answer=list(solve(rows,h))
            assert len(answer)==len({(D,M) for D,M,_ in answer})
            Dset={D for D,M,_ in answer}
            Nset={D+M for D,M,_ in answer}
            assert len(ends)==len(rows)
            ci=[(D,M,v) for D,M,_ in answer if (v:=ci_match(rows,ends,D,M,h,1.96))]
            alt=sum(ci_match(rows,ends,D,M,h,1.959963984540054) is not None for D,M,_ in answer)
            print(j,len(rows),h/200,len(answer),(min(Dset),max(Dset)),(min(Nset),max(Nset)),
                  len(Nset),len(ci),alt)
            print("CI_1.96 ranges", (min(d for d,m,_ in ci),max(d for d,m,_ in ci)),
                  (min(d+m for d,m,_ in ci),max(d+m for d,m,_ in ci)))
            for D,M,cs in answer:
                for row,c in zip(rows,cs):
                    check(row,D,M,c,h)
            D,M,cs=(ci or answer)[0]
            for row,c in zip(rows,cs):
                check(row,D,M,c,h)
            print('example D N c',D,D+M,*cs)

if __name__=='__main__':
    main(sys.argv[1])
