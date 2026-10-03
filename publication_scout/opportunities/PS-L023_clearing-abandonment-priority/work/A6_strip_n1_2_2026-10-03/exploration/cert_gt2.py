import sympy as sp, pickle
from derive import a,b,n
u,k,w,s=sp.symbols('u k w s',positive=True)
d=pickle.load(open('gt.pkl','rb'))
def report(name, expr, subs, vars_):
    Q=sp.expand(sp.numer(sp.together(expr.subs(subs))))
    p=sp.Poly(Q,*vars_)
    neg=[(mm,c) for mm,c in p.terms() if c<0]
    print(name,'terms',len(p.terms()),'neg',len(neg), neg[:6]); return p
report('sig1>=0 i.e. -negsig1, a=1+w, b=a-1/(1+s), n=k+2', -d['negsig1'], {a:1+w, b:1+w-1/(1+s), n:k+2}, (w,s,k))
# region 1<t<2
report('negsig1, t in(1,2): a=b+1+1/(1+s), n=k+2', d['negsig1'], {a:b+1+1/(1+s), n:k+2}, (b,s,k))
report('-negsig1, t in(1,2)', -d['negsig1'], {a:b+1+1/(1+s), n:k+2}, (b,s,k))
