import json, sys, subprocess
from fractions import Fraction as F
d=json.load(open(sys.argv[1])); P0 = len(sys.argv)>2
b={k:F(v) for k,v in d['b'].items()}; P=[F(p) for p in d['P']]
if P0: P=[F(0)]*3
print("all b>0:", all(v>0 for v in b.values()), " P:",[str(p) for p in P]," P4=-(sum)=",str(-sum(P)))
def B(i,k): return b[f"{min(i,k)}{max(i,k)}"]
xs={1:'x1',2:'x2',3:'x3',4:'1'}; ys={1:'y1',2:'y2',3:'y3',4:'0'}
eqs=[]
for i in (1,2,3):
    eqs.append(f"x{i}^2+y{i}^2-1")
    t=[]
    for k in (1,2,3,4):
        if k==i: continue
        c=B(i,k)
        t.append(f"({c.numerator}/{c.denominator})*({ys[i]}*{xs[k]}-{xs[i]}*{ys[k]})")
    p=P[i-1]
    eqs.append("+".join(t)+f"-({p.numerator}/{p.denominator})")
# msolve needs integer coeffs: clear denominators via multiplying; simpler use sympy to expand
import sympy as sp
X=sp.symbols('x1 x2 x3 y1 y2 y3')
L=[]
for e in eqs:
    pe=sp.Poly(sp.sympify(e),*X)
    den=sp.ilcm(*[sp.fraction(c)[1] for c in pe.coeffs()])
    L.append(str(sp.expand(pe.as_expr()*den)).replace('**','^'))
open('in.ms','w').write("x1,x2,x3,y1,y2,y3\n0\n"+",\n".join(L)+"\n")
r=subprocess.run(['msolve','-f','in.ms','-o','out.ms','-t','1','-P','1'],capture_output=True,text=True)
print(r.stderr[-300:] if r.returncode else "msolve ok")
