"""Red-team A2: degenerate conic case A = B (b12 b34 = b13 b24): conic splits into two lines.
Compare reduce.py with msolve full count."""
import sys, sympy as sp
sys.path.insert(0,'/home/user/Agentic_maths/publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/work/A2_p0_exact')
import indep, reduce as rd
q=sp.Rational
cases = {'A=B_1': {12:q(2),34:q(3),13:q(1),24:q(6),14:q(5),23:q(-7)},
         'A=B_2': {12:q(-2),34:q(3),13:q(3),24:q(-2),14:q(7,3),23:q(11,5)}}
n=0
for k,b in cases.items():
    deg, nreal = indep.full(b); n+=1
    try:
        r = rd.count(b)
    except Exception as e:
        r = 'reduce.py raised: %r' % e
    print(k, 'msolve full: deg', deg, 'real', nreal, '| reduce.py:', r, flush=True)
print('objects checked:', n)
