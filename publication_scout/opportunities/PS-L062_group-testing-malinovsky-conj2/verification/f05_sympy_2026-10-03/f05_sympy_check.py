"""Independent SymPy re-derivation of F05 (orchestrator, run k2ueab, 2026-10-03).
Shares no code with red_team/ or work/: GPTA cost from the Malinovsky-Skorniakov Lemma-1 recursion
E(seq) = 2 - q1 q2 + q* E(rest) + p* E([other] + rest), where * is the unit of the first pair with smaller p
(first in order on ties) and 'other' returns to the FRONT; E(single) = 1, E(empty) = 0.
E_tree is the polynomial stated in F05, evaluated against F01's exact value.
Checks: (1) E_tree(3/10,3/8) = 33126821/5120000; (2) for every value-order of {a^4 b^3}, (E_o - E_tree) is divisible by (b-a);
(3) R_o - a^2 b (1-a) >= 0 on a rational grid of [0.29289,0.38197]^2 with a<b, and its exact minimum on the grid;
(4) GPTA* at (3/10,3/8) = 33135893/5120000."""
import sympy as sp, itertools
from fractions import Fraction as Fr
from functools import lru_cache
a,b=sp.symbols('a b')
Etree=-a**4*b**3+6*a**4*b**2-11*a**4*b+4*a**4-4*a**3*b**2+17*a**3*b-8*a**3-9*a**2*b+6*a**2+3*a*b+4*a+2*b+4
val={'L':a,'H':b}
@lru_cache(None)
def E(seq):
    if len(seq)==0: return sp.Integer(0)
    if len(seq)==1: return sp.Integer(1)
    x,y,rest=seq[0],seq[1],seq[2:]
    # a<b: L has smaller p; tie -> first
    if x==y or x=='L': s,o=x,y
    else: s,o=y,x
    ps=val[s]; qx,qy=1-val[x],1-val[y]
    return sp.expand(2-qx*qy+(1-ps)*E(rest)+ps*E((o,)+rest))
assert Etree.subs({a:sp.Rational(3,10),b:sp.Rational(3,8)})==sp.Rational(33126821,5120000)
orders=sorted(set(itertools.permutations('LLLLHHH')))
print('value-orders:',len(orders)); assert len(orders)==35
lo,hi=Fr(29289,100000),Fr(38197,100000)
grid=[lo+(hi-lo)*k/60 for k in range(61)]
pts=[(x,y) for x in grid for y in grid if x<y]
best=None; nchk=0; gstar=None
for o in orders:
    Eo=E(o); D=sp.expand(Eo-Etree)
    q,r=sp.div(sp.Poly(D,a,b),sp.Poly(b-a,a,b))
    assert r.is_zero, ('not divisible',o)
    R=sp.lambdify((a,b),q.as_expr()-a**2*b*(1-a),'sympy')
    f=sp.Poly(q.as_expr()-a**2*b*(1-a),a,b)
    mn=min(f.eval({a:sp.Rational(x.numerator,x.denominator),b:sp.Rational(y.numerator,y.denominator)}) for x,y in pts)
    nchk+=len(pts)
    assert mn>=0, (o,mn)
    v=Eo.subs({a:sp.Rational(3,10),b:sp.Rational(3,8)})
    gstar=v if gstar is None else min(gstar,v)
    print(''.join(o),'divisible; min_grid(R_o - a^2 b(1-a)) =',float(mn), 'zero' if f.is_zero else '')
print('grid points checked (all orders):',nchk)
print('GPTA*(3/10,3/8) =',gstar); assert gstar==sp.Rational(33135893,5120000)
print('ALL CHECKS PASSED')
