# Hand-derived gap-coordinate step maps for n=4 (written from the leader formula, independent of project/blind code)
import sympy as sp
r1,r2,r3=sp.symbols('r1 r2 r3',positive=True)
a,b,c=sp.symbols('a b c')
def stepZ1(d): d1,d2,d3,d4=d; return (r2*d4, 0, d2+(r3-r2)*d4, d3+(1-r3)*d4)   # Z={1}: workers 1,2 cluster led by 2
def stepZ2(d): d1,d2,d3,d4=d; return (r1*d4, d1+(r3-r1)*d4, 0, d3+(1-r3)*d4)   # Z={2}
def stepZ3(d): d1,d2,d3,d4=d; return (r1*d4, d1+(r2-r1)*d4, d2+(1-r2)*d4, 0)   # Z={3}
def stepZ4(d): d1,d2,d3,d4=d; return (0,d1,d2,d3)                               # Z={4}: s=0 rotation
d=(a,b,c,sp.Integer(0))
for f in (stepZ4,stepZ1,stepZ2,stepZ3): d=tuple(sp.expand(t) for t in f(d))
assert d[3]==0
# direction space of face {d4=0, sum=0}: coordinates (a,b), c=-a-b ; linear part
lin=[sp.expand(t.subs(c,-a-b)) for t in d[:2]]
# constant terms vanish when sum=0 is linear => check homogeneity
M=sp.Matrix([[sp.diff(lin[i],v) for v in (a,b)] for i in range(2)])
lam=sp.Symbol('lam')
cp=sp.expand(M.charpoly(lam).as_expr())
T=2*r1*r3+r2**2-r2*r3**2; D=r1**2*r2
print('charpoly', sp.factor(cp)); print('matches project/blind:', sp.expand(cp-(lam**2-T*lam+D))==0)
print('id1', sp.expand(1+D-T-((r2-1)*(2*r1*r3-r2-1)+r2*(r1-r3)**2))==0)
print('id2', sp.expand(1+D+T-(1+2*r1*r3+r2**2+r2*(r1**2-r3**2)))==0)
# fixed point of the full affine return on face d4=0, a+b+c=1
full=[sp.expand(t.subs(c,1-a-b)) for t in d[:2]]
sol=sp.solve([full[0]-a,full[1]-b],[a,b],dict=True)[0]
A=sp.factor(sol[a]); B=sp.factor(sol[b]); C=sp.factor(1-sol[a]-sol[b])
print('fixed pt a,b,c =',A,'|',B,'|',C)
# orbit gaps: positivity off Z at each phase
dd=(A,B,C,sp.Integer(0)); phases=[]
for f in (stepZ4,stepZ1,stepZ2,stepZ3):
    dd=tuple(sp.factor(sp.simplify(t)) for t in f(dd)); phases.append(dd)
for p in phases: print(p)
# check at v=(4,3,2,1)
print([[t.subs({r1:4,r2:3,r3:2}) for t in p] for p in phases])
import pickle; pickle.dump((A,B,C,phases),open('fp.pkl','wb'))
