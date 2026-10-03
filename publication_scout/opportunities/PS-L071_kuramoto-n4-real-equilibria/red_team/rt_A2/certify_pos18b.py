"""Red-team A2: exact certification of a candidate counterexample to Conjecture C's class-0/4 bound
(and to the 'positive couplings cap 16 at P=0' consequence). Candidate from climb_any.out sample_10M.out pos_logu hit (already all positive)
(class 0 = switching-equivalent to positive couplings); switched at vertex 3 to make all b > 0; rounded to 1e-6.
Three independent exact counts: reduce.py (arb+Sturm on R6), msolve on full 6-var system, msolve on plane system,
and verification/exact_count.py (Groebner + charpoly + Sturm) with two separating forms."""
import sys, json, sympy as sp
sys.path.insert(0,'/home/user/Agentic_maths/publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/work/A2_p0_exact')
sys.path.insert(0,'/home/user/Agentic_maths/publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/verification')
sys.path.insert(0,'.')
import indep, reduce as rd, exact_count as ec
raw = [6.209110936407162, 5.296760921577189, 0.1547179707344406, 4.460791570764268, 3.0245455107862877, 2.9351911210457837]
E = (12,13,14,23,24,34)
b = {e: sp.Rational(round(abs(v)*10**4), 10**4) for e, v in zip(E, raw)}
assert all(v > 0 for v in b.values())
print('b (all positive):', {k: str(v) for k, v in b.items()})
r = rd.count(b); print('reduce.py:', r)
deg, nreal = indep.full(b); print('msolve full system: complex degree', deg, 'real', nreal)
pl = indep.plane(b); print('msolve plane system:', pl)
bb = {(e//10, e%10): v for e, v in b.items()}
n = 0
for s in (1, 2, 3):
    ex = ec.certify(bb, [0,0,0], seed=s, verbose=False); n += 1
    print('exact_count seed', s, 'D', ex['D'], 'squarefree', ex['squarefree'], 'n_real', ex['n_real'])
json.dump({'b': {str(k): str(v) for k, v in b.items()}, 'P': ['0','0','0']}, open('pos18b_params.json','w'), indent=1)
print('objects checked: 1 parameter point, 3 independent methods + %d exact_count forms' % n)
