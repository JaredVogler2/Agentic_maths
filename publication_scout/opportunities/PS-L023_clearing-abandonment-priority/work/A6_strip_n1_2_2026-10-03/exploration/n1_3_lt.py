import sympy as sp, pickle
from derive import a,b,n
t,k,w,s=sp.symbols('t k w s',positive=True)
o=pickle.load(open('sym_n1_3.pkl','rb'))
kt=sp.expand(o['kt'])
print('kt(0)=',sp.factor(kt.subs(n,0)))
for d_ in range(4): print(' n^%d coeff:'%d_, sp.factor(kt.coeff(n,d_)))
forc=o['forc0']; print('forc0 =', forc)
