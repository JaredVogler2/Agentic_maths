import sympy as sp, pickle
from derive import B_affine, Lseq, a, b, n, X
Dm=sp.symbols('Dm'); u,k,w,s,t=sp.symbols('u k w s t',positive=True)
R,S,_,_=B_affine(2); L2=Lseq(2); c1=(b+1)/(a+1); c0=b/a
kt=sp.expand(sp.numer(sp.together(S)))
m=n-1; F=b*(a-b)/a; Dstar=F/(a*(m+b-1)+b)
H1s=sp.factor(sp.together((c1*L2-R-S*(m*(Dm+c0)/(b+m))).subs(Dm,Dstar)))
P1=sp.factor(sp.numer(H1s)/(a-b))
Zp=sp.symbols('Zp')
Lp=(Zp-R.subs(n,n-1)+c1*L2)/S.subs(n,n-1); Lc=(n-1)/(n-1+a)*(Lp+b/(b+n-2))
sig1=sp.factor(sp.together(R+S*Lc-c1*L2).subs(Zp,0)*(n+a+1)*(n+b+1)*kt.subs(n,n-1))
negsig1=sp.factor(-sig1*(a+1)**2*(b+1)*(b+2)/(2*(a-b)))   # sigma1 = -2(a-b) negsig1 /((a+1)^2(b+1)(b+2))
pickle.dump(dict(kt=kt,P1=P1,negsig1=negsig1,sig1=sig1),open('gt.pkl','wb'))
def report(name, expr, subs, vars_):
    Q=sp.expand(sp.numer(sp.together(expr.subs(subs))))
    p=sp.Poly(Q,*vars_)
    neg=[(mm,c) for mm,c in p.terms() if c<0]
    print(name,'terms',len(p.terms()),'neg',len(neg), neg[:6])
# region t>=2: a=b+2+u
report('kt(n), a=b+2+u, n=k', kt, {a:b+2+u, n:k}, (b,u,k))
report('negsig1(n), a=b+2+u, n=k+2', negsig1, {a:b+2+u, n:k+2}, (b,u,k))
# region t in (0,1), a>=1: a=1+w, b=1+w-1/(1+s)
report('-kt(n), a=1+w, b=a-1/(1+s), n=k', -kt, {a:1+w, b:1+w-1/(1+s), n:k}, (w,s,k))
report('P1, a=1+w, b=a-1/(1+s), n=k+2', P1, {a:1+w, b:1+w-1/(1+s), n:k+2}, (w,s,k))
