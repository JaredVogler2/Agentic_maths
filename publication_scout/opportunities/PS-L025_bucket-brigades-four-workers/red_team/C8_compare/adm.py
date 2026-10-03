import sympy as sp, pickle
r1,r2,r3=sp.symbols('r1 r2 r3',positive=True)
A,B,C,phases=pickle.load(open('fp.pkl','rb'))
al,be,ga=sp.symbols('alpha beta gamma',nonnegative=True)
sub={r3:1+ga, r2:1+ga+be, r1:1+ga+be+al}
den=r1**2*r2-2*r1*r3-r2**2+r2*r3**2+1
nums=set()
for p in phases:
    for t in p:
        if t==0: continue
        n_,d_=sp.fraction(sp.together(t)); assert sp.expand(d_-den)==0 or sp.expand(d_+den)==0, d_
        nums.add(sp.expand(n_*sp.sign(sp.expand(d_).subs({r1:4,r2:3,r3:2}))))
nums.add(sp.expand(den))
ok=True
for n_ in nums:
    P=sp.Poly(sp.expand(n_.subs(sub)),al,be,ga)
    cs=P.coeffs(); neg=[ (m,c) for m,c in zip(P.monoms(),cs) if c<0]
    print(sp.factor(n_),'| terms',len(cs),'negatives',neg,'const',P.coeff_monomial(1))
    if neg: ok=False
print('all nonneg coeffs:',ok)
