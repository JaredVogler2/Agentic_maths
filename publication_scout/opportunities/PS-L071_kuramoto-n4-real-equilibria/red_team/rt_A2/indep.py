#!/usr/bin/env python3
"""Red-team A2 independent checks (no use of reduce.py's parametrisation or sympy Sturm):
 (1) full system real count with msolve (6 vars, P=0) + complex degree from msolve -P 1;
 (2) plane-conic-cubic count: msolve on {G(a,b,1), U(a,b,1)} in the circulation chart gamma=1, real boxes,
     sign of Heron H evaluated with arb balls on the boxes; prediction 8 + 2*#(H>0).
Also checks the chart: no solution at gamma=0 (resultant check with sympy on gamma=0 line)."""
import subprocess, sympy as sp, re, os, tempfile, sys, json
from fractions import Fraction
import flint
HERE = os.path.dirname(os.path.abspath(__file__))
def parse(path):
    s = open(path).read().replace('\n','').strip().rstrip(':').rstrip(';')
    s = re.sub(r'(-?\d+)\s*/\s*2\^(\d+)', r'Fraction(\1,2**\2)', s)
    return eval(s)
def msolve(varnames, eqs, flags=()):
    d = tempfile.mkdtemp(dir=HERE); fin = os.path.join(d,'in.ms')
    open(fin,'w').write(','.join(varnames)+'\n0\n' + ',\n'.join(str(e).replace('**','^') for e in eqs) + '\n')
    subprocess.run(['msolve','-t','1',*flags,'-f',fin,'-o',fin+'.out'],check=True,capture_output=True)
    return fin+'.out'
def intpoly(e, V):
    e = sp.expand(e); den = sp.ilcm(*[sp.fraction(c)[1] for c in sp.Poly(e,*V).coeffs()]); return sp.expand(e*den)
def full(b):
    V = sp.symbols('c1 s1 c2 s2 c3 s3'); c1,s1,c2,s2,c3,s3 = V
    xs={1:c1,2:c2,3:c3,4:1}; ys={1:s1,2:s2,3:s3,4:0}; B=lambda i,k: b[10*min(i,k)+max(i,k)]
    eqs=[]
    for i in (1,2,3):
        eqs.append(xs[i]**2+ys[i]**2-1)
        eqs.append(intpoly(sum(B(i,k)*(ys[i]*xs[k]-xs[i]*ys[k]) for k in (1,2,3,4) if k!=i), V))
    L = parse(msolve([str(v) for v in V], eqs))
    assert L[0] == 0 and L[1][0] == 1
    nreal = len(L[1][1])
    P = open(msolve([str(v) for v in V], eqs, ('-P','1'))).read().replace('\n','')
    m = re.search(r"\[0, \[0, (\d+), (\d+),", P); deg = int(m.group(2))
    return deg, nreal
def heron(x,y,z): return 2*x*x*y*y+2*x*x*z*z+2*y*y*z*z-x**4-y**4-z**4
def plane(b):
    a, bb = sp.symbols('a bb'); g = 1
    f = {12:a, 13:bb, 23:g, 14:-(a+bb), 24:a-g, 34:bb+g}
    p = {e: f[e]/b[e] for e in f}
    G = p[12]*p[34]-p[13]*p[24]+p[14]*p[23]
    U = p[12]*p[13]*p[23]-p[12]*p[14]*p[24]+p[13]*p[14]*p[34]-p[23]*p[24]*p[34]
    # chart check: on gamma=0 the system G=U=0 should have no projective solution
    a0,b0 = sp.symbols('a0 b0'); f0 = {12:a0,13:b0,23:0,14:-(a0+b0),24:a0,34:b0}; p0={e:f0[e]/b[e] for e in f0}
    G0 = sp.expand(p0[12]*p0[34]-p0[13]*p0[24]+p0[14]*p0[23]); U0 = sp.expand(p0[12]*p0[13]*p0[23]-p0[12]*p0[14]*p0[24]+p0[13]*p0[14]*p0[34]-p0[23]*p0[24]*p0[34])
    r0 = sp.resultant(G0.subs(b0,1), U0.subs(b0,1), a0); chart_ok = (r0 != 0) and sp.Poly(U0,a0,b0).coeff_monomial(a0**3)!=0 or (sp.gcd(sp.Poly(G0,a0,b0),sp.Poly(U0,a0,b0)).total_degree()==0)
    L = parse(msolve(['a','bb'], [intpoly(G,(a,bb)), intpoly(U,(a,bb))]))
    assert L[0] == 0 and L[1][0] == 1
    boxes = L[1][1]; nc = nh = 0
    for box in boxes:
        (alo,ahi),(blo,bhi) = box
        A = flint.arb.union(flint.arb(flint.fmpq(alo.numerator,alo.denominator)), flint.arb(flint.fmpq(ahi.numerator,ahi.denominator)))
        Bv = flint.arb.union(flint.arb(flint.fmpq(blo.numerator,blo.denominator)), flint.arb(flint.fmpq(bhi.numerator,bhi.denominator)))
        fv = {12:A, 13:Bv, 23:flint.arb(1)}
        pv = {e: fv[e]/flint.arb(flint.fmpq(int(sp.fraction(b[e])[0]), int(sp.fraction(b[e])[1]))) for e in fv}
        h = heron(pv[12],pv[13],pv[23])
        assert (h > 0) or (h < 0), ('H sign not certified', h)
        if h > 0: nc += 1
        else: nh += 1
    return dict(plane_real=len(boxes), N_c=nc, N_h=nh, pred=8+2*nc, gamma0_chart_ok=bool(r0 != 0))
if __name__ == '__main__':
    pass
