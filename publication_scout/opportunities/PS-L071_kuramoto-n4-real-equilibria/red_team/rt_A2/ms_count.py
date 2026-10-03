#!/usr/bin/env python3
"""Red-team A2: independent real-solution count of the P=0 (or any P) K4 system with msolve.
Input: dict b with keys 12..34 (sympy Rational), P list. Returns (#complex via msolve -P 1 param degree, #real boxes)."""
import subprocess, sympy as sp, re, os, tempfile
c1,s1,c2,s2,c3,s3 = V = sp.symbols('c1 s1 c2 s2 c3 s3')
def polys(b, P):
    xs = {1:c1,2:c2,3:c3,4:sp.Integer(1)}; ys={1:s1,2:s2,3:s3,4:sp.Integer(0)}
    B = lambda i,k: b[10*min(i,k)+max(i,k)]
    eqs=[]
    for i in (1,2,3):
        eqs.append(xs[i]**2+ys[i]**2-1)
        s = sum(B(i,k)*(ys[i]*xs[k]-xs[i]*ys[k]) for k in (1,2,3,4) if k!=i) - P[i-1]
        s = sp.expand(s); den = sp.ilcm(*[sp.fraction(c)[1] for c in sp.Poly(s,*V).coeffs()])
        eqs.append(sp.expand(s*den))
    return eqs
def run(b, P=(0,0,0), tag='x'):
    eqs = polys(b, P)
    d = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(__file__)))
    fin = os.path.join(d,'in.ms')
    open(fin,'w').write('c1,s1,c2,s2,c3,s3\n0\n' + ',\n'.join(str(e).replace('**','^') for e in eqs) + '\n')
    subprocess.run(['msolve','-t','1','-f',fin,'-o',fin+'.out'],check=True,capture_output=True)
    subprocess.run(['msolve','-t','1','-P','1','-f',fin,'-o',fin+'.P'],check=True,capture_output=True)
    out = open(fin+'.out').read()
    # each real solution is a list of 6 intervals [[lo,hi],...]; count by counting '[[[' starts after header
    body = out[out.index('[1,')+3:]
    # count solution boxes: a box starts with '[[' followed by interval '['
    nreal = len(re.findall(r'\[\[\s*[-0-9]', body.replace('\n','')))
    Pout = open(fin+'.P').read().replace('\n','')
    # parametrization: [0, [0, 6, D, [vars], [linear form], [elim poly ...
    m = re.match(r'\[0,\s*\[0,\s*\[\s*0,\s*\[\s*(\d+),\s*(\d+),', Pout)
    return nreal, Pout[:200], d
