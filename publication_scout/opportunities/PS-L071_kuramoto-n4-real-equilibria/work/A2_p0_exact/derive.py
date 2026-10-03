import sympy as sp
p12,p13,p14,p23,p24,p34=sp.symbols('p12 p13 p14 p23 p24 p34')
# basis of K with det(n_i,n_j)=p_ij : n1=(1,0), n2=(0,p12), n3=(-p23/p12, p13), n4=(-p24/p12,p14)
n=[sp.Matrix([1,0]),sp.Matrix([0,p12]),sp.Matrix([-p23/p12,p13]),sp.Matrix([-p24/p12,p14])]
pl = p12*p34-p13*p24+p14*p23
# check determinants
P={(0,1):p12,(0,2):p13,(0,3):p14,(1,2):p23,(1,3):p24,(2,3):p34}
for (i,j),v in P.items():
    d=sp.Matrix.hstack(n[i],n[j]).det()
    r=sp.simplify(sp.numer(sp.together(d-v)))
    print((i+1,j+1), sp.rem(sp.Poly(r,p34),sp.Poly(pl,p34)) if r!=0 else 0)
s11,s12,s22=sp.symbols('s11 s12 s22')
S=sp.Matrix([[s11,s12],[s12,s22]])
eqs=[(n[i].T*S*n[i])[0]-1 for i in range(4)]
sol=sp.solve(eqs[:3],[s11,s12,s22],dict=True)[0]
U=sp.factor(sp.together(eqs[3].subs(sol)))
print('U =',U)
dS=sp.factor(sp.together((s11*s22-s12**2).subs(sol)))
print('detS =',dS)
