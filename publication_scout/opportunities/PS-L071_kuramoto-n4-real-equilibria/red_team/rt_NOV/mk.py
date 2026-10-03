import json,sys, sympy as sp
p=json.load(open(sys.argv[1])); b={k:sp.Rational(v) for k,v in p['b'].items()}; P=[sp.Rational(v) for v in p['P']]
x1,x2,x3,y1,y2,y3=sp.symbols('x1 x2 x3 y1 y2 y3')
X={1:x1,2:x2,3:x3,4:sp.Integer(1)}; Y={1:y1,2:y2,3:y3,4:sp.Integer(0)}
def B(i,k): return b[str(min(i,k))+str(max(i,k))]
eqs=[]
for i in (1,2,3):
    eqs.append(X[i]**2+Y[i]**2-1)
    e=sum(B(i,k)*(Y[i]*X[k]-X[i]*Y[k]) for k in (1,2,3,4) if k!=i)-P[i-1]
    e=sp.expand(e); den=sp.ilcm(*[sp.fraction(c)[1] for c in sp.Poly(e,x1,x2,x3,y1,y2,y3).coeffs()])
    eqs.append(sp.expand(e*den))
print("x1,x2,x3,y1,y2,y3\n0\n"+",\n".join(str(e).replace('**','^') for e in eqs))
